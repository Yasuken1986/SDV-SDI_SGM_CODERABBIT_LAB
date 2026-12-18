"""Contraste sintético E2E: el prior y la adaptación reciben las mismas señales."""
import copy
import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import soundfile as sf

from auditorias.validacion_c3_operativo import test_operativo as shared
from auditorias.adenda_validacion_inv3.escenarios import identity

inv, fixtures = shared.inv, shared.fixtures


def sample_hash(samples):
    return hashlib.sha256(np.asarray(samples, dtype='<f4').tobytes()).hexdigest()


def static_oracle(root, manifest):
    """Reconstrucción numpy independiente con prior uniforme y ventanas WOLA."""
    signals = [sf.read(root / item['file_path'], dtype='float64', always_2d=True)[0]
               for item in [manifest['mix_original'], *manifest['inst_estimates']]]
    n_fft, hop, half = 4096, 1024, 2048
    n_frames = (fixtures.N - 1 + half) // hop + 1
    length = n_fft + (n_frames - 1) * hop
    padded = np.zeros((len(signals), length, 2))
    padded[:, half:half + fixtures.N, :] = signals
    window = .5 - .5 * np.cos(2 * np.pi * np.arange(n_fft) / n_fft)
    result, mass = np.zeros((length, 2)), np.zeros(length)
    for t in range(n_frames):
        section = slice(t * hop, t * hop + n_fft)
        spectra = np.fft.rfft(padded[:, section, :] * window[None, :, None], axis=1)
        mix, guides = spectra[0], spectra[1:]
        masks = np.clip((guides * mix.conj()).real / (np.abs(mix)**2 + 1e-10), 0, 1)
        spectrum = mix * (1 - masks.mean(axis=0))
        result[section] += np.fft.irfft(spectrum, n=n_fft, axis=0) * window[:, None]
        mass[section] += window**2
    selection = slice(half, half + fixtures.N)
    return result[selection] / mass[selection, None]


