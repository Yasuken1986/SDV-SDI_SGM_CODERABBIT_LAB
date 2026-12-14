"""C1: two arithmetic references on locally supplied stereo WAV files."""

import hashlib
import io
import json
import math
import re
import shutil
from pathlib import Path

import numpy as np
import soundfile as sf


CORE4 = {
    "M01_BS124": "BS Roformer 124 bands",
    "M02_MEL": "MelBand Roformer",
    "M03_POLAR124": "BS PolarFormer 124 bands",
    "M04_SUB": "Sub Roformer",
}
SUBTYPES = {"PCM_16", "PCM_24", "FLOAT"}
ROLES = {"sdv": "instrumental", "sdi": "vocal"}
TEMPORAL = {"cuts", "shifts", "silence_removal", "other_temporal_changes"}
# Only independently authenticated provider artifacts reviewed out of band belong
# here. A case manifest cannot add trust. No MVSEP evidence has been verified.
APPROVED_MVSEP_ORIGINS = {}
APPROVED_TEMPORAL_SOURCES = {}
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


def origin_evidence(request_sha, response_sha):
    """Require an out-of-band origin review pinned to both artifact hashes."""
    approval = APPROVED_MVSEP_ORIGINS.get((request_sha, response_sha))
    require(approval is not None,
            "solicitud y respuesta sin origen MVSEP acreditado independientemente")
    approval = mapping(approval, "aprobación independiente de origen")
    return {key: field(approval, key) for key in (
        "request_origin_reference", "response_origin_reference", "approval_reference"
    )}


def temporal_evidence(root, record, binding, info, packet_hashes, artifact_locators):
    descriptor = mapping(record.get("temporal_source"), "fuente temporal del proveedor")
    _, raw = local_bytes(root, descriptor)
    sha = digest(raw)
    approval = APPROVED_TEMPORAL_SOURCES.get(
        (packet_hashes["request"], packet_hashes["response"], sha)
    )
    require(approval is not None, "sin evidencia temporal del proveedor acreditada independientemente")
    approval = mapping(approval, "aprobación temporal")
    approved_artifact_locators = mapping(approval.get("artifact_locators"),
                                         "localizadores de procedencia revisados")
    require(config_identity(artifact_locators) == config_identity(approved_artifact_locators),
            "los localizadores de procedencia no coinciden con los revisados")
    document = parse(raw, "original temporal del proveedor")
    geometry = {key: info[key] for key in ("sample_rate", "frames", "duration_seconds")}
    fields = {**binding, **geometry, **dict.fromkeys(TEMPORAL, False)}
    locators = mapping(approval.get("locators"), "localizadores temporales revisados")
    observed = select_fields(document, locators, fields, "fuente temporal")
    for key in ("mix_sha256", "download_sha256"):
        observed[key] = field(observed, key).lower()
    observed["duration_seconds"] = number(observed["duration_seconds"], "duration_seconds")
    require(config_identity(observed) == config_identity(fields),
            "la fuente del proveedor no acredita identidad, geometría y ausencia de alteraciones")
    return {"file_path": field(descriptor, "file_path"), "sha256": sha,
            "approval_reference": field(approval, "approval_reference"),
            "locators": locators,
            "observed": {key: observed[key] for key in sorted(TEMPORAL)}}


