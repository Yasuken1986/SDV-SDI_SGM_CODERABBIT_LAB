"""CodeRabbit: runner exclusivo de fixtures sintéticos de Inv. 3."""
import hashlib
import json
import math
import platform
import sys
import tempfile
import time
import traceback
from pathlib import Path
from unittest.mock import patch

import numpy as np
import soundfile as sf

from fixtures import N, RATE, config, corpus, digest, pair, write_json

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO/"experimentos/v2_evaluaciones/elis/motor"))
import consenso_inv3 as inv

CASES = []
BASE = "5daa53eb91c7ee3cc91534d7fc48a3336ffa03d9"
CODES = {"provenance_missing", "provenance_conflict", "length_mismatch",
         "temporal_metadata_missing", "temporal_metadata_conflict"}


def case(id_, req, scenario, inputs, expected):
    def register(fn):
        CASES.append((id_, req.split(), scenario, inputs, expected, fn))
        return fn
    return register


def eq(observed, expected):
    if observed != expected:
        raise AssertionError(f"observado={observed!r}; esperado={expected!r}")


def raises(fn, error):
    try:
        result = fn()
    except error as exc:
        return exc
    raise AssertionError(f"Se esperaba {error.__name__}; devolvió {result!r}")


def render(root, manifest, name="result", reverse=False):
    path = root/(name+".json")
    if reverse:
        def rev(value):
            if isinstance(value, dict):
                return {k: rev(v) for k, v in reversed(list(value.items()))}
            return [rev(v) for v in value] if isinstance(value, list) else value
        manifest = rev(manifest)
    write_json(path, manifest)
    return inv.render_consensus(path, root/name)


for i, (field, value) in enumerate([
    ("model_profiles", None), ("model_profiles", {"a": None}),
    ("unknown", True), ("projected_epsilon_power", 10**400),
    ("projected_epsilon_power", float("nan")), ("projected_epsilon_power", True),
    ("prior_weights", None), ("prior_weights", []),
    ("prior_weights", {"a": [1, 1]}),
    ("prior_weights", {"a": [1, 0], "b": [0, 1]}),
    ("prior_weights", {"a": [.5, .5], "b": [.5, float("inf")]}),
    ("prior_weights", {"a": [.5, .5], "b": [.5000000001, .5]}),
    ("model_profiles", {"a": [[.5, .5, 5e-11], [1, 0, 0]]}),
    ("penalty_convex_weights", {"e_proj": .5, "e_quad": .50000000005}),
]):
    @case(f"A{i+1:02}", ("I3-01" if i < 3 else "I3-02" if i < 6 else
          "I3-03" if i < 11 else "I3-03 I3-04" if i == 11 else "I3-04"),
          "Rechazo antes de abrir Mix", f"{field}={value!r}; IDs a,b; sum_tol=1e-8",
          "ValueError con diagnóstico y cero aperturas del Mix")
    def invalid(root, field=field, value=value):
        m = dict(mix_original={}, inst_estimates=[], voc_estimates=[{"id":"a"}, {"id":"b"}],
                 branch_sdv=config("instrumental"), branch_sdi=config())
        m["branch_sdi"][field] = value
        with patch.object(inv, "_input", side_effect=AssertionError("Se intentó abrir Mix")) as read:
            err = raises(lambda: inv._prepare(m, root, {}), ValueError)
            return {"exception": str(err), "mix_calls": read.call_count}


@case("A15", "I3-03", "Prior por omisión y explícito", "Bandas A=(.2,.5), B=(.3,.3), C=(.5,.2); admitidos C,A",
      "Uniforme .5; subconjunto explícito C=(5/7,2/7), A=(2/7,5/7)")
def priors(root):
    ids = ["C", "A"]
    cfg = config()
    uniform, _ = inv._weights_config(cfg, ids, set("ABC"), 2)
    cfg["prior_weights"] = {"A":[.2,.5], "B":[.3,.3], "C":[.5,.2]}
    explicit, _ = inv._weights_config(cfg, ids, set("ABC"), 2)
    np.testing.assert_array_equal(uniform, [[.5,.5],[.5,.5]])
    np.testing.assert_allclose(explicit, [[5/7,2/7],[2/7,5/7]], atol=1e-15, rtol=0)
    return {"uniform":uniform.tolist(), "explicit":explicit.tolist()}


