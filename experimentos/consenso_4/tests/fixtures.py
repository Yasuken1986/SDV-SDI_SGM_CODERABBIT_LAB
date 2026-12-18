"""Deterministic synthetic WAVs and explicit test parameters."""
import copy
from hashlib import sha256
import json

import numpy as np
import soundfile as sf


CONFIG = {
    "stat_mode": "cov_gls_simplex", "calibration_source": "blind_per_window",
    "fusion_domain": "mask_stft", "mask_extraction_mode": "projected_real",
    "stft": {"n_fft": 8, "hop_length": 4, "window": "hann_periodic", "center_padding": "zero"},
    "projected_epsilon_power": 1e-10, "projection_min_mix_power": 1e-12,
    "analysis_window_frames": 3, "band_edges_bins": [0, 5], "stat_min_valid_cells": 2,
    "stat_min_mean_mix_power": 1e-12, "min_model_weight": .1, "shrinkage_mode": "fixed_delta",
    "shrinkage_delta": .2, "min_variance_floor": 1e-4, "deg_variance_tol": 1e-10,
    "gamma_prior": .1, "max_cov_cond": 100, "sum_tol": 1e-12, "den_eps": 1e-12,
    "stft_roundtrip_tol": 1e-12, "tau_unc": 1e-3,
    "qp": {"max_active_sets": 7, "stationarity_tol": 1e-10, "complementarity_tol": 1e-10},
}


def dump(path, value):
    path.write_text(json.dumps(value), encoding="utf-8")


def fixture(root, *, mute_right=False, zero=False, right_gain=1.0):
    rng = np.random.default_rng(192)
    mix = rng.uniform(-.5, .5, (31, 2))
    if mute_right or zero:
        mix[:, 1] = 0
    if zero:
        mix[:, 0] = 0

    def write(name, data):
        p = root / f"{name}.wav"
        sf.write(p, data, 8000, subtype="DOUBLE")
        return dict(path=p.name, sha256=sha256(p.read_bytes()).hexdigest())

    descriptor = write("mix", mix)
    manifest = dict(synthetic_fixture=True, mix=descriptor)
    config = {}
    for name, scope, offset in (("branch_sdv", "instrumental", 0), ("branch_sdi", "vocal", .03)):
        config[name] = copy.deepcopy(CONFIG)
        manifest[name] = []
        for i, gain in enumerate((.2, .38, .61)):
            stem = mix * (gain+offset + .02*rng.normal(size=mix.shape))
            stem[:, 1] *= right_gain
            # Keep inputs distinguishable even for an all-zero Mix.
            if zero:
                stem[0, 0] = gain + offset
            item = write(f"{name}-{i}", stem)
            manifest[name].append(dict(**item, model_id=f"m{i}", target_scope=scope,
                                       source_mix_sha256=descriptor["sha256"], residual_offset=0,
                                       residual_trim=0, residual_latency=0, polarity="coherent"))
    dump(root / "config.json", config)
    dump(root / "manifest.json", manifest)
    return config, manifest


if __name__ == "__main__":
    import argparse
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    root = parser.parse_args().directory
    root.mkdir(exist_ok=False)
    fixture(root)