def evidence(root, row, info, mix, role):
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
    origin = origin_evidence(request_sha, response_sha)
    packet_hashes = {"request": request_sha, "response": response_sha}
    binding = {"mix_sha256": mix["sha256"], "job_id": job, "source_output_name": name,
               "download_sha256": info["sha256"], "role": role}
    locators = {"request": request_locators, "response": response_locators,
                "response_output": output_locators}
    support = temporal_evidence(root, record, binding, info, packet_hashes, locators)
    return {"record_sha256": digest(raw), "artifacts_sha256": packet_hashes,
            "artifact_locators": locators, "origin_support": origin,
            "mix_sha256": mix["sha256"], "role": role, "temporal_support": support,
            "temporal": support["observed"], "model": model, "mvsep_config": request["mvsep_config"],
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


def load_branch(root, rows, branch, profile, mix):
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
        _, data, info = audio(root, row)
        require(info["sha256"] != mix["sha256"], f"{name}: coincide con el Mix Original")
        require(all(info[key] == mix[key] for key in ("sample_rate", "frames", "duration_seconds")),
                f"{name}: frecuencia, frames o duración distintos del Mix")
        link = evidence(root, row, info, mix, ROLES[branch])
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

    def projected(self, mix, guides, epsilon):
        output = np.empty_like(mix)
        for col in range(2):
            x = self.pad_signal(mix[:, col])
            stems = [self.pad_signal(g[:, col]) for g in guides]
            result = np.zeros(self.length)
            for start in self.offsets:
                spectrum = self.analyze(x, start)
                den = np.abs(spectrum) ** 2 + epsilon
                mask = np.zeros_like(den)
                for stem in stems:
                    estimate = self.analyze(stem, start)
                    mask += np.clip((estimate * spectrum.conj()).real / den, 0, 1)
                self.accumulate(result, start, (1 - mask / len(stems)) * spectrum)
            output[:, col] = self.crop(result)
        return output


def waveform(mix, guides):
    removal = np.zeros_like(mix)
    for guide in guides:
        removal += guide
    return mix - removal / len(guides)


def render_branch(config, mix, guides, report):
    config = mapping(config, "configuración de rama")
    domain = config.get("fusion_domain")
    require(config.get("weighting_scheme") == "arithmetic", "solo se admite media aritmética")
    common = {"fusion_domain", "weighting_scheme"}
    if domain == "waveform":
        require(set(config) == common, "configuración incompatible con avg_wave")
        report["variant"] = "avg_wave"
        return waveform(mix, guides)
    require(domain == "mask_stft" and config.get("mask_extraction_mode") == "projected_real",
            "se requiere waveform o mask_stft/projected_real")
    require(set(config) == common | {"mask_extraction_mode", "stft_params", "epsilon"},
            "configuración incompatible con projected_real")
    params = mapping(config["stft_params"], "stft_params")
    require(set(params) == {"n_fft", "hop_length", "analysis_window", "synthesis_window",
                           "center_padding"}, "stft_params incompletos o desconocidos")
    epsilon = number(config["epsilon"], "epsilon")
    require(epsilon > 0, "epsilon de potencia debe ser positivo")
    report["variant"] = "projected_real"
    transform = Transform(params, len(mix))
    report["stft_geometry"] = {"padding_each_edge": transform.pad,
                              "crop_frames": transform.frames, "cola": True, "nola": True}
    report["roundtrip"] = {}
    transform.roundtrip(mix, report["roundtrip"])
    return transform.projected(mix, guides, epsilon)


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


def render(config_path, output_dir):
    """Render to a new directory; no network calls or in-place writes."""
    target = Path(output_dir)
    report = {"profile": None, "configuration_sha256": None, "mix_original": None,
              "branches": {branch: {"status": "NOT_EXECUTED"} for branch in ROLES},
              "validation": {"synthetic_tests": "NOT_EXECUTED", "real_audio": "NOT_EXECUTED",
                             "C7": "NOT_EXECUTED"},
              "alignment_limit": "Acreditación documental, no medición acústica independiente."}
    loaded, manifests, branch_configs = {}, {}, {}
    profile, mix, info = None, None, None
    try:
        source = Path(config_path).resolve(strict=True)
        root = source.parent
        config_bytes = source.read_bytes()
        report["configuration_sha256"] = digest(config_bytes)
        config = parse(config_bytes, "configuración")
        require(set(config) <= {"profile", "mix_original", "branch_sdv", "branch_sdi"},
                "claves de configuración inesperadas")
        profile = field(config, "profile")
        require(profile in ("core4", "custom"), "profile debe ser core4 o custom")
        report["profile"] = profile
        mix_descriptor = mapping(config.get("mix_original"), "Mix")
        _, mix, info = audio(root, mix_descriptor)
        report["mix_original"] = {**info, "file_path": field(mix_descriptor, "file_path")}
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
    repeated = duplicates(manifests)
    for branch, rows in manifests.items():
        state = report["branches"][branch]
        try:
            require(branch not in repeated, "ID o SHA-256 repetido dentro o entre manifiestos")
            entries, guides = load_branch(root, rows, branch, profile, info)
            state["inputs"] = entries
            state["weights_shared_lr"] = [1 / len(entries)] * len(entries)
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
                values = render_branch(branch_configs[branch], mix, guides, state)
                state["output_sha256"], exported = encode(path, values, info)
                state["output"] = path.name
                outputs[branch] = exported
                state.update(status="PASS_LIMITED", correlation_lr=correlate(exported))
            except Blocked as exc:
                path.unlink(missing_ok=True)
                state.update(status="BLOCKED", reason=str(exc))
        report["diagnostic_residual"] = diagnostics(mix, outputs)
        report["mix_correlation_lr"] = correlate(mix) if mix is not None else None
        (target / "report.json").write_text(
            json.dumps(report, allow_nan=False, indent=2) + "\n",
            encoding="utf-8",
        )
    except BaseException:
        shutil.rmtree(target)
        raise
    return report
