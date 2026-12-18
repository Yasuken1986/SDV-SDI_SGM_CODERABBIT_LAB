"""D-08: análisis, WOLA y reanálisis sintético; no modifica el motor."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / 'experimentos/v2_evaluaciones/elis/motor'))
import consenso_inv1 as c1  # noqa: E402
from motor_base import stft  # noqa: E402

N = 48173  # No múltiplo del hop; cruza el límite de 32 tramas.
FFT, HOP, RATE, CHUNK = c1.FFT, c1.HOP, c1.RATE, c1.CHUNK
HALF = FFT // 2
FRAMES = (N - 1 + HALF) // HOP + 1
WINDOW = .5 - .5 * np.cos(2 * np.pi * np.arange(FFT) / FFT)


def digest(array):
    value = np.asarray(array)
    dtype = '<c16' if np.iscomplexobj(value) else ('<f4' if value.dtype == np.float32 else '<f8')
    return hashlib.sha256(np.ascontiguousarray(value, dtype=dtype).tobytes()).hexdigest()


class ArrayReader:
    def __init__(self, samples):
        self.samples = samples
        self.position = 0

    def seek(self, position):
        self.position = position

    def read(self, count, dtype, always_2d):
        assert dtype == 'float64' and always_2d
        result = self.samples[self.position:self.position + count].astype(np.float64)
        self.position += len(result)
        return result


def analyze(samples):
    reader = ArrayReader(samples)
    blocks = []
    length = len(samples)
    n_frames = (length - 1 + HALF) // HOP + 1
    for first in range(0, n_frames, CHUNK):
        last = min(first + CHUNK, n_frames)
        span = c1._read_span(reader, first * HOP - HALF, (last - 1) * HOP + HALF, length)
        blocks.append(stft(span, last - first, WINDOW, HOP))
    return np.concatenate(blocks, axis=2)


class Capture:
    def __init__(self):
        self.blocks = []

    def write(self, value):
        self.blocks.append(value.copy())

    def samples(self):
        return np.concatenate(self.blocks, axis=0)


def synthesize(spectrum):
    # El observador conserva float64 antes de la conversión real del escritor FLOAT.
    before, after = Capture(), Capture()
    writer = c1._FloatWriter(after)

    class Both:
        def write(self, values):
            before.write(values)
            writer.write(values)

    ola = c1._CoverageOLA(Both(), N, WINDOW)
    for first in range(0, FRAMES, CHUNK):
        ola.push(spectrum[:, :, first:first + CHUNK])
    ola.flush()
    float64, float32 = before.samples(), after.samples()
    assert float64.shape == float32.shape == (N, 2)
    return float64, float32, ola.min_weight


def independent_wola(spectrum, n_samples=N):
    frames = spectrum.shape[2]
    length = (frames - 1) * HOP + FFT
    numerator = np.zeros((length, 2), dtype=np.float64)
    denominator = np.zeros(length, dtype=np.float64)
    for t in range(frames):
        section = slice(t * HOP, t * HOP + FFT)
        numerator[section] += np.fft.irfft(spectrum[:, :, t], n=FFT, axis=1).T * WINDOW[:, None]
        denominator[section] += WINDOW ** 2
    section = slice(HALF, HALF + n_samples)
    return numerator[section] / denominator[section, None], denominator[section]


def adaptive_motor():
    """Capturar el espectro enviado por C3 a OLA, antes de la exportación WAV."""
    import soundfile as sf
    from auditorias.validacion_c3_operativo import test_operativo as shared

    fixtures, inv = shared.fixtures, shared.inv
    saved = []
    original_ola = inv.OLA

    class ObserveOLA(original_ola):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.blocks = []
            saved.append(self.blocks)

        def push(self, spectrum):
            self.blocks.append(spectrum.copy())
            super().push(spectrum)

    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        with patch.object(fixtures, 'config', shared.TestConfiguration().config):
            manifest = fixtures.corpus(root)
        manifest['branch_sdv']['model_profiles'] = {
            'sdv0': [[1, 0, 0], [0, 1, 0]], 'sdv1': [[0, 1, 0], [1, 0, 0]]}
        manifest['branch_sdv']['penalty_convex_weights'] = {'e_proj': 1}
        path = root / 'manifest.json'
        fixtures.write_json(path, manifest)
        with patch.object(inv, 'OLA', ObserveOLA):
            report = inv.render_consensus(path, root / 'out')
        assert report['status'] == 'OUTPUTS_WRITTEN' and report['C7'] == 'NOT_EXECUTED'
        target = np.concatenate(saved[0], axis=2)  # Orden del motor: SDV y SDI.
        output, rate = sf.read(root / 'out/SDV.wav', dtype='float32', always_2d=True)
        assert rate == RATE and len(output) == fixtures.N and len(saved) == 2
        diagnostics = report['branches']['sdv']['diagnostics']['weights_and_fallbacks']
        for channel in ('L', 'R'):
            assert diagnostics[channel]['adaptive_fallback_to_prior'] == 0
            assert np.max(np.abs(np.array(diagnostics[channel]['mean_weight_by_model_band']) - 1/3)) > 1e-3
        oracle, coverage = independent_wola(target, len(output))
        assert np.allclose(output, oracle, rtol=0, atol=3e-8)
        return {
            'fixture': 'auditorias.validacion_inv3.fixtures.corpus, perfiles y e_proj SDV',
            'sample_count': len(output), 'frames': target.shape[2],
            'coverage_min': float(coverage.min()), 'sha256_target_c128le': digest(target),
            'sha256_output_f32le': digest(output),
            'stft_consistency_after_float32': stats(target, analyze(output)),
            'output_vs_independent_wola': time_stats(oracle, output),
            'max_output_oracle_tolerance': 3e-8,
            'diagnostics': diagnostics,
        }


def stats(target, actual):
    # Se incluyen todos los bins rFFT con igual peso; por canal, sin piso artificial.
    result = {}
    for channel, name in enumerate(('L', 'R')):
        difference = actual[channel] - target[channel]
        denominator = np.linalg.norm(target[channel])
        assert denominator > 0 and np.isfinite(difference).all()
        result[name] = {'max_abs': float(np.max(np.abs(difference))),
                        'rms': float(np.sqrt(np.mean(np.abs(difference) ** 2))),
                        'relative_l2': float(np.linalg.norm(difference) / denominator)}
    return result


def time_stats(target, actual):
    return stats(target.T, actual.T)


def execute():
    t = np.arange(N) / RATE
    # Señales sintéticas distintas, con bordes no nulos y transitorios reproducibles.
    left = .18*np.sin(2*np.pi*337*t + .4) + .07*np.cos(2*np.pi*(620*t + 9*t*t))
    right = .13*np.cos(2*np.pi*523*t + .2) + .05*np.sin(2*np.pi*(900*t + 5*t*t))
    left[13711:13739] += .12
    right[31110:31142] -= .09
    x = np.column_stack((left, right)).astype(np.float32)
    X = analyze(x)
    f = np.arange(FFT // 2 + 1)[None, :, None]
    frame = np.arange(FRAMES)[None, None, :]
    channels = np.arange(2)[:, None, None]
    variable = .5 + .35 * np.cos(2*np.pi*f / 241 + .37*frame + .31*channels)
    masks = {'original': np.ones_like(variable), 'constant': np.full_like(variable, .37),
             'variable': variable}
    starts = np.arange(FRAMES) * HOP - HALF
    interior = (starts >= 0) & (starts + FFT <= N)
    border = ~interior
    assert interior.any() and border.any()
    results = {}
    for name, mask in masks.items():
        assert np.isfinite(mask).all() and mask.min() >= 0 and mask.max() <= 1
        intended = X * mask
        y64, y32, min_coverage = synthesize(intended)
        oracle, denom = independent_wola(intended)
        assert np.allclose(y64, oracle, rtol=0, atol=2e-15)
        assert abs(float(denom.min()) - min_coverage) < 1e-15
        analyzed64, analyzed32 = analyze(y64), analyze(y32)
        # Probar que reanalizar y volver a sintetizar no cambia la señal WOLA.
        projected64, _, _ = synthesize(analyzed64)
        projection_error = np.max(np.abs(projected64 - y64), axis=0)
        assert np.all(projection_error <= 1e-12)
        if name in ('original', 'constant'):
            scale = 1.0 if name == 'original' else .37
            assert np.max(np.abs(y64 - scale*x.astype(np.float64))) <= 1e-12
            assert all(v['relative_l2'] < 1e-12 for v in stats(intended, analyzed64).values())
        # Activar un solo canal: el canal restante debe permanecer idéntico.
        for channel in (0, 1):
            isolated = x.copy()
            isolated[:, 1-channel] = 0
            iso64, _, _ = synthesize(analyze(isolated) * mask)
            assert np.array_equal(iso64[:, channel], y64[:, channel])
            assert np.count_nonzero(iso64[:, 1-channel]) == 0
        results[name] = {
            'mask_range': [float(mask.min()), float(mask.max())],
            'sha256_mask_f64le': digest(mask), 'sha256_target_c128le': digest(intended),
            'sha256_output_f64le': digest(y64), 'sha256_output_f32le': digest(y32),
            'sha256_reanalyzed_f64_c128le': digest(analyzed64),
            'sha256_reanalyzed_f32_c128le': digest(analyzed32),
            'stft_consistency_before_float32': stats(intended, analyzed64),
            'stft_consistency_after_float32': stats(intended, analyzed32),
            'stft_interior_before_float32': stats(intended[:, :, interior], analyzed64[:, :, interior]),
            'stft_border_before_float32': stats(intended[:, :, border], analyzed64[:, :, border]),
            'time_output_vs_numpy_wola': time_stats(oracle, y64),
            'time_float32_vs_float64': time_stats(y64, y32),
            'projection_second_synthesis_max_abs_lr': projection_error.tolist(),
            'coverage_min': min_coverage, 'output_length': int(len(y32)),
        }
        if name in ('original', 'constant'):
            scale = 1.0 if name == 'original' else .37
            results[name]['time_vs_unmodified_or_scaled_input'] = time_stats(scale*x.astype(np.float64), y64)
    # Una inconsistencia medible se informa, no se trata como fallo WOLA.
    for channel in ('L', 'R'):
        assert (results['variable']['stft_consistency_before_float32'][channel]['relative_l2'] >
                1e4 * results['original']['stft_consistency_before_float32'][channel]['relative_l2'])
    return {
        'schema': 'c3-d08-synthetic-v1',
        'parameters': {'sample_rate': RATE, 'n_fft': FFT, 'hop': HOP, 'window': 'periodic_hann',
                       'analysis_fft': 'rfft forward unnormalized', 'synthesis_fft': 'irfft 1/N',
                       'window_synthesis': 'same Hann; divide by sum of squares',
                       'padding': 'zero centered; final zero-padding to support last frame',
                       'n_samples': N, 'n_frames': FRAMES, 'chunk_frames': CHUNK,
                       'first_span': [int(starts[0]), int(starts[0] + FFT)],
                       'last_span': [int(starts[-1]), int(starts[-1] + FFT)],
                       'interior_frames': int(interior.sum()), 'border_frames': int(border.sum()),
                       'mask_constant': .37, 'variable_formula': '.5 + .35*cos(2*pi*bin/241 + .37*frame + .31*channel)',
                       'tolerance_oracle_max_abs': 2e-15, 'tolerance_identity_max_abs': 1e-12,
                       'tolerance_original_relative_stft': 1e-12},
        'sha256_input_f32le': digest(x), 'sha256_original_stft_c128le': digest(X),
        'cases': results, 'actual_adaptive_sdv': adaptive_motor(), 'C7': 'NOT_EXECUTED',
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True, help='Ruta de resultados JSON')
    args = parser.parse_args()
    first, second = execute(), execute()
    assert first == second, 'Resultados o hashes no reproducibles en el mismo entorno'
    first['reproducibility'] = 'identical_arrays_hashes_and_metrics_two_runs_same_environment'
    Path(args.output).write_text(json.dumps(first, indent=2, sort_keys=True, allow_nan=False) + '\n')
    for case, values in first['cases'].items():
        print(f"{case}: relative_stft_L={values['stft_consistency_before_float32']['L']['relative_l2']:.9g} "
              f"relative_stft_R={values['stft_consistency_before_float32']['R']['relative_l2']:.9g} "
              f"coverage_min={values['coverage_min']:.9g}")
    actual = first['actual_adaptive_sdv']['stft_consistency_after_float32']
    print(f"adaptive_motor_sdv: relative_stft_L={actual['L']['relative_l2']:.9g} "
          f"relative_stft_R={actual['R']['relative_l2']:.9g}")
    print('PASS: roundtrip, WOLA independiente, reanálisis, L/R y repetición exacta; C7 NOT_EXECUTED')
    print('Resultados:', args.output)


if __name__ == '__main__':
    main()
