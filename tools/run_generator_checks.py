"""Run actual generator checkpoint fixtures only on an explicit Blender 5.3.x."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path
from run_blender_checks import version_from_output

ROOT=Path(__file__).resolve().parents[1]
CASES={"G01_public_build","G02_selective","G03_axis_mirror","G04_five_point_seed","G08_single_plane_cut","G01_size_modes","G04_G05_guide_pair","G04_scope_guard","G04_profile_field","G04_chord_field","G04_PCR","G04_general_guide","G04_G05_unified_guide","G06_automatic_mapping","G06_straight_margins","G08_axis_repeat","G08_axis_frame_experiment","G08_axis_repeat_postcondition","G09_deformed_meshes","G07_cut_plan_contract","G07_finalized_flat_candidate","G07_G08_G09_pipeline","G08_G12_island_pipeline","G06_manual_fixed","G06_G09_manual_pipeline","G06_snap_straights","G06_fit_snap_manual","G06_G09_fit_snap_pipeline","G06_G09_exterior_snap","G06_G09_fixed_snap_extended","G06_G09_exact_request_witness","G07_follow_cut_union","G07_G09_follow_profile","G08_planar_triangle","G10_planar_support","G11_native_emitter","G11_source_lineage","G11_quad_cycle_witness","G11_quad_diagonal_witness","G11_forced_quad_symmetry","G11_native_beauty_witness","G11_actual_mapped_reflection","G11_native_quad_plan","G11_alternate_parity","G11_regular_strip","G11_strip_components","G11_strip_graph","G11_alternate_emission","G11_ngon_api_inventory","G11_general_polygon_cycles","G11_ngon_convex_native","G11_ngon_common_feasibility","G11_ngon_proxy_emission","G01_long_node_ids","G11_proxy_atlas_lookup","G13_preview_selector","G13_automatic_root_candidate"}


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--blender",type=Path,required=True)
    ap.add_argument("--out",type=Path,required=True)
    args=ap.parse_args()
    out=args.out.resolve();out.mkdir(parents=True,exist_ok=True)
    for name in ("generator.log","generator_report.json","generator_gate.json"):
        (out/name).unlink(missing_ok=True)
    gate={"manual_qa_ready":False,"checkpoint_passed":False,"errors":[]}
    try:
        if not args.blender.is_file():raise ValueError("explicit executable required")
        binary=str(args.blender.resolve())
        v=subprocess.run([binary,"--version"],check=True,capture_output=True,text=True,timeout=30)
        version=version_from_output(v.stdout)
        r=subprocess.run([binary,"--background","--factory-startup","--disable-autoexec","--threads","2",
                          "--python-exit-code","17","--python",str(ROOT/"tests/blender_53_generator.py")],
                         stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors="replace",timeout=600)
        (out/"generator.log").write_text(r.stdout,encoding="utf-8")
        # Echo per-fixture reports in Actions job log: no artifact download required for first triage.
        for line in r.stdout.splitlines():
            if line.startswith(("ZB_GENERATOR_CASE ","ZB_GENERAL_TRIAL ","ZB_UNIFIED_TRIAL ","ZB_MAPPING_TRIAL ","ZB_MARGIN_TRIAL ","ZB_AXIS_REPEAT_FAILURE ","ZB_AXIS_FRAME_TRIAL ","ZB_AXIS_GUARD_TRIAL ","ZB_DEFORM_TRIAL ","ZB_CUT_PIPELINE_TRIAL ","ZB_ISLAND_PIPELINE_TRIAL ","ZB_MANUAL_FIXED_TRIAL ","ZB_MANUAL_PIPELINE_TRIAL ","ZB_SNAP_MARGIN_TRIAL ","ZB_FIT_SNAP_TRIAL ","ZB_FIT_CUT_TRIAL ","ZB_EXTERIOR_SNAP_TRIAL ","ZB_FIXED_SNAP_EXTENSION_TRIAL ","ZB_EXACT_WITNESS_TRIAL ","ZB_FOLLOW_UNION_TRIAL ","ZB_FINALIZED_FLAT_TRIAL ","ZB_FOLLOW_PIPELINE_TRIAL ","ZB_PLANAR_TRIANGLE_TRIAL ","ZB_PLANAR_PIPELINE_TRIAL ","ZB_TRIANGLE_EMIT_TRIAL ","ZB_TRIANGLE_LINEAGE_TRIAL ","ZB_QUAD_WITNESS_TRIAL ","ZB_QUAD_DIAGONAL_TRIAL ","ZB_FORCED_SYMMETRY_TRIAL ","ZB_BEAUTY_WITNESS_TRIAL ","ZB_ACTUAL_REFLECTION_TRIAL ","ZB_NATIVE_QUAD_PLAN_TRIAL ","ZB_ALTERNATE_PARITY_TRIAL ","ZB_REGULAR_STRIP_TRIAL ","ZB_STRIP_COMPONENT_TRIAL ","ZB_STRIP_GRAPH_TRIAL ","ZB_ALTERNATE_EMIT_TRIAL ","ZB_NGON_API_INVENTORY ","ZB_GENERAL_CYCLE_TRIAL ","ZB_NGON_NATIVE_TRIAL ","ZB_NGON_COMMON_TRIAL ","ZB_NGON_PROXY_TRIAL ","ZB_PROXY_ATLAS_TRIAL ")):print(line,flush=True)
        prefix="ZB_GENERATOR_REPORT "
        reports=[line[len(prefix):] for line in r.stdout.splitlines() if line.startswith(prefix)]
        if len(reports)!=1:raise ValueError(f"expected one generator report, received {len(reports)}; exit={r.returncode}")
        report=json.loads(reports[0])
        (out/"generator_report.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",encoding="utf-8")
        if report.get("version")!=list(version):gate["errors"].append("incorrect Blender version")
        if report.get("schema")!=1 or report.get("suite")!="ZB_GENERATOR_CHECKPOINT_43":gate["errors"].append("incorrect schema")
        if not isinstance(report.get("build_hash"),str) or report["build_hash"].strip().lower() in ("","unknown","none"):gate["errors"].append("missing Blender build hash")
        if report.get("source_sha256")!=hashlib.sha256((ROOT/"z_bend.py").read_bytes()).hexdigest():gate["errors"].append("source hash mismatch")
        if report.get("fixtures_sha256")!=hashlib.sha256((ROOT/"tests/blender_53_generator.py").read_bytes()).hexdigest():gate["errors"].append("fixtures hash mismatch")
        if report.get("manual_qa_ready") is not False:gate["errors"].append("manual QA must remain blocked")
        cases=report.get("cases",[])
        ids=[c["case"] for c in cases]
        if set(ids)!=CASES or len(ids)!=len(CASES):gate["errors"].append("missing/duplicate/unexpected case")
        gate["errors"].extend(f'{c["case"]}: {c.get("status")}' for c in cases if c.get("status")!="PASS")
        if r.returncode!=0:gate["errors"].append(f"Blender exit {r.returncode}")
        gate["checkpoint_passed"]=not gate["errors"]
    except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError) as exc:
        gate["errors"].append(f"{type(exc).__name__}: {exc}")
    (out/"generator_gate.json").write_text(json.dumps(gate,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(gate,indent=2),flush=True)
    return 0 if gate["checkpoint_passed"] else 1


if __name__=="__main__":
    raise SystemExit(main())