@case("A16", "I3-04", "Borde de tolerancia declarada y simplex operativo",
      "nextafter(1+1e-12,1) frente a su sucesor; masa operativa 1+5e-9",
      "Primera masa aceptada, sucesora rechazada; masa operativa aceptada con sum_tol=1e-8")
def tolerance(root):
    edge = float(np.nextafter(1+1e-12, 1.))
    upper = float(np.nextafter(edge, 2.))
    eq(inv._config_mass([edge], "fixture"), edge)
    raises(lambda: inv._config_mass([upper], "fixture"), ValueError)
    norm = inv._normalize(np.array([.5,.500000005]), 1e-12, 1e-8, check_total=True)
    np.testing.assert_allclose(norm, [.5/(1+5e-9),.500000005/(1+5e-9)], atol=1e-15, rtol=0)
    return {"edge":edge.hex(), "upper":upper.hex(), "weights":norm.tolist()}


BAD = [
    ("leaf_role", "record_format_error", "origin"),
    ("leaf_scope", "record_format_error", "origin"),
    ("leaf_transforms", "record_format_error", "origin"),
    ("leaf_lineage", "record_format_error", "origin"),
    ("leaf_conflict", "provenance_conflict", "origin"),
    ("parent_missing_role", "record_format_error", "lineage"),
    ("parent_bad_role", "record_format_error", "lineage"),
    ("parent_wrong_role", "lineage_incompatible", "lineage"),
    ("hash_bad", "record_format_error", "descriptor"),
    ("hash_wrong", "provenance_conflict", "descriptor"),
    ("session_conflict", "provenance_conflict", "descriptor"),
    ("no_link", "provenance_missing", "descriptor"),
    ("offset", "temporal_metadata_conflict", "alignment"),
    ("no_alignment", "temporal_metadata_missing", "alignment"),
    ("n", "length_mismatch", "guide"),
    ("missing_record", "record_read_error", "alignment"),
    ("bad_record", "record_format_error", "alignment"),
    ("nested_duplicate", "record_format_error", "origin"),
    ("invalid_ref", "record_reference_invalid", "alignment"),
]


def change(root, m, mode):
    row = m["inst_estimates"][0]
    rec_path = root/row["origin"]["source_ref"]
    rec = json.loads(rec_path.read_bytes())
    leaf = rec["estimates"][0]
    evidence_path = root/row["alignment"]["evidence_ref"]
    evidence = json.loads(evidence_path.read_bytes())
    if mode == "leaf_role":
        leaf["role"] = 1
        leaf["sha256"] = "f"*64  # El formato prevalece dentro de la hoja.
    elif mode == "leaf_scope":
        del leaf["target_scope"]
    elif mode == "leaf_transforms":
        leaf["transformations"] = [{}]
    elif mode == "leaf_lineage":
        leaf["lineage"]["source_ids"] = None
    elif mode == "leaf_conflict":
        leaf["model_name"] = "otro"
        del row["alignment"]  # Debe prevalecer origen.
    elif mode.startswith("parent_"):
        lineage = dict(kind="representation", parent_ids=["parent"],
                       source_ids=[row["id"]], operation=sorted(inv.io.REPRESENTATION_OPERATIONS)[0])
        leaf["lineage"] = row["lineage"] = lineage
        parent = dict(id="parent", sha256=row["sha256"], lineage=dict(
                      kind="direct", parent_ids=[], source_ids=[row["id"]]))
        if mode != "parent_missing_role":
            parent["role"] = [] if mode == "parent_bad_role" else "vocal"
        rec["estimates"].append(parent)
    elif mode == "hash_bad":
        row["source_mix_sha256"] = "!"
    elif mode == "hash_wrong":
        row["source_mix_sha256"] = "f"*64
    elif mode == "session_conflict":
        row["session_id"] = "other"
    elif mode in ("no_link", "session_only"):
        for obj in (row, rec, evidence):
            del obj["source_mix_sha256"]
            if mode == "no_link":
                del obj["session_id"]
        write_json(evidence_path, evidence)
    elif mode == "offset":
        evidence["declared_offset_samples"] = 1
        write_json(evidence_path, evidence)
    elif mode == "no_alignment":
        del row["alignment"]
    elif mode == "missing_record":
        evidence_path.unlink()
    elif mode == "bad_record":
        evidence_path.write_text("{")
    elif mode == "nested_duplicate":
        rec["estimates"].append(leaf)
    elif mode == "invalid_ref":
        row["alignment"]["evidence_ref"] = "../fixture.json"
    write_json(rec_path, rec)


