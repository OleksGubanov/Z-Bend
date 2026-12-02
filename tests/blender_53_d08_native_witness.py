"""Blender 5.3 native runner for an isolated D08 probe object.

The probe object must expose the exact Boolean or post-cleanup stage as the
output of its final Geometry Nodes modifier. This runner never rewires nodes.
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from research.d08_blender53_native_witness import blender_main, WitnessError

try:
    raise SystemExit(blender_main())
except WitnessError as exc:
    print(f"D08_NATIVE_WITNESS_FAIL: {exc}", file=sys.stderr)
    raise SystemExit(17)
