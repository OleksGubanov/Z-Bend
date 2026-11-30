"""Z-Bend local-only TEST20+ verification. Python stdlib, no network or Actions.
Fresh evidence folder per invocation; full gate fails closed.
"""
from __future__ import annotations
import argparse
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = (5, 3, 0)
BUILD = "02f0899d78e3"
REFS = {
    "pre5": ("5c6661c41a329f75ebb74792336b7038ef912fd4", "677f7baa44b0d35d3c94f504e3748c01c130a5d87ce3fd0e280b52dc334f4c2c"),
    "test17": ("905e1362b9f6a3ada61969303fb4bf53742b34b8", "d47851b4b4652bdc153a5d8f7fec256c12faafb3935b03830b862da28a530442"),
    "test22": ("b220fedcf19b8b5a72ff561d37e8ada289aae24d", "479351f68056ce342859d0fb43eb3102185c766a8158deb3ae8fda3e068d633f"),
}
SMOKE = ("symmetry", "island_isolation")
FULL = ("generator1", "generator2", "generator3", "equivalence_pre5", "equivalence_test17",
        "cleanup_contract", "peel_ab", "peel_contract", "slicing_cutters", "end_weld_regression",
        "editing", "support_errors", "architecture", "anchors", "final_position", "selective_stack", "preview_selective", "input_reserve", "layout", "layout_narrow")
PERF = ("performance_window", "performance_support_dissolve", "performance_window_4_islands")
FULL_STEPS = ("host", "syntax", "runtime", "reference_pre5", "reference_test17", "reference_test22", *SMOKE, *FULL, *PERF)
HEADLESS_STEPS = tuple(name for name in FULL_STEPS if name not in ("layout", "layout_narrow"))
GEOMETRY_STEPS = tuple(name for name in HEADLESS_STEPS if name not in PERF)
COUNTS = {"symmetry": 13, "island_isolation": 8, "generator1": 28, "generator2": 14, "generator3": 15,
          "equivalence_pre5": 132, "equivalence_test17": 132, "cleanup_contract": 24,
          "peel_ab": 32, "peel_contract": 5, "slicing_cutters": 10, "editing": 115,
          "architecture": 38, "anchors": 96, "final_position": 57, "selective_stack": 10, "preview_selective": 28, "input_reserve": 30, **dict.fromkeys(PERF, 12)}

def digest(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def write_json(path, value):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False)+"\n", encoding="utf-8")
    tmp.replace(path)

def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"), parse_constant=lambda x: (_ for _ in ()).throw(ValueError("Nonfinite JSON: "+x)))

def verify_version(output):
    v = re.search(r"(?m)^Blender (\d+)\.(\d+)\.(\d+)\b", output)
    h = re.search(r"(?mi)^\s*build hash:\s*([0-9a-f]+)\b", output)
    if not v or tuple(map(int, v.groups())) != VERSION or not h or h.group(1) != BUILD:
        raise ValueError("Require Blender 5.3.0 build "+BUILD+"; see runtime.log. No native script launched.")

def inputs_manifest(root=ROOT):
    paths = [root/"z_bend.py"]
    for d in ("tests", "tools", "docs/diagnostics"):
        base = root/d
        paths.extend(p for p in base.rglob("*") if p.is_file() and "__pycache__" not in p.parts and
                     (p.suffix==".py" or ("tests/assets" in p.relative_to(root).as_posix())))
    return {p.relative_to(root).as_posix(): digest(p) for p in sorted(set(paths))}