for i, (mode, code, stage) in enumerate(BAD, 1):
    @case(f"B{i:02}", "I3-05 I3-06 I3-07" if mode.startswith(("hash_", "session_", "no_link"))
          else "I3-06 I3-07 I3-09" if mode in ("missing_record", "bad_record")
          else "I3-06 I3-07", "Clasificación de admisión", mode,
          f"sdv0: {stage}/{code}; vista {'unitaria' if code in CODES else 'vacía'}; quedan sdv1,sdv2")
    def reject(root, mode=mode, code=code, stage=stage):
        m = corpus(root, short=("sdv0",) if mode=="n" else ())
        change(root, m, mode)
        pair(root, "sdv", ["sdv1","sdv2"])
        _, _, summaries = inv._prepare(m, root, {})
        s = summaries["sdv"]
        rows = s["rejected"]
        eq([(r["id"],r["stage"],r["code"]) for r in rows],[("sdv0",stage,code)])
        eq(s["rejected_unaligned_inputs"], rows if code in CODES else [])
        eq([r["id"] for r in s["admitted"]],["sdv1","sdv2"])
        return {"rejected":rows, "view":s["rejected_unaligned_inputs"], "admitted":["sdv1","sdv2"]}


@case("B20", "I3-05 I3-06", "Sesión común corroborada", "Sin hash de Mix en descriptor/origen/evidencia; sesión idéntica",
      "Tres admitidos SDV, cero rechazos")
def session(root):
    m = corpus(root)
    change(root,m,"session_only")
    _,_,s = inv._prepare(m,root,{})
    eq(len(s["sdv"]["admitted"]),3)
    eq(s["sdv"]["rejected"],[])
    return {"admitted":len(s["sdv"]["admitted"]), "rejected":[]}


@case("B21", "I3-07 I3-09", "Duplicado principal", "Misma fila añadida a lista SDV",
      "ValueError antes de abrir Mix; ningún rechazo individual")
def duplicate(root):
    m = corpus(root)
    m["inst_estimates"].append(m["inst_estimates"][0])
    with patch.object(inv, "_input", side_effect=AssertionError("Mix abierto")) as read:
        error = raises(lambda: inv._prepare(m,root,{}), ValueError)
        eq(read.call_count,0)
        return {"error":str(error), "mix_calls":0}


@case("B22", "I3-09", "Integridad de operación", "Registro de origen con huella previamente conocida distinta",
      "Se propaga _IntegrityError")
def integrity(root):
    m = corpus(root)
    path = root/"sdv0-origin.json"
    error = raises(lambda: inv._prepare(m,root,{path:"0"*64}), inv._IntegrityError)
    return {"exception":type(error).__name__, "record":path.name}


@case("B23", "I3-07 I3-10", "Orden de candidatos con raíz en conflicto",
      "sdv0 y sdv1 con raíz sintética compartida; invertir orden",
      "Gana el primer candidato de cada orden; huella de manifiesto distinta")
def collision(root):
    m = corpus(root)
    for row in m["inst_estimates"][:2]:
        path = root/row["origin"]["source_ref"]
        record = json.loads(path.read_bytes())
        row["lineage"]["source_ids"] = ["shared"]
        record["estimates"][0]["lineage"] = row["lineage"]
        write_json(path, record)
    out = []
    for i in range(2):
        expected = "sdv0" if i==0 else "sdv1"
        pair(root,"sdv",[expected,"sdv2"])
        manifest_path = root/f"collision{i}.json"
        write_json(manifest_path,m)
        _,_,summaries = inv._prepare(m,root,{})
        s = summaries["sdv"]
        eq([r["id"] for r in s["admitted"]],[expected,"sdv2"])
        eq([r["code"] for r in s["rejected"]],["admitted_identity_collision"])
        out.append({"winner":expected,"rejection":s["rejected"][0],"sha256":digest(manifest_path)})
        m["inst_estimates"][:2] = reversed(m["inst_estimates"][:2])
    assert out[0]["sha256"] != out[1]["sha256"]
    return out


