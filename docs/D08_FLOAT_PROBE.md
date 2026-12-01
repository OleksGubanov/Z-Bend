# D08 FLOAT/DOT/FMA native probe

This isolated bundle prepares an observational Blender Geometry Nodes probe for the exact DOT_PRODUCT and on_ancestor chain in frozen 0.1.0. It does not modify z_bend.py or certify the product.

The probe mirrors SUBTRACT, DOT_PRODUCT, DIVIDE, MAXIMUM, MINIMUM, SCALE, ADD, DISTANCE and LESS_EQUAL(EPS_MERGE). It compares native DOT_PRODUCT against six left-associated, six right-associated and six one-rounded-MUL/two-MULTIPLY_ADD node traces. It records input bit readback, midpoint rounding, span2/projected values, the full point and midpoint classifier chain, and an exact Fraction segment-distance oracle.

Only Blender 5.3.0 build 02f0899d78e3 is accepted. The script checks bpy.app.version, bpy.app.build_hash and the local z_bend.py SHA-256 (6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5; 545888 bytes) before creating geometry. Wrong runtime or source produces BLOCKED_* output. No other Blender version is a substitute.

Run from the root of the exact 0.1.0 checkout:

    blender -b --factory-startup --disable-autoexec --threads 1 --python-exit-code 17 --python docs/diagnostics/d08_float_probe_blender.py -- --out evidence/d08_float_probe_native.json --count 512 --seed 2026120111

The deterministic fixture manifest contains 512 rows, including cancellation, subnormal inputs/products, overflow cancellation, mixed scales, near-EPS, degenerate and broad-exponent cases. Fixture digest: 67ae47fb036b79110f0610440cf44070d9a97aa8355d578c74eb0b1826b1fed4.

A successful native run is OBSERVED, never PASS. native_pass and manual_qa_ready remain false. A matching arithmetic model is only bitwise agreement on this fixture set; it does not prove compiler instructions, FMA contraction, denormal mode or universal operation order. ShaderNodeMath MULTIPLY_ADD is a node-level observation, not CPU disassembly. A subnormal zero is only a possible FTZ/DAZ symptom if input attribute bits survived storage.

Host-only result: CPython 3.13.5; 13/13 unit tests, 4/4 py_compile files, 512 fixture-oracle rows, 1024 exact segment checks and 497975 finite binary32 bit roundtrips passed. Exact Blender 5.3.0 was unavailable; native probe NOT RUN. These host checks do not execute bpy or Geometry Nodes.

The complete executable package is supplied as a separate local attachment named ZBend_D08_FLOAT_PROBE_2026-12-01.tar.xz (14132 bytes; SHA-256 b5bc7aab700b83dc4edda8aa96477513098b311a82c52f6f1d5cd41927dda556). The GitHub branch stores this runbook, fixture manifest, host evidence, checksum list and handoff; the binary archive itself is not a GitHub branch file in this checkpoint.