def verify_report(name, path, source_hash):
    data=load_json(path)
    rawver=data.get("version",data.get("blender"))
    if isinstance(rawver,str): rawver=tuple(map(int,re.match(r"^(?:Blender )?(\d+)\.(\d+)\.(\d+)",rawver).groups()))
    if tuple(rawver or ())!=VERSION or data.get("build_hash",data.get("hash",data.get("build")))!=BUILD:
        raise ValueError(name+": runtime identity mismatch")
    if data.get("source_sha256",data.get("generator_sha256"))!=source_hash:
        raise ValueError(name+": source identity mismatch")
    if name.startswith("layout"):
        groups=data.get("groups",[])
        if not data.get("complete") or data.get("error") or data.get("capture_errors") or not groups:
            raise ValueError(name+": incomplete capture")
        stages=[g["stage"] for g in groups]
        if sorted(stages)!=data.get("expected_stages") or len(stages)!=len(set(stages)):
            raise ValueError(name+": missing/duplicate stages")
        if any(g["overlaps"] or g["backwards"] or g["frame_collisions"] for g in groups):
            raise ValueError(name+": layout collision")
        if name=="layout" and len(list(path.parent.glob("*.png")))!=len(groups):
            raise ValueError(name+": missing group images")
        return len(groups)
    cases=data.get("cases")
    if not isinstance(cases,(list,dict)) or not cases or (name in COUNTS and len(cases)!=COUNTS[name]):
        raise ValueError(name+": missing/incorrect case count")
    if name=="support_errors":
        if not isinstance(cases,dict) or not {"synthetic/folded_sloped_quad","injected/tri","injected/planar","injected/both","reopened/both"}.issubset(cases):
            raise ValueError(name+": missing required error regression")
    else:
        if not isinstance(cases,list): raise ValueError(name+": expected case list")
        if name=="end_weld_regression":
            strict=[r for r in cases if r.get("strict") and r.get("version")=="TEST13"]
            if len(strict)!=2 or any(r.get("status")!="PASS" for r in strict) or any(r.get("status") not in {"PASS","OBSERVED_DEFECT"} for r in cases):
                raise ValueError(name+": required historical strict regression failed")
        elif name in ("symmetry",*PERF):
            if any(r.get("equal") is not True for r in cases): raise ValueError(name+": non-equivalent result")
            if name in PERF:
                if data.get("baseline_sha256")!=REFS["test17"][1] or any(len(r["samples_ms"])!=2 or any(len(s)!=6 or any(v<=0 for v in s) for s in r["samples_ms"]) for r in cases):
                    raise ValueError(name+": incomplete measurements or incorrect baseline")
        elif name in ("final_position","selective_stack"):
            if any(not r.get("case") for r in cases): raise ValueError(name+": missing cases")
        elif any(r.get("status")!="PASS" for r in cases):
            raise ValueError(name+": case not PASS")
        ids=[(str(r.get("mask")),str(r.get("plan"))) for r in cases] if name=="peel_ab" else [r.get("case") for r in cases]
        if name not in PERF and name!="end_weld_regression" and (None in ids or len(set(ids))!=len(ids)):
            raise ValueError(name+": invalid/duplicate case IDs")
    if name=="input_reserve":
        expected={f"full_margin/{side}/{snap}/{rule}" for side in (0,1) for snap in (False,True) for rule in (0,1,2)}
        expected.update(f"full_freeze/{side}/{snap}/{manual}" for side in (0,1) for snap in (False,True) for manual in (False,True))
        expected.update(f"combined/{sm}/{sf}" for sm in (False,True) for sf in (False,True))
        expected.update(("proportional_margin_pair","proportional_freeze_pair","snap_with_less_than_002_free","shared_full_freeze","exterior_full_freeze","terminal_straight"))
        if set(ids)!=expected:raise ValueError(name+": case coverage mismatch")
    if name=="preview_selective":
        expected={mode+"/"+case for mode in ("Result","Bent Guide","Flat Guide","Prepared Mesh","Sliced Mesh","Slicing Cutters") for case in ("default","oriented")}
        expected.update(("all_false_result","invalid_raw/False","invalid_raw/True","show_bounds_raw","margin/one_side","margin/both_equal","margin/both_asymmetric","margin/zero_angle"))
        expected.update("margin_full_result/"+str(side)+"/"+str(snap) for side in (0,1) for snap in (False,True))
        expected.update("window_inputs/"+str(sm)+"/"+str(sf) for sm in (False,True) for sf in (False,True))
        if data.get("baseline_sha256")!=REFS["test22"][1] or set(ids)!=expected:
            raise ValueError(name+": baseline identity or case coverage mismatch")
        angles={"margin/one_side":0.,"margin/both_equal":11.25,"margin/both_asymmetric":0.,"margin/zero_angle":0.}
        for case in cases:
            if case["case"] in angles and abs(case.get("max_turn_degrees",float("inf"))-angles[case["case"]])>.01:
                raise ValueError(name+": margin witness differs from reference contract")
    if name.startswith("equivalence_") and data.get("baseline_sha256")!=REFS[name.split("_",1)[1]][1]:
        raise ValueError(name+": wrong baseline")
    if name.startswith("generator"):
        bounds={"generator1":[1,28],"generator2":[29,42],"generator3":[43,57]}[name]
        if data.get("range")!=bounds or len(data.get("all_case_ids",[]))!=57 or [r["case"] for r in cases]!=data["all_case_ids"][bounds[0]-1:bounds[1]] or data.get("fixtures_sha256")!=digest(ROOT/"tests/blender_53_generator.py"):
            raise ValueError(name+": generator fixture coverage mismatch")
    return len(cases)