@case("C01", "I3-08 I3-10", "Softmax, interpolación, fallback y trazabilidad",
      "Dos bandas; logits diferenciales ln(3), ln(1/3); después NaN en banda 0",
      "Pesos (3/4,1/4), (1/2,1/2), (1/4,3/4); prior registrado en bin afectado")
def gating(root):
    cfg = dict(gating_params=config()["gating_params"], safety_fallback=config()["safety_fallback"],
               penalty_convex_weights={})
    prior = np.full((2,2),.5)
    profiles = np.array([[[1,0,0],[0,1,0]], [[0,1,0],[1,0,0]]])
    features = np.array([[math.log(3),0,0]]*2)
    state = inv._State(prior)
    hz, centers = np.array([0.,1.,2.]), np.array([0.,2.])
    pb = np.full((2,3),.5)
    weights, reasons, invalid = inv._gating(features,{},profiles,state,cfg,hz,centers,pb)
    np.testing.assert_allclose(weights,[[.75,.5,.25],[.25,.5,.75]], atol=1e-15, rtol=0)
    eq(reasons,[])
    features[0,0] = np.nan
    fallback, reasons, invalid = inv._gating(features,{},profiles,state,cfg,hz,centers,pb)
    eq(reasons,[("nonfinite_indicator_or_score",0)])
    # Mismo orden que _synthesize: registrar el bin tras aplicar el prior.
    fallback[:,:1] = pb[:,:1]
    trace = inv._FallbackTrace("sdv",["a","b"],cfg)
    trace.record(1,"L",fallback,reasons,invalid,np.array([0,1,3]))
    out = trace.report()
    eq(out["vectors"],[[.5,.5]])
    eq(out["unique_replaced_bins"],1)
    eq(out["band_events"],1)
    event, = out["events"]
    eq([event[k] for k in ("frame","channel","band","bin","effective_vector","weight_type")],
       [1,"L",0,0,0,"interpolated_prior"])
    eq(event["config_sha256"],hashlib.sha256(inv.io._json_bytes(cfg)).hexdigest())
    return {"weights":weights.tolist(), "trace":out, "weights_report":state.report()}


@case("C02", "I3-04 I3-08 I3-10", "Guardas de normalización",
      "Masa cero, negativa, NaN, infinita y masa exactamente den_eps",
      "None para todos los casos inválidos")
def guards(root):
    result = [inv._normalize(np.array(v),.125,1e-8,check_total=False)
              for v in ([0,0],[-1,2],[np.nan,1],[np.inf,1],[.125,0])]
    eq(result,[None]*5)
    return result


@case("C03", "I3-10", "S08: reducción sensible a un ULP", "Riesgos 1,2^-52,2^-52; pesos 1/2,1/4,1/4; JSON invertido; amplificación 2^53",
      "Reducción 0x1.0000000000000p-1; inversa sin ordenar +1 ULP; pesos y ruta normal idénticos")
