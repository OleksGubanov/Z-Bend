"""Prepare verified release assets locally. Never creates/publishes a release or invokes Actions."""
from __future__ import annotations
import argparse
import shutil
import subprocess
from pathlib import Path
from run_local_pipeline import ROOT, FULL_STEPS, BUILD, digest, inputs_manifest, load_json, write_json, verify_report

def verify_evidence(evidence):
    report=load_json(evidence/"pipeline.json")
    steps=report.get("steps",[])
    if report.get("mode")!="full" or report.get("manual_qa_ready") is not True or tuple(s["name"] for s in steps)!=FULL_STEPS or any(s.get("status")!="PASS" for s in steps):
        raise ValueError("Full current native gate required; host/smoke and partial results cannot be packaged")
    if inputs_manifest()!=report.get("input_sha256") or digest(ROOT/"z_bend.py")!=report.get("source_sha256"):
        raise ValueError("Source, test or fixture changed after the run")
    if steps[2].get("details",{}).get("build")!=BUILD:raise ValueError("Incorrect build")
    for step in steps:
        if step["name"] in ("host","syntax","runtime") or step["name"].startswith("reference_"):continue
        d=step["details"]; p=(evidence/d["report"]).resolve()
        if not p.is_relative_to(evidence.resolve()) or digest(p)!=d["sha256"]:raise ValueError("Missing or altered evidence: "+step["name"])
        verify_report(step["name"],p,report["source_sha256"])
    return report

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--evidence",type=Path,required=True)
    ap.add_argument("--out",type=Path,required=True)
    ap.add_argument("--commit",required=True,help="Exact existing git commit (local object)")
    a=ap.parse_args()
    if len(a.commit)!=40 or any(c not in "0123456789abcdef" for c in a.commit):ap.error("Enter full commit SHA")
    r=verify_evidence(a.evidence.resolve())
    # Ensure the tested state, including tests and fixtures, is actually committed.
    for name,sha in r["input_sha256"].items():
        raw=subprocess.run(["git","show",a.commit+":"+name],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True,timeout=30).stdout
        import hashlib
        if hashlib.sha256(raw).hexdigest()!=sha:raise ValueError("Commit differs from tested file: "+name)
    dest=a.out.resolve();dest.mkdir(parents=True,exist_ok=False)
    shutil.copy2(ROOT/"z_bend.py",dest/"z_bend.py")
    (dest/"SHA256SUMS").write_text(r["source_sha256"]+"  z_bend.py\n",encoding="ascii")
    shutil.copy2(a.evidence/"pipeline.json",dest/"pipeline.json")
    (dest/"RELEASE_NOTES.md").write_text(f"# Local test draft\n\nSource: {a.commit}\n\nBlender 5.3.0 build {BUILD}. Full local gate passed. Manual author QA and publication are separate.\n\nSHA-256: `{r['source_sha256']}`\n",encoding="utf-8")
    write_json(dest/"draft.json",{"source_commit":a.commit,"source_sha256":r["source_sha256"],"draft_only":True,"published":False,"manual_author_acceptance":False})
    print("Prepared local assets only:",dest)
if __name__=="__main__":main()
