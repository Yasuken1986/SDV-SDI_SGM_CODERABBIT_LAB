"""Ejecutar únicamente los casos nuevos; emitir evidencia independiente en JSON."""
import json
import platform
import shutil
import sys
import tempfile
import traceback
import warnings
from pathlib import Path
from unittest.mock import patch

import numpy as np
import soundfile as sf

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO), str(REPO / "experimentos/v2_evaluaciones/elis/motor")]
import consenso_inv3 as inv
from escenarios import corpus, digest, identity, left_only, load, offset, pair, read, samples_hash, write_json

BASE = "d765452978bd56c08667f7c1bda1b5e7d25b6cd6"
CASES = []


def case(id_, req, scenario, synthetic_input, expected):
    def register(fn):
        CASES.append((id_, req, scenario, synthetic_input, expected, fn))
        return fn
    return register


def eq(actual, expected):
    if actual != expected:
        raise AssertionError(f"observado={actual!r}; esperado={expected!r}")


def render(root, manifest, out):
    path = root / "manifest.json"
    write_json(path, manifest)
    return inv.render_consensus(path, out)


for k in (0, 1):
    @case(f"AD-A{k}", ["I3-03", "I3-06", "I3-12"], f"Suspensión K={k}",
          f"3 candidatos SDV; offset inválido en {3-k}; SDI válida",
          "SUSPENDED + motivo de cardinalidad, solo report.json; "
          "rechazos alineados con vista y posición; sin advertencias numéricas")
    def suspend(root, observed, k=k):
        m = corpus(root)
        for row in m["inst_estimates"][k:]:
            offset(root, row)
        out = root / "out"
        with warnings.catch_warnings(), np.errstate(divide="raise", invalid="raise", over="raise"):
            warnings.simplefilter("error", RuntimeWarning)
            report = render(root, m, out)
        # El JSON estricto excluye NaN e infinitos, incluso si el decodificador los aceptara.
        json.dumps(report, allow_nan=False)
        branch = report["branches"]["sdv"]
        files = sorted(p.name for p in out.iterdir())
        observed.update(files=files, status=report["status"], C7=report["C7"],
                        processing_status=report["processing_status"], outputs=report["outputs"],
                        reason=branch.get("consensus_suspended_reason"), admitted=[r["id"] for r in branch["admitted"]],
                        rejected=branch["rejected"], view=branch["rejected_unaligned_inputs"])
        eq(load(out/"report.json"), report)
        eq(files, ["report.json"])
        eq((report["status"], report["processing_status"], report["C7"]),
           ("SUSPENDED", "NOT_EXECUTED", "NOT_EXECUTED"))
        eq(report["outputs"], {})
        eq(observed["reason"], "Menos de dos estimaciones acreditadas.")
        eq(observed["admitted"], [f"sdv{i}" for i in range(k)])
        eq([(r["id"],r["branch"],r["position"],r["stage"],r["code"]) for r in observed["rejected"]],
           [(f"sdv{i}","sdv",i,"alignment","temporal_metadata_conflict") for i in range(k,3)])
        eq(observed["view"], observed["rejected"])
        eq(len(report["branches"]["sdi"]["admitted"]), 2)
        eq("diagnostics" in branch, False)
        eq("prior_by_model_band" in branch, False)


for i, key in enumerate(("id", "estimate_sha256", "mix_sha256"), 1):
    @case(f"AD-B{i}", ["I3-07"], f"Colisión aislada: {key}",
          "SDI posición 0 reutiliza exclusivamente la clave indicada; SDV se admite primero",
          "Rechazo en uniqueness con lista exacta de colisiones; ganador SDV salvo hash reservado del Mix")
    def collision(root, observed, key=key):
        m = corpus(root)
        winner = m["inst_estimates"][0]
        candidate = m["voc_estimates"][0]
        if key == "id":
            identity(root, candidate, id_=winner["id"])
            value = winner["id"]
        else:
            source = winner if key == "estimate_sha256" else m["mix_original"]
            identity(root, candidate, source=source)
            value = source["sha256"]
        _, _, summaries = inv._prepare(m, root, {})
        sdv, sdi = summaries["sdv"], summaries["sdi"]
        observed.update(admitted_sdv=[r["id"] for r in sdv["admitted"]],
                        admitted_sdi=[r["id"] for r in sdi["admitted"]],
                        rejected=sdi["rejected"], view=sdi["rejected_unaligned_inputs"])
        eq(observed["admitted_sdv"], ["sdv0", "sdv1", "sdv2"])
        eq(observed["admitted_sdi"], ["sdi1"])
        record, = observed["rejected"]
        expected={"type":key,"value":value}
        code="mix_hash_reserved" if key=="mix_sha256" else "admitted_identity_collision"
        if key != "mix_sha256":
            expected["admitted"]={"id":"sdv0","branch":"sdv","position":0}
        eq((record["id"],record["branch"],record["position"],record["stage"],record["code"]),
           (candidate["id"],"sdi",0,"uniqueness",code))
        eq(record["conflicts"], [expected])
        eq(observed["view"], [])