def order(root):
    cfg = config()
    keys = sorted(["e_proj","e_quad","e_sil"])
    cfg["penalty_convex_weights"] = dict(zip(keys,[.5,.25,.25]))
    cfg["gating_params"].update(alpha_reg=2**52,alpha_pen=2**53)
    risks = {k: np.array([[v],[0.]]) for k,v in zip(keys,[1.,2**-52,2**-52])}
    terms = [p*risks[k][0,0] for k,p in cfg["penalty_convex_weights"].items()]
    eq(float(sum(terms)).hex(),.5.hex())
    eq(float(sum(reversed(terms))).hex(),float(np.nextafter(.5,1.)).hex())
    profiles = np.array([[[1,0,0]],[[0,0,0]]])
    prior = np.full((2,1),.5)
    observed = []
    # Observar la matriz de penalización justo antes de escalarla: sin reemplazar
    # la operación del piloto. El trace es local y solo observa esa línea.
    import linecache
    for i in range(2):
        if i:
            cfg["penalty_convex_weights"] = dict(reversed(list(cfg["penalty_convex_weights"].items())))
        path = root/f"order{i}.json"
        write_json(path,cfg)
        raw = json.loads(path.read_bytes())
        # Usar el orden original de cada JSON para que la ordenación de
        # _global_config no oculte una regresión en la reducción de _gating.
        effective,_,_ = inv._global_config(raw,"vocal")
        effective["penalty_convex_weights"] = raw["penalty_convex_weights"]
        measured = []
        def trace(frame,event,arg):
            if (event=="line" and frame.f_code is inv._gating.__code__ and
                    linecache.getline(frame.f_code.co_filename,frame.f_lineno).lstrip().startswith("score =")):
                measured.append(float(frame.f_locals["penalty"][0,0]).hex())
            return trace if frame.f_code is inv._gating.__code__ else None
        previous = sys.gettrace()
        try:
            sys.settrace(trace)
            w, reasons, bad = inv._gating(np.array([[1.,0,0]]),risks,profiles,inv._State(prior),
                effective,np.array([0.]),np.array([0.]),prior)
        finally:
            sys.settrace(previous)
        eq(measured,[.5.hex()])
        np.testing.assert_array_equal(w,prior)
        eq(reasons,[])
        eq(bad.tolist(),[False])
        observed.append({"reduction":measured[0],"weights":w.tolist(),"fallback":reasons,
                         "manifest_sha256":digest(path),
                         "config_sha256":hashlib.sha256(inv.io._json_bytes(effective)).hexdigest()})
    assert observed[0]["manifest_sha256"] != observed[1]["manifest_sha256"]
    eq(observed[0]["config_sha256"],observed[1]["config_sha256"])
    return {"permutations":observed,"unsorted_reverse":float(sum(reversed(terms))).hex()}


@case("D01", "I3-03 I3-06 I3-12", "Informe de suspensión, par y contadores",
      "Tres candidatos SDV, uno rechazado por offset; evidencia de par equivocada",
      "2 admitidos, 1 rechazo, C7 no ejecutado; solo report.json sin WAV")
def suspension(root):
    m = corpus(root)
    change(root,m,"offset")
    report = render(root,m)
    eq(json.loads((root/"result/report.json").read_bytes()),report)
    eq(sorted(p.name for p in (root/"result").iterdir()),["report.json"])
    eq((report["status"],report["processing_status"],report["C7"]),
       ("SUSPENDED","NOT_EXECUTED","NOT_EXECUTED"))
    b = report["branches"]["sdv"]
    eq((len(b["admitted"]),len(b["rejected"]),len(b["rejected_unaligned_inputs"])),(2,1,1))
    assert "no corresponde" in b["consensus_suspended_reason"], b
    eq(report["outputs"],{})
    return {"status":report["status"],"processing_status":report["processing_status"],
            "c7":report["C7"],"counts":[2,1,1],"reason":b["consensus_suspended_reason"]}


@case("D02", "I3-08 I3-10 I3-12", "Extremo a extremo y permutación de claves",
      "2 ramas, seno/coseno estéreo FLOAT a 44.1kHz por 4096 muestras; dos manifiestos equivalentes",
      "Dos WAV finitos; SHA y métricas cotejadas; mismo hash de muestras y config; C7 no ejecutado")
