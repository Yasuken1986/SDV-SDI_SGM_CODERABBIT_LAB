"""Cotejo sintético de declaraciones del Mix Original por rama."""

import re


def _read_branch(expected, result):
    """Describe a slot without reading or rearranging either mask."""
    info = {"declared_branch": None, "status": None, "reason": None,
            "mask_available": False, "mix": {}, "issues": []}
    if result is None:
        info["issues"].append("missing_branch")
        return info
    if not isinstance(result, tuple) or len(result) != 2 or not isinstance(result[1], dict):
        info["issues"].append("invalid_adapter_result")
        return info
    mask, report = result
    status, reason = report.get("status"), report.get("reason")
    info.update(status=status if isinstance(status, str) else None,
                reason=reason if isinstance(reason, str) else None,
                mask_available=mask is not None)
    if info["status"] not in ("PASS_LIMITED", "BLOCKED"):
        info["issues"].append("invalid_adapter_status")
    elif info["mask_available"] != (info["status"] == "PASS_LIMITED"):
        info["issues"].append("mask_status_mismatch")

    ctx = report.get("context")
    if not isinstance(ctx, dict):
        info["issues"].append("invalid_context")
        return info
    branch = ctx.get("branch")
    info["declared_branch"] = branch if isinstance(branch, str) else None
    if info["declared_branch"] != expected:
        info["issues"].append("branch_mismatch")
    digest = ctx.get("mix_sha256")
    if isinstance(digest, str) and re.fullmatch(r"[0-9a-f]{64}", digest):
        info["mix"]["mix_sha256"] = digest
    else:
        info["issues"].append("invalid_mix_sha256")
    channels = ctx.get("channels")
    if (isinstance(channels, list) and all(type(c) is str for c in channels)
            and channels == ["L", "R"]):
        info["mix"]["channels"] = channels.copy()
    else:
        info["issues"].append("invalid_channels")
    for key in ("sample_rate", "sample_count"):
        if key in ctx:
            value = ctx[key]
            if type(value) is int and value > 0:
                info["mix"][key] = value
            else:
                info["issues"].append(f"invalid_{key}")
    return info


def coordinar_mix(resultado_sdv=None, resultado_sdi=None):
    """Return a joint report; original adapter results stay with the caller."""
    branches = {
        "branch_sdv": _read_branch("branch_sdv", resultado_sdv),
        "branch_sdi": _read_branch("branch_sdi", resultado_sdi),
    }
    issues = [{"branch": branch, "reason": issue}
              for branch, info in branches.items() for issue in info["issues"]]
    sdv, sdi = (b["mix"] for b in branches.values())
    compared = []
    if not issues:
        for field in ("mix_sha256", "channels", "sample_rate", "sample_count"):
            if field in sdv and field in sdi:
                compared.append(field)
                if sdv[field] != sdi[field]:
                    issues.append({"field": field, "reason": "mix_identity_mismatch",
                                   "branch_sdv": sdv[field], "branch_sdi": sdi[field]})
    if resultado_sdv is None or resultado_sdi is None:
        identity = "NOT_VALIDATED"
    else:
        identity = "REJECTED" if issues else "VALIDATED"
    return {
        "status": "PASS_LIMITED" if identity == "VALIDATED"
        and all(b["status"] == "PASS_LIMITED" for b in branches.values()) else "BLOCKED",
        "mix_identity": {"status": identity, "compared_fields": compared, "issues": issues,
                         "scope": "synthetic_declared_not_authenticated"},
        "branches": branches,
    }
