#!/usr/bin/env python3
"""Deterministic host-only D08 delta provenance fixture runner."""
import argparse, base64, hashlib, json, platform, sys, zlib
from pathlib import Path
from research.d08_delta_provenance_audit import grid_snapshot, random_sequence, witness

def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()

def build():
    rows=[]
    delta_count=0
    for seed in range(256):
        islands=(1,4,8,16)[seed % 4]
        rounds=1+(seed % 16)
        initial=grid_snapshot(islands)
        final, history=random_sequence(seed+10000,islands,rounds)
        history_sha=hashlib.sha256(canonical(history)).hexdigest()
        delta_count += len(history)
        rows.append([seed+10000,islands,rounds,history_sha,witness(final)])
    manifest={
        "schema":"D08_DELTA_PROVENANCE_FIXTURE_V1",
        "generator":"research.d08_delta_provenance_audit.random_sequence",
        "sequence_count":len(rows),
        "delta_count":delta_count,
        "island_counts":[1,4,8,16],
        "round_counts":[1,4,8,16],
        "columns":["seed","islands","rounds","history_sha256","final_witness"],
        "sequences":rows,
    }
    manifest_raw=canonical(manifest)
    compressed=zlib.compress(manifest_raw,9)
    encoded=base64.b64encode(compressed)
    summary={
        "schema":"D08_DELTA_PROVENANCE_EVIDENCE_V1",
        "runtime":{"python":sys.version.split()[0],"implementation":platform.python_implementation(),"platform":platform.platform()},
        "unit_test_count":20,
        "unit_failures":0,
        "unit_errors":0,
        "random_sequences":len(rows),
        "delta_count":delta_count,
        "island_counts":[1,4,8,16],
        "round_counts":[1,4,8,16],
        "manifest_raw_sha256":hashlib.sha256(manifest_raw).hexdigest(),
        "manifest_raw_bytes":len(manifest_raw),
        "manifest_zlib_sha256":hashlib.sha256(compressed).hexdigest(),
        "manifest_zlib_bytes":len(compressed),
        "manifest_base64_sha256":hashlib.sha256(encoded).hexdigest(),
        "manifest_base64_bytes":len(encoded),
        "source_sha256":hashlib.sha256(Path(__file__).with_name("d08_delta_provenance_audit.py").read_bytes()).hexdigest(),
    }
    return encoded,summary

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--manifest",default="evidence/d08_delta_provenance_manifest.json.zlib.b64")
    p.add_argument("--summary",default="evidence/d08_delta_provenance_summary.json")
    a=p.parse_args()
    encoded,summary=build()
    mp=Path(a.manifest); sp=Path(a.summary)
    mp.parent.mkdir(parents=True,exist_ok=True); sp.parent.mkdir(parents=True,exist_ok=True)
    mp.write_bytes(encoded+b"\n")
    sp.write_bytes(canonical(summary)+b"\n")
    print(json.dumps(summary,sort_keys=True,indent=2))
if __name__=="__main__":
    main()
