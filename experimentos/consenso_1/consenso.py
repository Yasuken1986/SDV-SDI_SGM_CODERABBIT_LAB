"""C1: arithmetic and static consensus on locally supplied stereo WAV files."""

import argparse
import hashlib
import io
import json
import math
import re
import shutil
from functools import cache
from pathlib import Path

import numpy as np
import soundfile as sf


CORE4 = {
    "M01_BS124": "BS Roformer 124 bands",
    "M02_MEL": "MelBand Roformer",
    "M03_POLAR124": "BS PolarFormer 124 bands",
    "M04_SUB": "Sub Roformer",
}
# Referencia aprobada de C1; son identificadores declarados, no una consulta
# ni una garantía de disponibilidad actual en el catálogo del proveedor.
CORE4_CONFIG = {
    "M01_BS124": (40, ("171",), {"add_opt2": "2", "add_opt3": "0"}),
    "M02_MEL": (48, ("11", "4"), {"add_opt2": "2"}),
    "M03_POLAR124": (123, ("163",), {"add_opt2": "2"}),
    "M04_SUB": (146, ("189",), {}),
}
# Ficha consolidada C1 V2, §6.1: etiquetas observadas de salida por rama.
CORE4_STEMS = {
    "M01_BS124": {"sdv": "other", "sdi": "vocals"},
    "M02_MEL": {"sdv": "other", "sdi": "vocals"},
    "M03_POLAR124": {"sdv": "instrumental", "sdi": "vocals"},
    "M04_SUB": {"sdv": "instrum", "sdi": "vocals"},
}
SUBTYPES = {"PCM_16", "PCM_24", "FLOAT"}
ROLES = {"sdv": "instrumental", "sdi": "vocal"}
REVIEW_CHECKS = (
    "request_origin", "response_and_download_origin", "timeline_bounds",
    "timeline_continuity", "processing_history",
)
RMS_LIMIT = 1e-6
PEAK_LIMIT = 1e-5


class Blocked(ValueError):
    """An input, precondition, or output cannot be accepted."""