@case("AD-B4", ["I3-07"], "Un rechazo independiente no reserva ninguna de las tres claves",
      "SDV0 rechazado por offset; SDI0 reutiliza su ID, archivo SHA y raíz en expediente válido",
      "SDV0 rechazado solo por alineación y SDI0 admitido con las tres claves")
def no_reservation(root, observed):
    m = corpus(root)
    rejected = m["inst_estimates"][0]
    offset(root, rejected)
    candidate = m["voc_estimates"][0]
    identity(root,candidate,id_=rejected["id"],source=rejected,
             root_id=rejected["lineage"]["source_ids"][0])
    pair(root,"sdv",["sdv1","sdv2"])
    pair(root,"sdi",["sdv0","sdi1"])
    _, branches, s = inv._prepare(m,root,{})
    observed.update(admitted_sdv=[r["id"] for r in s["sdv"]["admitted"]],
                    admitted_sdi=[r["id"] for r in s["sdi"]["admitted"]],
                    rejected_sdv=s["sdv"]["rejected"], rejected_sdi=s["sdi"]["rejected"],
                    reused={key:candidate[key] for key in ("id","sha256","lineage")})
    eq(set(branches), {"sdv","sdi"})
    eq(observed["admitted_sdv"], ["sdv1","sdv2"])
    eq(observed["admitted_sdi"], ["sdv0","sdi1"])
    eq(observed["rejected_sdi"], [])
    record, = observed["rejected_sdv"]
    eq((record["id"],record["branch"],record["position"],record["code"]),
       ("sdv0","sdv",0,"temporal_metadata_conflict"))


@case("AD-C1", ["I3-08", "I3-10", "I3-12"], "Independencia L/R de extremo a extremo",
      "Mismo Mix; solo L de la primera estimación SDV se multiplica por -2",
      "R bit a bit igual y su diagnóstico por canal igual en ambas ramas; L de SDV debe cambiar")
def stereo(root, observed):
    m = corpus(root)
    # Activar perfiles y riesgos para ejercer el gating, además de la máscara.
    m["branch_sdv"]["model_profiles"] = {
        "sdv0": [[1,0,0],[0,1,0]], "sdv1": [[0,1,0],[1,0,0]]}
    m["branch_sdv"]["penalty_convex_weights"] = {"e_proj":1}
    ref = root / "reference"
    first = render(root, m, ref)
    original, changed = left_only(root, m)
    perturbed = root / "perturbed"
    second = render(root, m, perturbed)
    observed.update(C7=[first["C7"],second["C7"]], input=compare(read(original),read(changed)),outputs={})
    for name, filename in (("sdv","SDV.wav"),("sdi","SDI.wav")):
        stats = compare(read(ref/filename),read(perturbed/filename))
        diag = [r["branches"][name]["diagnostics"]["weights_and_fallbacks"]["R"]
                for r in (first, second)]
        stats["right_diagnostics_equal"] = diag[0] == diag[1]
        observed["outputs"][name] = stats
    eq([first["status"],second["status"]], ["OUTPUTS_WRITTEN"]*2)
    eq(observed["C7"], ["NOT_EXECUTED"]*2)
    eq(observed["input"]["R"]["changed_samples"], 0)
    eq(len(set(observed["input"]["R"]["sha256_f32le"])), 1)
    assert observed["input"]["L"]["changed_samples"] > 0, "Perturbación vacía"
    assert observed["outputs"]["sdv"]["L"]["changed_samples"] > 0, "Fixture no discrimina"
    for stats in observed["outputs"].values():
        eq(stats["R"]["changed_samples"], 0)
        eq(len(set(stats["R"]["sha256_f32le"])), 1)
        eq(stats["right_diagnostics_equal"], True)


def compare(a, b):
    eq(a.shape, b.shape)
    assert a.ndim == 2 and a.shape[1] == 2 and len(a) > 0
    assert np.isfinite(a).all() and np.isfinite(b).all()
    result = {}
    for i, name in enumerate(("L","R")):
        x, y = [np.asarray(z[:,i],dtype="<f4") for z in (a,b)]
        delta = x.astype("float64") - y
        result[name] = dict(sha256_f32le=[samples_hash(x),samples_hash(y)],
                            changed_samples=int(np.count_nonzero(x.view("<u4")!=y.view("<u4"))),
                            max_abs=float(np.max(np.abs(delta))), rms=float(np.sqrt(np.mean(delta**2))))
    return result


