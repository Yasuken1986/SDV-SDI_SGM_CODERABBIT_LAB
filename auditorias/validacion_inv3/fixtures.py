"""CodeRabbit: fixtures deterministas; todos los WAV se generan en un temporal."""
import hashlib
import json

import numpy as np
import soundfile as sf

RATE = 44100
N = 4096


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, allow_nan=False), encoding="utf-8")


def config(role="vocal"):
    scales = dict(mix_energy_floor=1e-8, proj_excess_scale=1)
    transient = dict(hpss_time_kernel=3, hpss_freq_kernel=3, hpss_gamma=2,
                     flux_scale=1, flux_mix_weight=0.5)
    if role == "vocal":
        scales["sil_ratio_scale"] = 1
    else:
        scales.update(decay_slope_scale=1, rel_span_scale=1)
        transient.update(vad_attack_ms=2, vad_release_ms=6)
    return dict(fusion_domain="mask_stft", adaptive_mode="subband_soft_gating",
                mask_extraction_mode="projected_real", projected_epsilon_power=1e-10,
                band_scheme="custom_hz_edges", band_edges_hz=[0, 500, 22050],
                vocal_band_hz=[100, 6000], energy_floors_and_scales=scales,
                transient_params=transient, gating_params=dict(softmax_temperature=1,
                    alpha_reg=1, alpha_pen=1, band_smooth_radius=0, temporal_ema=0),
                safety_fallback=dict(den_eps=1e-12, sum_tol=1e-8))


def wav(root, name, i, n=N):
    t = np.arange(n) / RATE
    values = np.column_stack((.22 * np.sin(2*np.pi*(210+19*i)*t),
                              .16 * np.cos(2*np.pi*(350+13*i)*t)))
    path = root / (name + ".wav")
    sf.write(path, values, RATE, subtype="FLOAT")
    return dict(file_path=path.name, sha256=digest(path), format="WAV", subtype="FLOAT",
                bits=32, channels=2, sample_rate=RATE, num_samples=n)


def corpus(root, *, short=()):
    mix = dict(wav(root, "mix", 0), session_id="synthetic-session")
    manifest = dict(mix_original=mix)
    for branch, role, key, scope in (
        ("sdv", "instrumental", "inst_estimates", "instrumental_full"),
        ("sdi", "vocal", "voc_estimates", "full_vocal_with_reverb"),
    ):
        cfg = config(role)
        cfg["complementarity_ref"] = branch + "-pair.json"
        manifest["branch_" + branch] = cfg
        rows = []
        for j in range(2 if branch == "sdi" else 3):
            name = branch + str(j)
            signal = wav(root, name, j+1+(3 if branch=="sdi" else 0),
                         N-1 if name in short else N)
            link = dict(source_mix_sha256=mix["sha256"], session_id=mix["session_id"])
            leaf = dict(id=name, sha256=signal["sha256"], role=role, target_scope=scope,
                        model_name=name, family="synthetic", transformations=[],
                        lineage=dict(kind="direct", parent_ids=[], source_ids=[name]))
            write_json(root/(name+"-origin.json"), dict(link, run_id=name, estimates=[leaf]))
            write_json(root/(name+"-alignment.json"), dict(link,
                       estimate_sha256=signal["sha256"], status="VERIFIED", conclusion="fixture",
                       same_sample_index=True, declared_offset_samples=0, declared_trim_samples=0,
                       known_residual_lag_samples=0, declared_polarity_inverted=False))
            rows.append(dict({**signal, **leaf, **link}, domain_origin="waveform",
                        representation="waveform", origin=dict(run_id=name, source_ref=name+"-origin.json"),
                        alignment=dict(status="VERIFIED", evidence_ref=name+"-alignment.json")))
        manifest[key] = rows
        pair(root, branch, [row["id"] for row in rows[:2]])
    return manifest


def pair(root, branch, ids):
    write_json(root/(branch+"-pair.json"), dict(estimate_ids=ids, regime="synthetic",
               strengths={key: f"contraste {i}" for i, key in enumerate(ids)},
               source_ref="mix.wav"))
