"""Measure the public Result during angle edits, with geometry readback outside the timer."""
import argparse
from hashlib import sha256
import importlib.util
import json
import math
from pathlib import Path
from statistics import median
import sys
from time import perf_counter

import bpy

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tests"), str(ROOT)]
import blender_53_architecture as qa


def main(source, path):
    assert tuple(bpy.app.version) == (5, 3, 0), bpy.app.version
    bpy.ops.wm.read_factory_settings(use_empty=True)
    spec = importlib.util.spec_from_file_location("benchmark_generator", source)
    generator = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = generator
    spec.loader.exec_module(generator)
    meshes = {name: qa.source_mesh(qa.ASSETS / filename, setup)
              for name, (filename, setup) in qa.MODELS.items()}
    obj = bpy.data.objects.new("Edit timing", meshes["wall_3m"])
    bpy.context.scene.collection.objects.link(obj)
    mod, build = generator.generate(obj)
    if build["errors"]:
        raise RuntimeError(build["errors"])
    ids = json.loads(mod.node_group["Z_Bend_public_socket_ids"])

    def settings(**values):
        for key, value in values.items():
            getattr(mod.properties.inputs, ids[key]).value = value

    graph = bpy.context.evaluated_depsgraph_get()
    rows = []
    report = dict(build=bpy.app.build_hash.decode(), version=list(bpy.app.version),
                  generator_sha256=sha256(source.read_bytes()).hexdigest(),
                  build_seconds=build["elapsed_seconds"], threads=2, cases=rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    settings(axis="Z", manual=True, width=25., bias=0., length=(1.5, 2.25), segments=8)
    for name, mesh in meshes.items():
        src = qa.snapshot(mesh)
        obj.data = mesh
        for profile, setback in ((.5, (.5, .5)), (.35, (.4, .55))):
            settings(profile=profile, setback=setback)
            row = dict(asset=name, profile=profile, setback=setback, edits=[])
            rows.append(row)
            for degrees in (90, 70, 85, 100, 115, 100, 85, 70):
                settings(angle=math.radians(degrees))
                obj.update_tag()
                start = perf_counter()
                graph.update()
                elapsed = perf_counter() - start
                evaluated = obj.evaluated_get(graph)
                output = evaluated.to_mesh(preserve_all_data_layers=True, depsgraph=graph)
                try:
                    data = qa.snapshot(output)
                finally:
                    evaluated.to_mesh_clear()
                qa.payload_valid(src, data)
                # Undirected edges can change array order. snapshot canonicalizes them.
                if degrees != 90:
                    row["edits"].append(dict(angle=degrees, seconds=elapsed,
                                             vertices=len(data["vertices"]), faces=len(data["faces"])))
            row["median_seconds"] = median(e["seconds"] for e in row["edits"])
            path.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=ROOT / "z_bend.py")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    main(args.source.resolve(), args.out)