@case("AD-D1", ["I3-09"], "Aborto tras primera copia y escritura parcial de la segunda",
      "Conjunto previo con marcador; nueva publicación SDV/SDI; copiar SDV y 32 bytes de SDI, "
      "luego inyectar EIO; comprobar también intento contra destino ocupado",
      "EIO en publicación con traza; conjunto previo intacto; nuevo destino y staging eliminados")
def partial(root, observed):
    import errno
    previous, target = root/"previous", root/"new"
    previous.mkdir()
    sentinel = previous/"report.json"
    sentinel.write_text('{"marker":"previous fixture"}',encoding="utf-8")
    previous_sha = digest(sentinel)
    m = corpus(root)
    original_copy = shutil.copyfileobj
    writes = []

    def copy(src,dst,*args,**kw):
        path = Path(dst.name)
        if path.parent != target:
            raise AssertionError(f"Escritura fuera del nuevo destino: {path.name}")
        if path.name == "SDV.wav":
            original_copy(src,dst,*args,**kw)
            dst.flush()
            writes.append(dict(file=path.name,bytes=path.stat().st_size,
                               complete=digest(Path(src.name))==digest(path)))
        elif path.name == "SDI.wav":
            dst.write(src.read(32))
            dst.flush()
            writes.append(dict(file=path.name,bytes=path.stat().st_size,complete=False))
            raise OSError(errno.EIO,"fallo de E/S inyectado")
        else:
            raise AssertionError(f"Archivo inesperado: {path.name}")

    manifest = root/"manifest.json"
    write_json(manifest,m)
    try:
        inv.render_consensus(manifest,previous)
    except FileExistsError as exc:
        observed["existing_destination_error"] = str(exc).replace(str(root),"<fixture>")
    else:
        raise AssertionError("El destino previo no se rechazó")
    with patch.object(inv.shutil,"copyfileobj",side_effect=copy):
        try:
            inv.render_consensus(manifest,target)
        except OSError as exc:
            trace = traceback.extract_tb(exc.__traceback__)
            frames = [f for f in trace if Path(f.filename).name=="consenso_inv3.py"]
            observed.update(errno=exc.errno, cause=exc.strerror,
                            pilot_frames=[f"{f.name}:{f.lineno}: {f.line}" for f in frames])
        else:
            raise AssertionError("La publicación devolvió un resultado pese al EIO")
    observed.update(writes=writes, previous_files=sorted(p.name for p in previous.iterdir()),
                    previous_sha256=[previous_sha,digest(sentinel)], new_exists=target.exists(),
                    staging=sorted(p.name for p in root.glob(".consenso_inv3-*")))
    eq(observed["errno"],errno.EIO)
    eq(observed["cause"],"fallo de E/S inyectado")
    assert any("copyfileobj" in f for f in observed["pilot_frames"]), observed
    eq([(w["file"],w["complete"]) for w in writes],[("SDV.wav",True),("SDI.wav",False)])
    assert writes[0]["bytes"] > 32
    eq(writes[1]["bytes"],32)
    eq(observed["previous_files"],["report.json"])
    eq(observed["previous_sha256"],[previous_sha]*2)
    eq(observed["new_exists"],False)
    eq(observed["staging"],[])


def main():
    results = []
    for id_, req, scenario, synthetic_input, expected, fn in CASES:
        row = dict(id=id_,requirements=req,scenario=scenario,input=synthetic_input,
                   expected=expected,observed={})
        with tempfile.TemporaryDirectory(prefix="inv3-adenda-fixture-") as tmp:
            try:
                fn(Path(tmp),row["observed"])
            except Exception:
                row.update(status="FAIL",evidence=traceback.format_exc().replace(tmp,"<fixture>")
                           .replace(str(REPO),"<repo>"))
            else:
                row.update(status="PASS",evidence=f"{fn.__name__}: oráculos ejecutados")
        results.append(row)
    print(json.dumps(dict(base=BASE, C7="NOT_EXECUTED",
                          environment=dict(python=platform.python_version(),machine=platform.machine(),
                                           numpy=np.__version__,soundfile=sf.__version__,
                                           libsndfile=sf.__libsndfile_version__),
                          results=results),ensure_ascii=False,allow_nan=False,indent=2))
    return int(any(row["status"]=="FAIL" for row in results))


if __name__ == "__main__":
    sys.exit(main())