def run_process(command, logfile, timeout, env=None):
    with logfile.open("wb") as log:
        result=subprocess.run([str(x) for x in command],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=timeout,env=env)
    if result.returncode: raise RuntimeError(f"exit {result.returncode}; see {logfile.name}")

def reference(key, supplied, out):
    commit, expected=REFS[key]
    target=out/(key+".py")
    if supplied:
        raw=Path(supplied).resolve().read_bytes()
    else:
        # Local git object only. Never fetch, authenticate, or make network requests.
        raw=subprocess.run(["git","show",commit+":z_bend.py"],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True,timeout=30).stdout
    if hashlib.sha256(raw).hexdigest()!=expected: raise ValueError(key+": reference hash mismatch")
    target.write_bytes(raw)
    return target

def run(args):
    out=Path(args.out).resolve()
    # Do not overwrite evidence or accidentally reuse old PASS reports.
    out.mkdir(parents=True,exist_ok=False)
    manifest=inputs_manifest()
    report={"schema":1,"mode":args.mode,"source_sha256":manifest["z_bend.py"],"input_sha256":manifest,
            "platform":platform.platform(),"host_python":sys.version,"started_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),
            "manual_qa_ready":False,"steps":[]}
    def save():write_json(out/"pipeline.json",report)
    save()
    lock=Lock()
    order={name:j for j,name in enumerate(FULL_STEPS)}
    def step(name, fn):
        row={"name":name,"status":"RUNNING"}
        with lock:
            report["steps"].append(row)
            report["steps"].sort(key=lambda r:order[r["name"]])
            save()
            print("RUN",name,flush=True)
        started=time.monotonic()
        try:
            details=fn()
            result={"status":"PASS","details":details}
        except Exception as exc:
            result={"status":"FAIL","error":str(exc)}
        with lock:
            row.update(result,seconds=round(time.monotonic()-started,3))
            save()
            print(row["status"],name,row.get("error",""),flush=True)
        return row["status"]=="PASS"
    def host():
        run_process([sys.executable,"-m","unittest","discover","-s","tests","-v"],out/"host.log",120)
    def syntax():
        # compile without writing pyc into the checkout.
        for p in manifest:
            if p.endswith(".py"): compile((ROOT/p).read_bytes(),p,"exec")
        return sum(p.endswith(".py") for p in manifest)
    if not step("host",host) or not step("syntax",syntax): return 1
    if args.mode=="host": return 0
    def runtime():
        if not args.blender or not Path(args.blender).is_file():raise ValueError("Explicit Blender 5.3.0 executable required (--blender).")
        run_process([Path(args.blender).resolve(),"--version"],out/"runtime.log",30)
        verify_version((out/"runtime.log").read_text(errors="replace"))
        return {"version":list(VERSION),"build":BUILD}
    if not step("runtime",runtime): return 1
    b=Path(args.blender).resolve()
    refs={}
    for name in REFS:
        if not step("reference_"+name,lambda name=name: str(refs.setdefault(name,reference(name,getattr(args,name,None),out)))):return 1
    def native(name, script, args_for_script, target, gui=False, narrow=False):
        def call():
            if gui:
                prefix=[]
                if args.xvfb:
                    xvfb=shutil.which("xvfb-run")
                    if not xvfb:raise ValueError("xvfb-run not found")
                    prefix=[xvfb,"-a","-s","-screen 0 1920x1080x24"]
                cmd=[*prefix,b,"--window-geometry","20","20","1060" if narrow else "1780","780" if narrow else "980",
                     "--factory-startup","--disable-autoexec","--gpu-backend","opengl"]
            else:cmd=[b,"--background","--factory-startup","--disable-autoexec"]
            cmd += ["--threads",str(args.threads),"--python-exit-code","17","--python",ROOT/"tests"/script,"--",*args_for_script]
            env=os.environ.copy()
            if gui and args.xvfb:
                env.pop("WAYLAND_DISPLAY",None);env["LIBGL_ALWAYS_SOFTWARE"]="1"
            run_process(cmd,out/(name+".log"),args.timeout,env)
            return {"cases":verify_report(name,target,report["source_sha256"]),"report":target.relative_to(out).as_posix(),"sha256":digest(target)}
        return step(name,call)
    def simple(name,script=None,*extra):
        target=out/(name+".json")
        return native(name,"blender_53_"+(script or name)+".py",[*extra,target],target)
    if not simple("symmetry","symmetry_algorithms") or not simple("island_isolation"):return 1
    if args.mode=="smoke":return 0
    # Independent native suites each get their own Blender process and
    # evidence path. Benchmarks and GUI remain sequential and only start
    # after every geometry process has exited.
    tasks=[]
    for i,(a,c) in enumerate(((1,28),(29,42),(43,57)),1):
        name="generator"+str(i);target=out/(name+".json")
        tasks.append(lambda name=name,a=a,c=c,target=target:native(name,"blender_53_generator_shard.py",[a,c,target],target))
    for name in ("pre5","test17"):
        tasks.append(lambda name=name:simple("equivalence_"+name,"pre5_equivalence",refs[name]))
    for name in ("cleanup_contract","peel_ab","peel_contract","slicing_cutters","end_weld_regression","editing","support_errors"):
        tasks.append(lambda name=name:simple(name))
    for name in ("architecture","anchors"):
        target=out/(name+".json")
        tasks.append(lambda name=name,target=target:native(name,"blender_53_architecture.py",["--out",out,"--suite",name],target))
    tasks.append(lambda:simple("final_position"))
    tasks.append(lambda:simple("selective_stack"))
    tasks.append(lambda:simple("preview_selective", None, refs["test22"]))
    tasks.append(lambda:simple("input_reserve"))
    with ThreadPoolExecutor(max_workers=getattr(args,"jobs",1)) as pool:
        results=list(pool.map(lambda fn:fn(),tasks))
    ok=all(results)
    for narrow in ((False,True) if args.mode=="full" else ()):
        name="layout_narrow" if narrow else "layout";d=out/name;d.mkdir()
        ok=native(name,"blender_53_layout.py",[d,*(["--narrow"] if narrow else [])],d/"layout.json",True,narrow) and ok
    # Do not benchmark a failed geometry candidate.
    if not ok:return 1
    for fixture in (() if args.mode=="geometry" else ("window","support_dissolve","window_4_islands")):
        ok=simple("performance_"+fixture,"symmetry_performance",refs["test17"],fixture) and ok
    # Same files, all expected steps and evidence must still be present.
    if inputs_manifest()!=manifest:raise RuntimeError("Inputs changed during run; no manual QA")
    expected={"full":FULL_STEPS,"headless":HEADLESS_STEPS,"geometry":GEOMETRY_STEPS}[args.mode]
    passed=ok and tuple(r["name"] for r in report["steps"])==expected and all(r["status"]=="PASS" for r in report["steps"])
    report["manual_qa_ready"]=passed and args.mode=="full"
    report["headless_native_pass"]=passed and args.mode=="headless"
    report["geometry_native_pass"]=passed
    if args.mode in ("headless","geometry"):report["gui_layout_status"]="NOT_RUN_REQUIRES_DISPLAY"
    if args.mode=="geometry":report["performance_status"]="NOT_RUN_GEOMETRY_ONLY"
    save()
    return 0 if passed else 1

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--mode",choices=("host","smoke","geometry","headless","full"),default="host")
    ap.add_argument("--out",required=True,type=Path,help="New evidence directory (must not exist)")
    ap.add_argument("--blender",type=Path)
    ap.add_argument("--pre5",type=Path)
    ap.add_argument("--test17",type=Path)
    ap.add_argument("--test22",type=Path)
    ap.add_argument("--threads",type=int,default=2)
    ap.add_argument("--jobs",type=int,default=1,help="Independent native geometry process count; timing and GUI remain isolated")
    ap.add_argument("--timeout",type=int,default=1800,help="Per-native-case timeout seconds")
    ap.add_argument("--xvfb",action="store_true",help="Use local Xvfb for GUI trials on Linux (never install it)")
    args=ap.parse_args()
    if min(args.threads,args.timeout,args.jobs)<1:ap.error("threads/timeout/jobs must be positive")
    raise SystemExit(run(args))
if __name__=="__main__": main()
