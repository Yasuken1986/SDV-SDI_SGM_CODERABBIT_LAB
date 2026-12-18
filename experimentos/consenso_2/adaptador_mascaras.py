"""Adaptador exclusivamente sintético; los metadatos son declaraciones de fixture."""

from collections import Counter
from copy import deepcopy
from hashlib import sha256
import re

import numpy as np

if __package__:
    from .mediana_mascaras import mediana_mascaras
else:
    from mediana_mascaras import mediana_mascaras


SCOPES = {"branch_sdv": "instrumental_full", "branch_sdi": "full_vocal_with_reverb"}
MODES = {"projected_real", "magnitude_ratio"}
CONTEXT_KEYS = {"branch", "target_scope", "mask_extraction_mode", "mix_sha256",
                "grid_id", "frames", "bins", "channels", "branch_config_sha256", "dtype"}
GUIDE_KEYS = CONTEXT_KEYS | {"guide_id", "model_id", "model_config_sha256",
                             "source_sha256", "mask_sha256", "mask"}


def _text(value):
    return isinstance(value, str) and bool(value) and value == value.strip()


def _sha(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def mask_sha256(mask):
    """Digest of C-order bytes. dtype and dimensions are bound by separate fields."""
    if not isinstance(mask, np.ndarray) or np.ma.isMaskedArray(mask):
        raise TypeError("La máscara debe ser un ndarray sin máscara de datos")
    if mask.dtype.kind not in "iuf":
        raise TypeError("La máscara debe ser numérica y real")
    return sha256(mask.tobytes(order="C")).hexdigest()


def _validate_context(context):
    if not isinstance(context, dict) or set(context) != CONTEXT_KEYS:
        raise ValueError("context_fields")
    branch = context["branch"]
    if not isinstance(branch, str) or branch not in SCOPES:
        raise ValueError("branch")
    if not isinstance(context["target_scope"], str) or context["target_scope"] != SCOPES[branch]:
        raise ValueError("target_scope")
    if not isinstance(context["mask_extraction_mode"], str) or context["mask_extraction_mode"] not in MODES:
        raise ValueError("mask_extraction_mode")
    if not _sha(context["mix_sha256"]) or not _sha(context["branch_config_sha256"]):
        raise ValueError("context_sha256")
    if not _text(context["grid_id"]):
        raise ValueError("grid_id")
    if any(type(context[k]) is not int or context[k] < 1 for k in ("frames", "bins")):
        raise ValueError("grid_dimensions")
    if (type(context["channels"]) is not list
            or not all(type(x) is str for x in context["channels"])
            or context["channels"] != ["L", "R"]):
        raise ValueError("channels")
    if not isinstance(context["dtype"], str):
        raise ValueError("dtype")
    try:
        dtype = np.dtype(context["dtype"])
    except (TypeError, ValueError) as exc:
        raise ValueError("dtype") from exc
    if dtype.kind not in "iuf" or dtype.str != context["dtype"]:
        raise ValueError("dtype")
    return dtype


def admitir_mascaras(contexto, guias):
    """Return (stack, report). Strict-lot admission is solely a synthetic pilot policy."""
    dtype = _validate_context(contexto)
    if not isinstance(guias, (list, tuple)):
        raise ValueError("guides_must_be_sequence")
    counts = Counter(g.get("guide_id") for g in guias if isinstance(g, dict)
                     and _text(g.get("guide_id")))
    decisions = []
    accepted = []
    for index, guide in enumerate(guias):
        reasons = []
        if not isinstance(guide, dict) or set(guide) != GUIDE_KEYS:
            decisions.append({"index": index, "guide_id": None, "status": "REJECTED",
                              "reasons": ["guide_fields"]})
            continue
        gid = guide["guide_id"]
        if not _text(gid):
            reasons.append("guide_id")
        elif counts[gid] > 1:
            reasons.append("duplicate_guide_id")
        if not _text(guide["model_id"]):
            reasons.append("model_id")
        for key in ("model_config_sha256", "source_sha256", "mask_sha256"):
            if not _sha(guide[key]):
                reasons.append(key)
        for key in CONTEXT_KEYS:
            if key == "channels" and (type(guide[key]) is not list
                                      or not all(type(x) is str for x in guide[key])):
                reasons.append(key)
            elif key in ("frames", "bins") and type(guide[key]) is not int:
                reasons.append(key)
            elif key in ("mix_sha256", "branch_config_sha256") and not _sha(guide[key]):
                reasons.append(key)
            elif type(guide[key]) is not type(contexto[key]) or guide[key] != contexto[key]:
                reasons.append(key)
        mask = guide["mask"]
        if not isinstance(mask, np.ndarray) or np.ma.isMaskedArray(mask):
            reasons.append("mask_type")
        elif mask.dtype.kind not in "iuf" or mask.dtype != dtype:
            reasons.append("mask_dtype")
        elif mask.shape != (2, contexto["frames"], contexto["bins"]):
            reasons.append("mask_shape")
        elif not np.isfinite(mask).all():
            reasons.append("mask_nonfinite")
        elif np.any(mask < 0) or np.any(mask > 1):
            reasons.append("mask_range")
        elif mask_sha256(mask) != guide["mask_sha256"]:
            reasons.append("mask_sha256_mismatch")
        item = {"index": index, "guide_id": gid if _text(gid) else None,
                "status": "REJECTED" if reasons else "VALIDATED", "reasons": reasons}
        decisions.append(item)
        if not reasons:
            accepted.append(guide)

    rejected = sum(item["status"] == "REJECTED" for item in decisions)
    valid = len(accepted)
    report = {
        "policy": "synthetic_strict_batch",
        "context": deepcopy(contexto),
        "k_received": len(guias),
        "k_validated": valid,
        "k_rejected": rejected,
        "k_admitted": 0,
        "k_withheld": 0,
        "decisions": decisions,
        "status": "BLOCKED",
        "reason": None,
        "accepted_guide_ids": [],
        "provenance_scope": "synthetic_declared_not_authenticated",
    }
    if rejected or valid < 3:
        report["reason"] = "invalid_guide_in_batch" if rejected else "insufficient_k"
        for item in decisions:
            if item["status"] == "VALIDATED":
                item["status"] = "WITHHELD"
        report["k_withheld"] = valid
        return None, report

    stack = np.stack([g["mask"] for g in accepted], axis=0)
    for item in decisions:
        item["status"] = "ADMITTED"
    report.update(status="PASS_LIMITED", k_admitted=valid,
                  accepted_guide_ids=[g["guide_id"] for g in accepted],
                  admitted_metadata=[{k: deepcopy(g[k]) for k in sorted(GUIDE_KEYS - {"mask"})}
                                     for g in accepted])
    return stack, report


def adaptar_mascaras(contexto, guias):
    """Preserve the original median adapter interface."""
    stack, report = admitir_mascaras(contexto, guias)
    return (None if stack is None else mediana_mascaras(stack)), report