class TestDifferentialE2E(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        with patch.object(fixtures, 'config', shared.TestConfiguration().config):
            self.manifest = fixtures.corpus(self.root)
        mix = sf.read(self.root / 'mix.wav', dtype='float32', always_2d=True)[0]
        # Tres máscaras realmente distintas: 0.15, 0.5 y 1.5 antes de recortar.
        # El tercer candidato incurre en exceso de proyección e_proj.
        for row, gain in zip(self.manifest['inst_estimates'], (.15, .5, 1.5)):
            path = self.root / row['file_path']
            sf.write(path, mix * gain, fixtures.RATE, subtype='FLOAT')
            identity(self.root, row, source={'file_path': path.name, 'sha256': fixtures.digest(path)})
        self.profiles = {
            'sdv0': [[0, 1, 0], [0, 1, 0]],
            'sdv1': [[1, 0, 0], [1, 0, 0]],
            'sdv2': [[0, 1, 0], [0, 1, 0]],
        }
        self.penalties = {'e_proj': 1.0}
        self.adaptive = copy.deepcopy(self.manifest)
        self.adaptive['branch_sdv']['model_profiles'] = copy.deepcopy(self.profiles)
        self.adaptive['branch_sdv']['penalty_convex_weights'] = self.penalties.copy()
        stripped = copy.deepcopy(self.adaptive)
        del stripped['branch_sdv']['model_profiles']
        del stripped['branch_sdv']['penalty_convex_weights']
        self.assertEqual(stripped, self.manifest)

    def execute(self, manifest, name):
        path, out = self.root / (name + '.json'), self.root / name
        fixtures.write_json(path, manifest)
        captures = {'sdv': [], 'sdi': []}
        indicators = {'sdv': [], 'sdi': []}
        current = [None]
        synthesize, mask, indicator = inv._synthesize, inv._mask, inv._indicators

        class ObservedMask(np.ndarray):
            __array_priority__ = 1000

            def __rmul__(self, weights):
                # Se captura en el producto real, después de cualquier fallback.
                captures[current[0]].append(np.array(weights, copy=True))
                return weights * np.asarray(self)

        def observed_synthesis(directory, branch_name, *args):
            current[0] = branch_name
            return synthesize(directory, branch_name, *args)

        def observed_indicator(*args):
            features, risks = indicator(*args)
            indicators[current[0]].append((features.copy(), {k: v.copy() for k, v in risks.items()}))
            return features, risks

        with patch.object(inv, '_synthesize', side_effect=observed_synthesis), \
             patch.object(inv, '_mask', side_effect=lambda *a: mask(*a).view(ObservedMask)), \
             patch.object(inv, '_indicators', side_effect=observed_indicator):
            inv.render_consensus(path, out)
        report = json.loads((out / 'report.json').read_text())
        evidence_dir = os.environ.get('C3_DIFF_EVIDENCE_DIR')
        if evidence_dir and name in ('static', 'adaptive', 'repeat'):
            Path(evidence_dir).mkdir(parents=True, exist_ok=True)
            (Path(evidence_dir) / (name + '_report.json')).write_bytes((out / 'report.json').read_bytes())
        self.assertEqual((report['status'], report['processing_status'], report['C7']),
                         ('OUTPUTS_WRITTEN', 'EXECUTED', 'NOT_EXECUTED'))
        samples = {}
        hashes = {}
        for branch, filename in (('sdv', 'SDV.wav'), ('sdi', 'SDI.wav')):
            audio, rate = sf.read(out / filename, dtype='float32', always_2d=True)
            self.assertEqual((audio.shape, rate), ((fixtures.N, 2), fixtures.RATE))
            self.assertTrue(np.isfinite(audio).all())
            samples[branch] = audio
            hashes[branch] = {'wav_sha256': fixtures.digest(out / filename),
                              'samples_sha256_f32le': sample_hash(audio)}
            captures[branch] = np.stack(captures[branch])
            weights = captures[branch]
            self.assertTrue(np.isfinite(weights).all())
            self.assertTrue(np.all((weights >= 0) & (weights <= 1)))
            self.assertLessEqual(float(np.max(np.abs(weights.sum(axis=1) - 1))),
                                 manifest['branch_' + branch]['safety_fallback']['sum_tol'])
            self.assertEqual(report['branches'][branch]['diagnostics']['effective_weight_fallbacks']['events'], [])
        return dict(report=report, samples=samples, weights=captures, indicators=indicators,
                    hashes=hashes, manifest_sha256=fixtures.digest(path),
                    report_sha256=fixtures.digest(out / 'report.json'))

    def test_profiles_and_penalties_affect_real_e2e_without_cross_coupling(self):
        static = self.execute(self.manifest, 'static')
        adaptive = self.execute(self.adaptive, 'adaptive')
        repeated = self.execute(self.adaptive, 'repeat')
        only_profile = copy.deepcopy(self.adaptive)
        del only_profile['branch_sdv']['penalty_convex_weights']
        profile = self.execute(only_profile, 'profile_only')
        only_penalty = copy.deepcopy(self.adaptive)
        del only_penalty['branch_sdv']['model_profiles']
        penalty = self.execute(only_penalty, 'penalty_only')

        # El fixture y todas las claves ajenas a la adaptación son idénticos.
        self.assertEqual(static['report']['mix_original'], adaptive['report']['mix_original'])
        for branch in ('sdv', 'sdi'):
            self.assertEqual(static['report']['branches'][branch]['admitted'],
                             adaptive['report']['branches'][branch]['admitted'])
        for branch in ('sdv', 'sdi'):
            w = static['weights'][branch]
            np.testing.assert_allclose(w, 1 / w.shape[1], rtol=0, atol=1e-15)
        np.testing.assert_allclose(static['samples']['sdv'], static_oracle(self.root, self.manifest),
                                   rtol=0, atol=3e-8)
        np.testing.assert_array_equal(static['weights']['sdi'], adaptive['weights']['sdi'])
        np.testing.assert_array_equal(static['samples']['sdi'], adaptive['samples']['sdi'])
        for branch in ('sdv', 'sdi'):
            np.testing.assert_array_equal(adaptive['weights'][branch], repeated['weights'][branch])
            np.testing.assert_array_equal(adaptive['samples'][branch], repeated['samples'][branch])
            self.assertEqual(adaptive['report']['branches'][branch]['diagnostics'],
                             repeated['report']['branches'][branch]['diagnostics'])
        self.assertEqual(adaptive['manifest_sha256'], repeated['manifest_sha256'])

        # Oráculo independiente del softmax, construido con los indicadores observados.
        # La interpolación se compara en todos los bins y tramas, con radio y EMA cero.
        hz = np.fft.rfftfreq(inv.io.FFT, 1 / inv.io.RATE)
        centers = np.array([250., 11275.])
        p = np.array([self.profiles[k] for k in ('sdv0', 'sdv1', 'sdv2')], dtype=float)
        self.assertEqual(len(adaptive['weights']['sdv']), len(adaptive['indicators']['sdv']))
        for observed, (features, risks) in zip(adaptive['weights']['sdv'], adaptive['indicators']['sdv']):
            scores = np.sum(p * features[None, :, :], axis=2) - risks['e_proj']
            exps = np.exp(scores - np.max(scores, axis=0, keepdims=True))
            bands = exps / exps.sum(axis=0, keepdims=True)
            expected = np.stack([np.interp(hz, centers, row) for row in bands])
            expected /= expected.sum(axis=0, keepdims=True)
            np.testing.assert_allclose(observed, expected, rtol=0, atol=2e-15)
        # Causas separadas: el perfil favorece sdv0/sdv2 sobre sdv1 en L;
        # el exceso de proyección penaliza sdv2 frente a sdv0.
        bin_index = 10
        self.assertGreater(profile['weights']['sdv'][0, 0, bin_index], profile['weights']['sdv'][0, 1, bin_index])
        self.assertLess(penalty['weights']['sdv'][0, 2, bin_index], penalty['weights']['sdv'][0, 0, bin_index])
        for run in (adaptive, profile, penalty):
            self.assertGreater(np.max(np.abs(run['weights']['sdv'] - static['weights']['sdv'])), 1e-5)
        delta = adaptive['samples']['sdv'].astype(float) - static['samples']['sdv'].astype(float)
        self.assertGreater(float(np.max(np.abs(delta))), 1e-5)

        # Una perturbación de una sola estimación SDV y un único canal por vez.
        # Los metadatos se actualizan para que ambos manifiestos sigan acreditados.
        channel_results = {}
        first = self.adaptive['inst_estimates'][2]
        original = sf.read(self.root / first['file_path'], dtype='float32', always_2d=True)[0]
        for channel, label in ((0, 'L'), (1, 'R')):
            modified = original.copy()
            modified[:, channel] *= .5
            changed_path = self.root / ('changed_' + label + '.wav')
            sf.write(changed_path, modified, fixtures.RATE, subtype='FLOAT')
            changed = copy.deepcopy(self.adaptive)
            identity(self.root, changed['inst_estimates'][2],
                     source={'file_path': changed_path.name, 'sha256': fixtures.digest(changed_path)})
            run = self.execute(changed, 'channel_' + label)
            other = 1 - channel
            # Los elementos se capturan en orden trama L, trama R.
            np.testing.assert_array_equal(run['weights']['sdv'][other::2], adaptive['weights']['sdv'][other::2])
            np.testing.assert_array_equal(run['samples']['sdv'][:, other], adaptive['samples']['sdv'][:, other])
            np.testing.assert_array_equal(run['weights']['sdi'], adaptive['weights']['sdi'])
            np.testing.assert_array_equal(run['samples']['sdi'], adaptive['samples']['sdi'])
            changed_delta = np.max(np.abs(run['samples']['sdv'][:, channel] - adaptive['samples']['sdv'][:, channel]))
            self.assertGreater(float(changed_delta), 1e-5)
            changed_weights = np.max(np.abs(run['weights']['sdv'][channel::2] -
                                            adaptive['weights']['sdv'][channel::2]))
            self.assertGreater(float(changed_weights), 1e-5)
            channel_results[label] = {'delta_sdv_perturbed': float(changed_delta),
                                      'delta_weights_perturbed': float(changed_weights),
                                      'sdv_other_equal': True, 'sdi_equal': True}
            # Restaurar los registros antes de la siguiente perturbación.
            identity(self.root, first, source={'file_path': first['file_path'], 'sha256': first['sha256']})

        evidence = {
            'inputs_identical_for_static_vs_adaptive': True,
            'config_static': self.manifest['branch_sdv'], 'config_adaptive': self.adaptive['branch_sdv'],
            'sdv_bin_10_first_L': {name: run['weights']['sdv'][0, :, bin_index].tolist()
                                   for name, run in [('static', static), ('adaptive', adaptive),
                                                     ('profile_only', profile), ('penalty_only', penalty)]},
            'max_weight_delta': float(np.max(np.abs(adaptive['weights']['sdv'] - static['weights']['sdv']))),
            'max_output_delta': float(np.max(np.abs(delta))),
            'sdi_weight_and_samples_equal': True, 'channel_perturbations': channel_results,
            'tolerance_oracle_abs': 2e-15, 'tolerance_sum': self.manifest['branch_sdv']['safety_fallback']['sum_tol'],
            'static_wola_max_abs_error': float(np.max(np.abs(static['samples']['sdv'] - static_oracle(self.root, self.manifest)))),
            'static_wola_tolerance': 3e-8,
            'runs': {name: {'manifest_sha256': run['manifest_sha256'], 'report_sha256': run['report_sha256'],
                            'outputs': run['hashes'],
                            'diagnostics': {b: run['report']['branches'][b]['diagnostics']['weights_and_fallbacks']
                                            for b in ('sdv', 'sdi')}}
                     for name, run in [('static', static), ('adaptive', adaptive), ('repeat', repeated)]},
        }
        print('EVIDENCIA_DIFERENCIAL ' + json.dumps(evidence, sort_keys=True, allow_nan=False), flush=True)