def outputs(root):
    m = corpus(root)
    m["branch_sdi"]["model_profiles"] = {"sdi0":[[1,0,0],[0,1,0]],"sdi1":[[0,1,0],[1,0,0]]}
    a,b = render(root,m,"normal"),render(root,m,"reordered",True)
    for label,r in (("normal",a),("reordered",b)):
        eq(json.loads((root/label/"report.json").read_bytes()),r)
        eq(r["status"],"OUTPUTS_WRITTEN")
        eq(r["processing_status"],"EXECUTED")
        eq(r["C7"],"NOT_EXECUTED")
        eq(r["experimental_validation"],"NOT_EXECUTED")
        eq(r["manifest_sha256"],digest(root/(label+".json")))
        samples = {}
        for name, info in r["outputs"].items():
            path = root/label/info["file_path"]
            signal, rate = sf.read(path,dtype="float32",always_2d=True)
            eq((signal.shape,rate),((N,2),RATE))
            assert np.isfinite(signal).all()
            eq(info["sha256"],digest(path))
            eq(info["sha256_samples_f32le"],hashlib.sha256(signal.astype("<f4").tobytes()).hexdigest())
            samples[name] = signal.astype("float64")
            diag = r["branches"][name]["diagnostics"]
            for c in ("L","R"):
                np.testing.assert_allclose(
                    np.sum(diag["weights_and_fallbacks"][c]["mean_weight_by_model_band"],axis=0),
                    [1,1],atol=1e-12,rtol=0)
            assert diag["min_ola_denominator"] > 0
        x,_ = sf.read(root/"mix.wav",dtype="float64")
        residual = x-samples["sdv"]-samples["sdi"]
        np.testing.assert_allclose(r["metrics"]["residual"]["rms_lr"],np.sqrt(np.mean(residual**2,axis=0)),
                                   atol=1e-15,rtol=0)
        np.testing.assert_array_equal(r["metrics"]["residual"]["peak_lr"],np.max(np.abs(residual),axis=0))
    assert a["manifest_sha256"] != b["manifest_sha256"]
    eq(a["config_sha256"],b["config_sha256"])
    for name in ("sdv","sdi"):
        eq(a["outputs"][name]["sha256_samples_f32le"], b["outputs"][name]["sha256_samples_f32le"])
    eq(a["metrics"],b["metrics"])
    return {"outputs":a["outputs"],"metrics":a["metrics"],"manifest_hashes":[a["manifest_sha256"],b["manifest_sha256"]],
            "config_sha256":a["config_sha256"],"C7":a["C7"]}


@case("D03", "I3-12", "Oráculos independientes de denominadores",
      "T=0,1,2; (.75,.25)→(.25,.75); una transición y diferencia L1=1",
      "null cuando T=0; cero válido T=1; T=2 L1=.5 y cambios=1/(2*hop/SR)")
def metrics(root):
    state = inv._State(np.array([[.5],[.5]]))
    zero = state.report()
    state.measure(np.array([[.75],[.25]]),[])
    one = state.report()
    state.measure(np.array([[.25],[.75]]),[])
    two = state.report()
    eq(zero["mean_temporal_l1_by_band"],None)
    eq(zero["mean_weight_by_model_band"],None)
    eq(one["mean_temporal_l1_by_band"],[0.])
    eq(one["dominant_weight_changes_per_second_by_band"],[0.])
    eq(two["mean_temporal_l1_by_band"],[.5])
    eq(two["dominant_weight_changes_per_second_by_band"],[44100/2048])
    eq(two["mean_weight_by_model_band"],[[.5],[.5]])
    return [zero,one,two]



@case("B24", "I3-06 I3-07", "Vista mixta y reserva por orden",
      "SDV: formato inválido, offset, admitido; SDI: raíz ya admitida en SDV, otro candidato válido",
      "Vista SDV solo offset; colisión SDI fuera de vista con referencia al ganador SDV")
def mixed(root):
    m = corpus(root)
    change(root,m,"leaf_scope")
    ev = root/"sdv1-alignment.json"
    data = json.loads(ev.read_bytes())
    data["declared_offset_samples"] = 1
    write_json(ev,data)
    row = m["voc_estimates"][0]
    rec = root/row["origin"]["source_ref"]
    data = json.loads(rec.read_bytes())
    row["lineage"]["source_ids"] = ["sdv2"]
    data["estimates"][0]["lineage"] = row["lineage"]
    write_json(rec,data)
    _,_,s = inv._prepare(m,root,{})
    a,b = s["sdv"],s["sdi"]
    eq([r["code"] for r in a["rejected"]],["record_format_error","temporal_metadata_conflict"])
    eq(a["rejected_unaligned_inputs"],a["rejected"][1:])
    losing, = b["rejected"]
    eq(losing["code"],"admitted_identity_collision")
    eq(b["rejected_unaligned_inputs"],[])
    assert "sdv2" in json.dumps(losing), losing
    return {"rejected_sdv":a["rejected"],"view_sdv":a["rejected_unaligned_inputs"],"rejected_sdi":b["rejected"]}


@case("B25", "I3-09", "Mix ausente", "Manifiesto válido; eliminar WAV del Mix sintético",
      "FileNotFoundError fatal; no crear destino de salida")
def no_mix(root):
    m = corpus(root)
    (root/"mix.wav").unlink()
    raises(lambda: render(root,m),FileNotFoundError)
    eq((root/"result").exists(),False)
    return {"exception":"FileNotFoundError","output_exists":False}