def require(ok, message):
    if not ok:
        raise Blocked(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def mapping(value, label):
    require(isinstance(value, dict), f"{label}: se esperaba un objeto")
    return value


def field(record, key):
    value = record.get(key)
    require(isinstance(value, str) and bool(value.strip()), f"{key}: texto obligatorio")
    return value


def positive_int(value, label):
    require(type(value) is int and value > 0, f"{label}: entero positivo obligatorio")
    return value


def number(value, label):
    require(type(value) in (int, float), f"{label}: número obligatorio")
    try:
        result = float(value)
    except OverflowError as exc:
        raise Blocked(f"{label}: fuera de rango") from exc
    require(math.isfinite(result), f"{label}: valor no finito")
    return result


def pairs(items):
    result = {}
    for key, value in items:
        require(key not in result, f"JSON: clave duplicada: {key}")
        result[key] = value
    return result


def invalid_constant(value):
    raise Blocked(f"JSON: constante no finita: {value}")


def parse(data, label):
    try:
        return mapping(
            json.loads(data, object_pairs_hook=pairs, parse_constant=invalid_constant,
                       parse_float=lambda value: number(float(value), label)), label
        )
    except Blocked:
        raise
    except (ValueError, RecursionError) as exc:
        raise Blocked(f"{label}: JSON ilegible") from exc


def local_bytes(root, descriptor):
    raw_path = field(descriptor, "file_path")
    require("\x00" not in raw_path, "file_path: ruta inválida")
    relative = Path(raw_path)
    require(not relative.is_absolute(), "se requiere una ruta relativa")
    expected = field(descriptor, "sha256")
    require(re.fullmatch(r"[0-9a-fA-F]{64}", expected) is not None, "SHA-256 inválido")
    try:
        path = (root / relative).resolve(strict=True)
    except (RuntimeError, UnicodeError) as exc:
        raise Blocked(f"{relative}: ruta inválida") from exc
    require(path.is_relative_to(root) and path.is_file(), "ruta fuera del caso o no regular")
    data = path.read_bytes()
    require(digest(data) == expected.lower(), f"{relative}: SHA-256 no coincide")
    return path, data


def audio(root, descriptor):
    path, data = local_bytes(root, descriptor)
    with sf.SoundFile(io.BytesIO(data)) as reader:
        require(reader.format == "WAV" and reader.subtype in SUBTYPES,
                f"{path.name}: formato o subtipo no admitido")
        require(reader.channels == 2 and reader.frames > 0 and reader.samplerate > 0,
                f"{path.name}: geometría WAV inválida")
        info = {"sha256": digest(data), "format": reader.format, "subtype": reader.subtype,
                "channels": reader.channels, "frames": reader.frames,
                "sample_rate": reader.samplerate,
                "duration_seconds": reader.frames / reader.samplerate}
        for key in ("channels", "frames", "sample_rate"):
            require(positive_int(descriptor.get(key), key) == info[key],
                    f"{path.name}: {key} no coincide con la cabecera")
        require(field(descriptor, "subtype") == info["subtype"],
                f"{path.name}: subtipo declarado incorrecto")
        require(number(descriptor.get("duration_seconds"), "duration_seconds")
                == info["duration_seconds"], f"{path.name}: duración declarada incorrecta")
        samples = reader.read(dtype="float64", always_2d=True)
    require(samples.shape == (info["frames"], 2) and np.isfinite(samples).all(),
            f"{path.name}: lectura incompleta o muestras no finitas")
    require(np.any(samples), f"{path.name}: silencio digital completo inesperado")
    return path, samples, info


def config_identity(config):
    """Compare JSON values including types (true, 1 and 1.0 differ)."""
    try:
        return json.dumps(config, sort_keys=True, separators=(",", ":"), allow_nan=False)
    except ValueError as exc:
        raise Blocked("configuración MVSEP contiene un valor JSON no finito") from exc


def observed_value(document, locator):
    require(isinstance(locator, list) and bool(locator), "localizador JSON vacío o inválido")
    value = document
    for part in locator:
        if isinstance(value, dict) and isinstance(part, str) and part in value:
            value = value[part]
        elif isinstance(value, list) and type(part) is int and 0 <= part < len(value):
            value = value[part]
        else:
            raise Blocked("el localizador JSON no existe en su artefacto")
    return value


def select_fields(document, locators, fields, label):
    locators = mapping(locators, label)
    require(set(locators) == set(fields), f"{label}: campos de origen incompletos")
    return {key: observed_value(document, locators[key]) for key in fields}


def artifact_fields(root, record, fields, label):
    record = mapping(record, label)
    descriptor = mapping(record.get("artifact"), f"artefacto {label}")
    locators = mapping(record.get("locators"), f"localizadores {label}")
    _, packet = local_bytes(root, descriptor)
    document = parse(packet, f"original {label}")
    observed = select_fields(document, locators, fields, label)
    return observed, digest(packet), locators


def read_reviews(path, case_root):
    """Read the registry selected by the trusted caller, never by a case."""
    require(path is not None, "falta el registro externo de revisión independiente")
    try:
        source = Path(path).resolve(strict=True)
    except (OSError, RuntimeError, ValueError) as exc:
        raise Blocked("no se puede resolver el registro externo de revisión") from exc
    require(not source.is_relative_to(case_root)
            and not case_root.is_relative_to(source.parent) and source.is_file(),
            "el registro y sus respaldos requieren un directorio separado del caso")
    raw = source.read_bytes()
    registry = parse(raw, "registro externo de revisión")
    entries = registry.get("reviews")
    require(type(registry.get("version")) is int and registry.get("version") == 1
            and isinstance(entries, list), "registro de revisión: se requiere versión 1 y lista reviews")
    indexed = {}
    for item in entries:
        review = mapping(item, "entrada del registro de revisión")
        key = tuple(field(review, name) for name in
                    ("request_sha256", "response_sha256", "download_sha256"))
        require(all(re.fullmatch(r"[0-9a-f]{64}", value) for value in key),
                "registro de revisión: SHA-256 inválido")
        require(key not in indexed, "registro de revisión: entrada duplicada para los artefactos")
        indexed[key] = review
    return source.parent, digest(raw), indexed


def operational_review(reviews, packet_hashes, binding, info, locators):
    root, registry_sha, indexed = reviews()
    review = indexed.get((packet_hashes["request"], packet_hashes["response"],
                          binding["download_sha256"]))
    require(review is not None, "sin revisión independiente para solicitud, respuesta y descarga")
    identity = {key: field(review, key) for key in
                ("reviewer_id", "review_reference", "reviewed_at")}
    approved = mapping(review.get("binding"), "identidad revisada")
    require(config_identity(approved) == config_identity(binding),
            "la revisión no corresponde al Mix, trabajo, modelo, configuración o salida")
    require(config_identity(mapping(review.get("artifact_locators"), "localizadores revisados"))
            == config_identity(locators), "los localizadores no coinciden con los revisados")
    geometry = {key: info[key] for key in ("channels", "sample_rate", "frames",
                                          "duration_seconds", "format", "subtype")}
    reviewed_geometry = mapping(review.get("geometry"), "metadatos revisados")
    require(config_identity(reviewed_geometry) == config_identity(geometry),
            "los metadatos revisados no coinciden con la cabecera comprobada")
    checks = mapping(review.get("checks"), "controles independientes")
    verified = {}
    for name in REVIEW_CHECKS:
        check = mapping(checks.get(name), name)
        require(check.get("result") == "consistent",
                f"revisión independiente: control insuficiente o contradictorio: {name}")
        descriptor = mapping(check.get("artifact"), f"{name}: artefacto de respaldo")
        _, data = local_bytes(root, descriptor)
        verified[name] = {"artifact_sha256": digest(data), "result": "consistent",
                          "reference": field(check, "reference")}
    return {"registry_sha256": registry_sha, **identity, "geometry": geometry, "checks": verified}


def evidence(root, row, info, mix, role, reviews):
    """Extract claims from the checked artifact bytes, never from copied values."""
    _, raw = local_bytes(root, mapping(row.get("evidence"), "evidence"))
    record = parse(raw, "registro de referencias")
    job = field(row, "mvsep_job_id")
    model = {key: field(row, key) for key in ("model_id", "model_name", "model_family")}
    config = mapping(row.get("mvsep_config"), "mvsep_config")
    require(set(config) <= {"mvsep_sep_type", "add_opt1", "add_opt2", "add_opt3"},
            "opciones MVSEP no reconocidas por el esquema local")
    positive_int(config.get("mvsep_sep_type"), "mvsep_sep_type")
    common = {"job_id": job, "model": model, "mvsep_config": config}
    expected_request = {**common, "mix_sha256": mix["sha256"]}
    name = field(row, "source_output_name")
    out = {"name": name, "role": role, "download_sha256": info["sha256"]}
    request, request_sha, request_locators = artifact_fields(
        root, record.get("request"), expected_request, "request"
    )
    response_record = mapping(record.get("response"), "response")
    response_fields = {**common, "output": None}
    response, response_sha, response_locators = artifact_fields(
        root, response_record, response_fields, "response"
    )
    # Resolve all output fields relative to one observed output object.
    output_locators = response_record.get("output_locators")
    output = select_fields(mapping(response.get("output"), "salida observada"), output_locators,
                           out, "salida de la respuesta")
    response["output"] = output
    request["mix_sha256"] = field(request, "mix_sha256").lower()
    output["download_sha256"] = field(output, "download_sha256").lower()
    require(config_identity(request) == config_identity(expected_request),
            "el contenido de la solicitud no coincide con el Mix, trabajo, modelo y configuración declarados")
    require(config_identity(response) == config_identity({**common, "output": out}),
            "el contenido de la respuesta no coincide con trabajo, modelo, configuración, etiqueta, rol o SHA")
    packet_hashes = {"request": request_sha, "response": response_sha}
    binding = {**common, "mix_sha256": mix["sha256"], "source_output_name": name,
               "download_sha256": info["sha256"], "role": role}
    locators = {"request": request_locators, "response": response_locators,
                "response_output": output_locators}
    review = operational_review(reviews, packet_hashes, binding, info, locators)
    return {"record_sha256": digest(raw), "artifacts_sha256": packet_hashes,
            "artifact_locators": locators, "operational_review": review,
            "mix_sha256": mix["sha256"], "role": role,
            "model": model, "mvsep_config": request["mvsep_config"],
            "job_id": job, "source_output_name": name}


def duplicates(manifests):
    """Block every branch implicated; no order-dependent winner."""
    keys = {}
    for branch, rows in manifests.items():
        for row in rows:
            if not isinstance(row, dict):
                continue
            for key in ("id", "sha256"):
                value = row.get(key)
                if isinstance(value, str):
                    if key == "sha256":
                        value = value.lower()
                    keys.setdefault((key, value), []).append(branch)
    return {branch for owners in keys.values() if len(owners) > 1 for branch in owners}


def core4_config_valid(model_id, config):
    """Require exactly the approved options without changing stored JSON types."""
    if not isinstance(model_id, str) or model_id not in CORE4_CONFIG or not isinstance(config, dict):
        return False
    sep, options, required = CORE4_CONFIG[model_id]
    if set(config) != {"mvsep_sep_type", "add_opt1", *required}:
        return False
    if type(config["mvsep_sep_type"]) is not int or config["mvsep_sep_type"] != sep:
        return False

    def matches(value, expected):
        return (type(value) is str and value == expected) or (
            type(value) is int and str(value) == expected
        )

    return (any(matches(config.get("add_opt1"), option) for option in options)
            and all(matches(config.get(key), value) for key, value in required.items()))


def load_branch(root, rows, branch, profile, mix, reviews):
    require(len(rows) >= 2, "se requieren al menos dos estimaciones por rama")
    if profile == "core4":
        require(len(rows) == 4, "Core-4 exige cuatro estimaciones por rama")
    entries, guides = [], []
    for item in rows:
        row = mapping(item, "entrada")
        name = field(row, "id")
        require(row.get("branch") == branch and row.get("role") == ROLES[branch],
                f"{name}: rama o rol incompatible")
        require(row.get("domain_origin") == "waveform_file", f"{name}: origen incompatible")
        if profile == "core4":
            require(core4_config_valid(row.get("model_id"), row.get("mvsep_config")),
                    f"{name}: configuración no corresponde a Core-4 aprobado")
        _, data, info = audio(root, row)
        require(info["sha256"] != mix["sha256"], f"{name}: coincide con el Mix Original")
        require(all(info[key] == mix[key] for key in ("sample_rate", "frames", "duration_seconds")),
                f"{name}: frecuencia, frames o duración distintos del Mix")
        link = evidence(root, row, info, mix, ROLES[branch], reviews)
        if profile == "core4":
            model_id = link["model"]["model_id"]
            stem = link["source_output_name"]
            expected = CORE4_STEMS.get(model_id, {}).get(branch)
            require(expected is not None and stem == expected,
                    f"{name}: stem Core-4 incompatible para {model_id} en {branch.upper()} "
                    f"({ROLES[branch]}): observado {stem!r}, esperado {expected!r}")
        entries.append({"id": name, "file_path": field(row, "file_path"),
                        "audio": info, "provenance": link})
        guides.append(data)
    if profile == "core4":
        require({e["provenance"]["model"]["model_id"]: e["provenance"]["model"]["model_name"]
                 for e in entries} == CORE4, "identidad de modelos Core-4 incompatible")
        require(len({e["provenance"]["job_id"] for e in entries}) == 4,
                "Core-4 exige cuatro trabajos distintos")
    return entries, guides


def window(spec, n):
    require(isinstance(spec, str), "especifique una ventana por nombre")
    require(spec in ("hann", "sqrt_hann", "hann_periodic", "sqrt_hann_periodic"),
            "ventana no admitida")
    base = np.hanning(n + 1)[:-1] if spec.endswith("_periodic") else np.hanning(n)
    return np.sqrt(base) if spec.startswith("sqrt_") else base


class Transform:
    def __init__(self, config, frames):
        config = mapping(config, "stft_params")
        self.n = n = positive_int(config.get("n_fft"), "n_fft")
        self.hop = hop = positive_int(config.get("hop_length"), "hop_length")
        require(n % hop == 0, "hop_length debe dividir n_fft")
        require(config.get("center_padding") == "zero", "declare center_padding=zero")
        self.analysis = window(config.get("analysis_window"), n)
        self.synthesis = window(config.get("synthesis_window"), n)
        self.product = self.analysis * self.synthesis
        overlaps = self.product.reshape(-1, hop).sum(axis=0)
        require(np.all(overlaps > 0), "NOLA incumplida en régimen periódico")
        # Only floating-point roundoff is allowed in the constant overlap sum.
        guard = np.finfo(float).eps * n * float(np.max(overlaps))
        require(np.ptp(overlaps) <= guard, "COLA incumplida para el par de ventanas")
        self.pad = n
        self.frames = frames
        self.length = frames + 2 * self.pad
        self.offsets = range(0, self.length - n + 1, hop)
        self.mass = np.zeros(self.length)
        for start in self.offsets:
            self.mass[start:start+n] += self.product
        self.keep = slice(self.pad, self.pad + frames)
        require(np.all(self.mass[self.keep] > 0), "NOLA incumplida en muestras de borde")

    def pad_signal(self, signal):
        return np.pad(signal, (self.pad, self.pad))

    def analyze(self, padded, start):
        return np.fft.rfft(padded[start:start+self.n] * self.analysis)

    def accumulate(self, result, start, spectrum):
        result[start:start+self.n] += np.fft.irfft(spectrum, n=self.n) * self.synthesis

    def crop(self, result):
        out = result[self.keep] / self.mass[self.keep]
        require(out.shape == (self.frames,) and np.isfinite(out).all(),
                "iSTFT no recuperó N muestras finitas")
        return out

    def roundtrip(self, mix, metrics):
        for col, name in enumerate(("L", "R")):
            original = mix[:, col]
            padded = self.pad_signal(original)
            result = np.zeros(self.length)
            for start in self.offsets:
                self.accumulate(result, start, self.analyze(padded, start))
            rebuilt = self.crop(result)
            peak = float(np.max(np.abs(original)))
            if peak == 0:
                relative_rms = relative_peak = 0.0 if not np.any(rebuilt) else None
            else:
                error = (rebuilt - original) / peak
                relative_rms = float(np.linalg.norm(error) / np.linalg.norm(original / peak))
                relative_peak = float(np.max(np.abs(error)))
            metrics[name] = {"relative_rms": relative_rms, "normalized_max": relative_peak}
        require(all(m["relative_rms"] is not None and m["relative_rms"] <= RMS_LIMIT
                    and m["normalized_max"] <= PEAK_LIMIT for m in metrics.values()),
                "error de reconstrucción STFT/iSTFT supera los límites de Cris")

    def complex_stft(self, mix, guides, weights=None, *, frame_weights=None, joint_weights=None):
        output = np.empty_like(mix)
        for col, channel in enumerate(("L", "R")):
            stems = [self.pad_signal(guide[:, col]) for guide in guides]
            removal = np.zeros(self.length)
            for frame, start in enumerate(self.offsets):
                current = joint_weights(frame) if joint_weights is not None else (
                    frame_weights[:, frame] if frame_weights is not None else weights)
                spectrum = np.zeros(self.n // 2 + 1, dtype=np.complex128)
                context = f"complex_stft canal {channel}, trama {frame}"
                with np.errstate(over="ignore", invalid="ignore"):
                    for index, stem in enumerate(stems):
                        estimate = self.analyze(stem, start)
                        require(np.isfinite(estimate).all(),
                                f"{context}, guía {index + 1}: espectro no finito")
                        weight = 1 / len(stems) if current is None else current[index]
                        spectrum += weight * estimate
                    require(np.isfinite(spectrum).all(), f"{context}: consenso no finito")
                    self.accumulate(removal, start, spectrum)
            with np.errstate(over="ignore", invalid="ignore"):
                output[:, col] = mix[:, col] - self.crop(removal)
            require(np.isfinite(output[:, col]).all(), f"complex_stft canal {channel}: resta no finita")
        return output

    def projected(self, mix, guides, epsilon, weights=None, *, frame_weights=None, joint_weights=None):
        output = np.empty_like(mix)
        for col, channel in enumerate(("L", "R")):
            x = self.pad_signal(mix[:, col])
            stems = [self.pad_signal(g[:, col]) for g in guides]
            result = np.zeros(self.length)
            for frame, start in enumerate(self.offsets):
                spectrum = self.analyze(x, start)
                context = f"projected_real canal {channel}, trama {frame}"
                # Classify invalid arithmetic before clipping can hide infinities.
                with np.errstate(over="ignore", invalid="ignore"):
                    den = np.abs(spectrum) ** 2 + epsilon
                require(np.isfinite(den).all(), f"{context}: denominador no finito")
                mask = np.zeros_like(den)
                current = weights if frame_weights is None else frame_weights[:, frame]
                if joint_weights is not None:
                    current = joint_weights(frame)
                for guide, stem in enumerate(stems, 1):
                    estimate = self.analyze(stem, start)
                    with np.errstate(over="ignore", invalid="ignore"):
                        numerator = (estimate * spectrum.conj()).real
                    require(np.isfinite(numerator).all(),
                            f"{context}, guía {guide}: numerador no finito")
                    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
                        ratio = numerator / den
                    require(np.isfinite(ratio).all(),
                            f"{context}, guía {guide}: cociente no finito")
                    clipped = np.clip(ratio, 0, 1)
                    mask += clipped if current is None else current[guide - 1] * clipped
                consensus = mask / len(stems) if current is None else mask
                self.accumulate(result, start, (1 - consensus) * spectrum)
            output[:, col] = self.crop(result)
        return output

    def magnitude_ratio(self, mix, guides, epsilon, weights=None, *, frame_weights=None, joint_weights=None):
        output = np.empty_like(mix)
        for col, channel in enumerate(("L", "R")):
            x = self.pad_signal(mix[:, col])
            stems = [self.pad_signal(guide[:, col]) for guide in guides]
            result = np.zeros(self.length)
            for frame, start in enumerate(self.offsets):
                spectrum = self.analyze(x, start)
                context = f"magnitude_ratio canal {channel}, trama {frame}"
                with np.errstate(over="ignore", invalid="ignore"):
                    den = np.abs(spectrum) + epsilon
                require(np.isfinite(den).all(), f"{context}: denominador no finito")
                mask = np.zeros_like(den)
                current = weights if frame_weights is None else frame_weights[:, frame]
                if joint_weights is not None:
                    current = joint_weights(frame)
                for index, stem in enumerate(stems):
                    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
                        ratio = np.abs(self.analyze(stem, start)) / den
                    require(np.isfinite(ratio).all(),
                            f"{context}, guía {index + 1}: cociente no finito")
                    clipped = np.clip(ratio, 0, 1)
                    mask += clipped if current is None else current[index] * clipped
                consensus = mask / len(stems) if current is None else mask
                self.accumulate(result, start, (1 - consensus) * spectrum)
            output[:, col] = self.crop(result)
        return output


def waveform(mix, guides, weights=None):
    removal = np.zeros_like(mix)
    if weights is None:
        for guide in guides:
            removal += guide
        return mix - removal / len(guides)
    for weight, guide in zip(weights, guides, strict=True):
        removal += weight * guide
    return mix - removal


def static_weights(values, count):
    require(isinstance(values, list) and len(values) == count,
            "weights: vector explícito con longitud K obligatorio")
    weights = [number(value, f"weights[{index}]") for index, value in enumerate(values)]
    require(all(weight >= 0 for weight in weights), "weights: se requieren pesos no negativos")
    try:
        total = math.fsum(weights)
    except OverflowError as exc:
        raise Blocked("weights: suma fuera de rango") from exc
    require(abs(total - 1.0) <= 1e-12, "weights: la suma debe ser unitaria")
    return weights


def frequency_band_weights(values, count, bins):
    """Validate explicit partitions and return the actual K × F weights."""
    values = mapping(values, "weights")
    require(set(values) == {"alpha", "phi"}, "weights requiere alpha y phi")
    alpha, phi = values["alpha"], values["phi"]
    require(isinstance(alpha, list) and len(alpha) == count and
            all(isinstance(row, list) for row in alpha), "alpha: forma K x B obligatoria")
    bands = len(alpha[0]) if alpha else 0
    require(bands >= 2 and all(len(row) == bands for row in alpha),
            "alpha: forma K x B con B >= 2 obligatoria")
    require(isinstance(phi, list) and len(phi) == bands and
            all(isinstance(row, list) and len(row) == bins for row in phi),
            "phi: forma B x F obligatoria")
    a = [[number(v, f"alpha[{k},{b}]") for b, v in enumerate(row)]
         for k, row in enumerate(alpha)]
    p = [[number(v, f"phi[{b},{f}]") for f, v in enumerate(row)]
         for b, row in enumerate(phi)]
    require(all(v >= 0 for row in a + p for v in row),
            "alpha y phi requieren valores no negativos")
    try:
        require(all(abs(math.fsum(a[k][b] for k in range(count)) - 1) <= 1e-12
                    for b in range(bands)), "alpha: cada banda debe sumar 1")
        require(all(abs(math.fsum(p[b][f] for b in range(bands)) - 1) <= 1e-12
                    for f in range(bins)), "phi: cada frecuencia debe sumar 1")
        weights = [[math.fsum(a[k][b] * p[b][f] for b in range(bands))
                    for f in range(bins)] for k in range(count)]
        require(all(math.isfinite(v) and v >= 0 for row in weights for v in row),
                "pesos efectivos no finitos o negativos")
        require(all(abs(math.fsum(weights[k][f] for k in range(count)) - 1) <= 1e-12
                    for f in range(bins)), "pesos efectivos: cada frecuencia debe sumar 1")
    except OverflowError as exc:
        raise Blocked("pesos por banda: suma fuera de rango") from exc
    return np.asarray(weights, dtype=float), bands


def time_smooth_weights(config, count, frames):
    config = mapping(config, "weights de time_smooth")
    require(set(config) == {"values", "max_delta"}, "time_smooth requiere values y max_delta")
    max_delta = number(config["max_delta"], "max_delta")
    require(max_delta >= 0, "max_delta debe ser no negativo")
    rows = temporal_factor(config["values"], count, frames, "time_smooth")
    for k, row in enumerate(rows):
        for t in range(1, frames):
            require(abs(row[t] - row[t - 1]) <= max_delta,
                    f"time_smooth: variación superior a max_delta en guía {k}, trama {t}")
    return np.asarray(rows, dtype=float), max_delta


def temporal_factor(values, count, frames, scheme):
    require(count > 0 and frames > 0 and isinstance(values, list) and len(values) == count
            and all(isinstance(row, list) and len(row) == frames for row in values),
            f"{scheme}: values requiere forma K x T")
    rows = [[number(value, f"values[{k},{t}]") for t, value in enumerate(row)]
            for k, row in enumerate(values)]
    require(all(value >= 0 for row in rows for value in row),
            f"{scheme}: pesos no negativos obligatorios")
    for t, column in enumerate(zip(*rows)):
        try:
            total = math.fsum(column)
        except OverflowError as exc:
            raise Blocked(f"{scheme}: suma fuera de rango en trama {t}") from exc
        require(abs(total - 1.0) <= 1e-12, f"{scheme}: suma no unitaria en trama {t}")
    return rows


def time_frequency_weights(config, count, frames, bins):
    """Validate joint weights in frame order, retaining only adjacent K × F slices."""
    scheme = "time_frequency"
    config = mapping(config, "weights de time_frequency")
    require(set(config) == {"alpha", "phi", "values", "max_delta_time", "max_delta_frequency"},
            "time_frequency requiere alpha, phi, values, max_delta_time y max_delta_frequency")
    limits = {key: number(config[key], key)
              for key in ("max_delta_time", "max_delta_frequency")}
    require(all(value >= 0 for value in limits.values()),
            "time_frequency: los límites deben ser no negativos")
    w, bands = frequency_band_weights({key: config[key] for key in ("alpha", "phi")}, count, bins)
    g = np.asarray(temporal_factor(config["values"], count, frames, scheme), dtype=float)

    def joint(frame):
        with np.errstate(under="ignore"):
            weights = g[:, frame, None] * w
            mass = weights.sum(axis=0)
            # A common power of two cancels in W. Scale tiny positive
            # products before summation so rounding q cannot erase support.
            tiny = mass < np.finfo(float).tiny
            if tiny.any():
                mantissa_g, exponent_g = np.frexp(g[:, frame, None])
                mantissa_w, exponent_w = np.frexp(w[:, tiny])
                exponent = exponent_g + exponent_w
                mantissa = mantissa_g * mantissa_w
                supported = mantissa > 0
                shift = np.max(exponent, axis=0, where=supported, initial=-4096)
                relative = np.where(supported, exponent - shift, 0)
                weights[:, tiny] = np.ldexp(mantissa, relative)
                mass[tiny] = weights[:, tiny].sum(axis=0)
            invalid = ~np.isfinite(mass) | (mass <= 0)
            if invalid.any():
                raise Blocked(f"time_frequency: denominador inválido en trama {frame}, bin {invalid.argmax()}")
            weights /= mass
        return weights

    previous = None
    for frame in range(frames):
        current = joint(frame)
        require(np.isfinite(current).all() and np.all(abs(current.sum(axis=0) - 1) <= 1e-12),
                f"time_frequency: pesos conjuntos no unitarios en trama {frame}")
        invalid = abs(np.diff(current, axis=1)) > limits["max_delta_frequency"]
        if invalid.any():
            k, f = np.unravel_index(invalid.argmax(), invalid.shape)
            raise Blocked(f"time_frequency: supera max_delta_frequency en guía {k}, trama {frame}, bin {f + 1}")
        if previous is not None:
            invalid = abs(current - previous) > limits["max_delta_time"]
            if invalid.any():
                k, f = np.unravel_index(invalid.argmax(), invalid.shape)
                raise Blocked(f"time_frequency: supera max_delta_time en guía {k}, trama {frame}, bin {f}")
        previous = current
    return joint, {"K": count, "T": frames, "B": bands, "F": bins, **limits,
                   "normalized": True, "sum_absolute_tolerance": 1e-12, "shared_lr": True,
                   "temporal_factor": g.tolist(), "frequency_factor": w.tolist()}


def render_branch(config, mix, guides, report):
    config = mapping(config, "configuración de rama")
    domain = config.get("fusion_domain")
    scheme = config.get("weighting_scheme")
    require(scheme in ("arithmetic", "static", "frequency_bands", "time_smooth", "time_frequency"),
            "weighting_scheme debe ser arithmetic, static, frequency_bands, time_smooth o time_frequency")
    common = {"fusion_domain", "weighting_scheme"}
    weights = None
    if scheme == "static":
        weights = static_weights(config.get("weights"), len(guides))
        common.add("weights")
        report["weights_shared_lr"] = weights
    if domain == "waveform":
        require(scheme != "frequency_bands", "frequency_bands requiere mask_stft")
        require(scheme not in ("time_smooth", "time_frequency"), f"{scheme} requiere mask_stft")
        require(set(config) == common, "configuración incompatible con avg_wave")
        report["variant"] = "avg_wave"
        return waveform(mix, guides, weights)
    complex_domain = domain == "complex_stft"
    mode = "complex_stft" if complex_domain else config.get("mask_extraction_mode")
    require(complex_domain or (domain == "mask_stft" and mode in ("projected_real", "magnitude_ratio")),
            "se requiere waveform, complex_stft o mask_stft con projected_real o magnitude_ratio")
    if scheme in ("frequency_bands", "time_smooth", "time_frequency"):
        common.add("weights")
    common.add("stft_params")
    if not complex_domain:
        common.update(("mask_extraction_mode", "epsilon"))
    require(set(config) == common,
            f"configuración incompatible con {mode}")
    params = mapping(config["stft_params"], "stft_params")
    require(set(params) == {"n_fft", "hop_length", "analysis_window", "synthesis_window",
                           "center_padding"}, "stft_params incompletos o desconocidos")
    if not complex_domain:
        epsilon = number(config["epsilon"], "epsilon")
        units = "potencia" if mode == "projected_real" else "amplitud"
        require(epsilon > 0, f"epsilon de {units} debe ser positivo")
    report["variant"] = mode
    transform = Transform(params, len(mix))
    if scheme == "frequency_bands":
        weights, bands = frequency_band_weights(config.get("weights"), len(guides), transform.n // 2 + 1)
        report["weighting_scheme"] = scheme
        report["weights_shared_lr"] = weights.tolist()
        report["frequency_bands"] = {"K": len(guides), "B": bands, "F": transform.n // 2 + 1,
                                     "normalized": True, "sum_absolute_tolerance": 1e-12,
                                     "shared_lr": True}
    elif scheme == "time_smooth":
        weights, max_delta = time_smooth_weights(config["weights"], len(guides), len(transform.offsets))
        report["weighting_scheme"] = scheme
        report["weights_shared_lr"] = weights.tolist()
        report["time_smooth"] = {"K": len(guides), "T": len(transform.offsets),
                                 "max_delta": max_delta}
    elif scheme == "time_frequency":
        joint, details = time_frequency_weights(config["weights"], len(guides),
                                                len(transform.offsets), transform.n // 2 + 1)
        report["weighting_scheme"] = scheme
        report["time_frequency"] = details
    report["stft_geometry"] = {"padding_each_edge": transform.pad,
                              "crop_frames": transform.frames, "cola": True, "nola": True}
    report["roundtrip"] = {}
    transform.roundtrip(mix, report["roundtrip"])
    if complex_domain:
        report["weighting_scheme"] = scheme
        if scheme == "time_frequency":
            return transform.complex_stft(mix, guides, joint_weights=joint)
        if scheme == "time_smooth":
            return transform.complex_stft(mix, guides, frame_weights=weights)
        return transform.complex_stft(mix, guides, weights)
    if scheme == "time_frequency":
        extract = transform.projected if mode == "projected_real" else transform.magnitude_ratio
        return extract(mix, guides, epsilon, joint_weights=joint)
    if scheme == "time_smooth":
        extract = transform.projected if mode == "projected_real" else transform.magnitude_ratio
        return extract(mix, guides, epsilon, frame_weights=weights)
    if mode == "magnitude_ratio":
        return transform.magnitude_ratio(mix, guides, epsilon, weights)
    if weights is None:
        return transform.projected(mix, guides, epsilon)
    return transform.projected(mix, guides, epsilon, weights)


def encode(path, values, info):
    require(values.shape == (info["frames"], 2) and np.isfinite(values).all(),
            "salida no finita o geometría inesperada")
    subtype = info["subtype"]
    if subtype == "FLOAT":
        require(np.all(np.abs(values) <= np.finfo(np.float32).max),
                "salida fuera del rango FLOAT; no se limita")
        encoded = values.astype(np.float32)
    else:
        bits = int(subtype.split("_")[1])
        scale = 1 << (bits - 1)
        quantized = np.rint(values * scale)
        require(np.all((quantized >= -scale) & (quantized < scale)),
                "salida fuera del rango PCM; no se limita")
        encoded = (quantized.astype(np.int64) * (1 << (32 - bits))).astype(np.int32)
    sf.write(path, encoded, info["sample_rate"], format="WAV", subtype=subtype)
    header = sf.info(path)
    require(all(getattr(header, key) == info[expected] for key, expected in (
        ("frames", "frames"), ("channels", "channels"), ("samplerate", "sample_rate"),
        ("subtype", "subtype"), ("format", "format"))), "cabecera de salida inesperada")
    return digest(path.read_bytes()), (encoded.astype(np.float64) if subtype == "FLOAT"
                                      else quantized / scale)


def paired_jobs(entries):
    # Artifact hashes are verified per entry; responses can be specific to a stem.
    return {item["provenance"]["model"]["model_id"]: (
        item["provenance"]["job_id"], item["provenance"]["model"],
        config_identity(item["provenance"]["mvsep_config"]),
    ) for item in entries}


def diagnostics(mix, outputs):
    if set(outputs) != set(ROLES):
        return None
    residual = mix - (outputs["sdv"] + outputs["sdi"])
    return {name: {"rms": float(np.sqrt(np.mean(residual[:, i] ** 2))),
                   "peak": float(np.max(np.abs(residual[:, i])))}
            for i, name in enumerate(("L", "R"))}


def correlate(values):
    left, right = values.T
    a, b = left - left.mean(), right - right.mean()
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    return float(np.dot(a, b) / denom) if denom else None


def check_unified_selection(config, report, legacy_flag):
    """Preflight the shared method without validating local branch parameters."""
    variant = config["variant"]
    valid = variant in ("avg_wave", "projected_real")
    report.update(selection_mode="unified", requested_variant=variant if valid else None)
    require(valid, "variant debe ser avg_wave o projected_real")
    require(not legacy_flag, "variant y --core4-avg-wave son mutuamente excluyentes")
    require(config.get("profile") == "core4", "selección unificada exige perfil core4")
    for branch in ROLES:
        spec = config.get("branch_" + branch)
        settings = spec.get("config") if isinstance(spec, dict) else None
        if not isinstance(settings, dict):
            continue  # The existing branch validation reports malformed specs.
        domain = settings.get("fusion_domain")
        if domain == "waveform":
            declared = "avg_wave"
        elif domain == "mask_stft" and settings.get("mask_extraction_mode") == "projected_real":
            declared = "projected_real"
        else:
            continue  # No supported method to dispatch; render_branch will block.
        require(declared == variant,
                f"{branch}: variante declarada {declared} incompatible con variant {variant}")


def render(config_path, output_dir, *, trusted_review_path=None, core4_avg_wave=False):
    """Render to a new directory; no network calls or in-place writes."""
    target = Path(output_dir)
    report = {"profile": None, "configuration_sha256": None, "mix_original": None,
              "branches": {branch: {"status": "NOT_EXECUTED"} for branch in ROLES},
              "validation": {"synthetic_tests": "NOT_EXECUTED", "real_audio": "NOT_EXECUTED",
                             "C7": "NOT_EXECUTED"},
              "alignment_limit": "Acreditación operativa de la línea temporal; no garantiza alineación acústica perfecta."}
    loaded, manifests, branch_configs = {}, {}, {}
    profile, mix, info = None, None, None
    try:
        source = Path(config_path).resolve(strict=True)
        root = source.parent
        config_bytes = source.read_bytes()
        report["configuration_sha256"] = digest(config_bytes)
        config = parse(config_bytes, "configuración")
        require(set(config) <= {"profile", "mix_original", "branch_sdv", "branch_sdi", "variant"},
                "claves de configuración inesperadas")
        if "variant" in config:
            check_unified_selection(config, report, core4_avg_wave)
        profile = field(config, "profile")
        require(profile in ("core4", "custom"), "profile debe ser core4 o custom")
        if core4_avg_wave:
            require(profile == "core4", "avg_wave de integración exige perfil core4")
        report["profile"] = profile
        mix_descriptor = mapping(config.get("mix_original"), "Mix")
        _, mix, info = audio(root, mix_descriptor)
        report["mix_original"] = {**info, "file_path": field(mix_descriptor, "file_path")}
        report["validation"]["mix_integrity"] = "PASS"
    except (Blocked, OSError, sf.LibsndfileError) as exc:
        for state in report["branches"].values():
            state.update(status="BLOCKED", reason=str(exc))
    else:
        for branch, state in report["branches"].items():
            try:
                spec = mapping(config.get("branch_" + branch), branch)
                require(set(spec) == {"manifest", "config"}, "rama requiere manifest y config")
                branch_configs[branch] = mapping(spec.get("config"), "config")
                _, raw = local_bytes(root, mapping(spec.get("manifest"), "manifest"))
                manifest = parse(raw, "manifest")
                rows = manifest.get("estimates")
                require(set(manifest) == {"estimates"} and isinstance(rows, list),
                        "manifiesto requiere lista estimates")
                manifests[branch] = rows
                state["manifest_sha256"] = digest(raw)
                state["configuration"] = branch_configs[branch]
            except (Blocked, OSError) as exc:
                state.update(status="BLOCKED", reason=str(exc))
    @cache
    def reviews():
        return read_reviews(trusted_review_path, root)

    repeated = duplicates(manifests)
    for branch, rows in manifests.items():
        state = report["branches"][branch]
        try:
            require(branch not in repeated, "ID o SHA-256 repetido dentro o entre manifiestos")
            entries, guides = load_branch(root, rows, branch, profile, info, reviews)
            state["inputs"] = entries
            if branch_configs[branch].get("weighting_scheme") == "arithmetic":
                state["weights_shared_lr"] = [1 / len(entries)] * len(entries)
            state["validations"] = {
                "cardinality_and_duplicates": "PASS",
                "wav_geometry_finiteness_and_hashes": "PASS",
                "provenance_and_temporal_review": "PASS_LIMITED",
            }
            loaded[branch] = (entries, guides)
        except (Blocked, OSError, sf.LibsndfileError) as exc:
            state.update(status="BLOCKED", reason=str(exc))
    if profile == "core4" and set(loaded) == set(ROLES):
        if paired_jobs(loaded["sdv"][0]) != paired_jobs(loaded["sdi"][0]):
            for branch in loaded:
                report["branches"][branch].update(
                    status="BLOCKED", reason="Core-4: las ramas no acreditan los mismos cuatro trabajos"
                )
            loaded.clear()
    target.mkdir(exist_ok=False)
    try:
        outputs = {}
        for branch, (_, guides) in loaded.items():
            state = report["branches"][branch]
            path = target / f"{branch.upper()}.wav"
            try:
                if core4_avg_wave:
                    require(branch_configs[branch].get("fusion_domain") == "waveform",
                            "avg_wave de integración exige dominio waveform")
                settings = branch_configs[branch]
                if report.get("selection_mode") == "unified":
                    require(settings.get("fusion_domain") != "complex_stft",
                            "complex_stft requiere configuración por rama sin variant global")
                    if settings.get("fusion_domain") == "mask_stft":
                        require(settings.get("mask_extraction_mode") != "magnitude_ratio",
                                "magnitude_ratio requiere configuración por rama sin variant global")
                values = render_branch(settings, mix, guides, state)
                state["output_sha256"], exported = encode(path, values, info)
                state["output"] = path.name
                if report.get("selection_mode") == "unified":
                    state["exported_variant"] = state["variant"]
                outputs[branch] = exported
                state.update(status="PASS_LIMITED", correlation_lr=correlate(exported))
            except Blocked as exc:
                path.unlink(missing_ok=True)
                state.update(status="BLOCKED", reason=str(exc))
        report["diagnostic_residual"] = diagnostics(mix, outputs)
        report["mix_correlation_lr"] = correlate(mix) if mix is not None else None
        report["status"] = ("PASS_LIMITED" if set(outputs) == set(ROLES) else "BLOCKED")
        (target / "report.json").write_text(
            json.dumps(report, allow_nan=False, indent=2) + "\n",
            encoding="utf-8",
        )
    except BaseException:
        shutil.rmtree(target)
        raise
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description="Consenso C1 de dos ramas a partir de archivos locales")
    parser.add_argument("config", help="JSON del caso; variant selecciona el modo unificado Core-4")
    parser.add_argument("output_dir", help="directorio de salida nuevo")
    parser.add_argument("--trusted-review-path", help="registro independiente externo al caso")
    parser.add_argument("--core4-avg-wave", action="store_true",
                        help="selector legado Core-4 avg_wave, incompatible con variant")
    args = parser.parse_args(argv)
    report = render(args.config, args.output_dir, trusted_review_path=args.trusted_review_path,
                    core4_avg_wave=args.core4_avg_wave)
    return 0 if report["status"] == "PASS_LIMITED" else 2


if __name__ == "__main__":
    raise SystemExit(main())
