"""Transformaciones de fixtures artificiales para la adenda de Inv. 3."""
import json

import numpy as np
import soundfile as sf

# Se reutiliza únicamente el generador de datos, sin importar el runner anterior.
from auditorias.validacion_inv3.fixtures import RATE, corpus, digest, pair, write_json


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def offset(root, row):
    path = root / row["alignment"]["evidence_ref"]
    evidence = load(path)
    evidence["declared_offset_samples"] = 1
    write_json(path, evidence)


def identity(root, row, *, id_=None, source=None, root_id=None):
    """Reescribir el expediente junto con el candidato, evitando fallos colaterales."""
    if id_ is not None:
        row["id"] = id_
    if source is not None:
        row.update({k: source[k] for k in ("file_path", "sha256")})
    if root_id is not None:
        row["lineage"]["source_ids"] = [root_id]
    path = root / row["origin"]["source_ref"]
    record = load(path)
    record["estimates"][0].update({k: row[k] for k in ("id", "sha256", "lineage")})
    write_json(path, record)
    path = root / row["alignment"]["evidence_ref"]
    evidence = load(path)
    evidence["estimate_sha256"] = row["sha256"]
    write_json(path, evidence)


def read(path):
    return sf.read(path, dtype="float32", always_2d=True)[0]


def samples_hash(x):
    from hashlib import sha256
    return sha256(np.asarray(x, dtype="<f4").tobytes()).hexdigest()


def left_only(root, manifest):
    # Perturbar solo una estimación, conservando sin cambios Mix y demás entradas.
    row = manifest["inst_estimates"][0]
    original = root / row["file_path"]
    samples = read(original)
    samples[:, 0] *= -2
    changed = root / "left-only.wav"
    sf.write(changed, samples, RATE, subtype="FLOAT")
    identity(root, row, source={"file_path": changed.name, "sha256": digest(changed)})
    return original, changed