@case("D05", "I3-09", "Escritura fallida y destino previo",
      "Inyectar OSError en write_report; segundo intento con directorio y marcador previos",
      "Propaga OSError sin salida nueva; FileExistsError conserva marcador del destino anterior")
def write_failure(root):
    m = corpus(root)
    m["inst_estimates"] = []
    with patch.object(inv.io,"write_report",side_effect=OSError("fallo sintético de escritura")):
        err = raises(lambda: render(root,m), OSError)
    eq(str(err),"fallo sintético de escritura")
    eq((root/"result").exists(),False)
    (root/"result").mkdir()
    marker = root/"result/previous"
    marker.write_text("intacto")
    raises(lambda: render(root,m),FileExistsError)
    eq(marker.read_text(),"intacto")
    return {"write_error":str(err),"previous":marker.read_text(),"new_output":False}


@case("D06", "I3-10", "Identidad binaria WAV (comprobación adicional)",
      "Mismo manifiesto, ≥1.1 s entre ejecuciones; comparar muestras y bytes del contenedor",
      "Igualdad byte a byte (criterio adicional, no exigido por S08)")
def wav_bytes(root):
    m = corpus(root)
    a = render(root,m,"a")
    time.sleep(1.1)
    b = render(root,m,"b")
    observations = {}
    for name in ("sdv","sdi"):
        info = a["outputs"][name]
        eq(info["sha256_samples_f32le"],b["outputs"][name]["sha256_samples_f32le"])
        first,second = [(root/key/info["file_path"]).read_bytes() for key in ("a","b")]
        diffs = [i for i,(x,y) in enumerate(zip(first,second)) if x!=y]
        def peak_timestamp(raw):
            pos = 12
            while pos+8 <= len(raw):
                size = int.from_bytes(raw[pos+4:pos+8],"little")
                if raw[pos:pos+4] == b"PEAK" and size >= 8:
                    return pos+12,int.from_bytes(raw[pos+12:pos+16],"little")
                pos += 8 + size + size%2
            return None
        timestamps = [peak_timestamp(raw) for raw in (first,second)]
        only_peak_time = (len(first)==len(second) and all(timestamps) and
                          timestamps[0][0]==timestamps[1][0] and
                          all(timestamps[0][0] <= i < timestamps[0][0]+4 for i in diffs))
        observations[name] = dict(diff_offsets=diffs,peak_timestamps=timestamps,
                                  only_peak_time=bool(only_peak_time),
                                  file_hashes=[info["sha256"],b["outputs"][name]["sha256"]],
                                  sample_hash=info["sha256_samples_f32le"])
    if any(len(set(item["file_hashes"]))>1 for item in observations.values()):
        raise AssertionError(json.dumps(observations,sort_keys=True))
    return observations


def main():
    results = []
    for id_,req,scenario,inputs,expected,fn in CASES:
        row = dict(id=id_,requirements=req,scenario=scenario,input=inputs,expected=expected)
        with tempfile.TemporaryDirectory(prefix="inv3-fixture-") as tmp:
            try:
                row.update(observed=fn(Path(tmp)),status="PASS",evidence=f"Oráculo ejecutado: {fn.__name__}")
            except Exception as exc:
                row.update(status="FAIL",observed=f"{type(exc).__name__}: {exc}".replace(tmp,"<fixture>"),
                           evidence=traceback.format_exc().replace(tmp,"<fixture>").replace(str(REPO),"<repo>"))
        results.append(row)
    results.append(dict(id="D04",requirements=["I3-11"],scenario="Publicación atómica de conjunto",
                        input=None,expected="Mejora opcional implementada",observed=None,
                        status="NOT_EXECUTED",evidence="Aplazada: el piloto copia cada archivo por separado."))
    document = dict(base=BASE,runtime=dict(python=platform.python_version(),machine=platform.machine(),
                    numpy=np.__version__,soundfile=sf.__version__,libsndfile=sf.__libsndfile_version__),
                    results=results)
    print(json.dumps(document,ensure_ascii=False,allow_nan=False,indent=2))
    return int(any(r["status"]=="FAIL" for r in results))


if __name__=="__main__":
    sys.exit(main())
