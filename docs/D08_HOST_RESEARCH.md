# D08 host-only research checkpoint

Baseline: frozen Z-Bend 0.1.0, commit 367aacffa24b4267b82b87262c35d538a687687f; z_bend.py blob 1b972f313b8d2697274e28d194aad6d59c8f344c, SHA-256 6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5, 545888 bytes.

Two host-only investigations were added on impl/research-0.1.0-d08-f32-birth:

1. POINT/EDGE interval certificate. CPython 3.13.5; 13 unit tests, 10,000 EDGE fixtures, 120,000 POINT proximity fixtures, 31,500 adversarial point-segment fixtures. Interval checks: 30,000 EDGE, 120,000 POINT, 31,500 adversarial; zero enclosure misses. The cross-product interval certificate produced zero positive false EDGE labels but 1,022 false negatives against the exact-rational fixed-predecessor oracle. It is not output-equivalent and is not a product replacement.
2. FLOAT partition local-origin diagnostic. 20,000 line-plane fixtures. Plane-local X reduced plane residuals greater than EPS from 1,659 to 107 (1,552 repaired, zero regressions), but inverse translation changed 8,559/60,000 sampled original coordinates; full XYZ local origin changed 22,712/60,000. Translation alone is not lossless and still left 107 plane failures.

Combined host tests: 17/17 PASS; six Python files compiled. Detailed reports, source, tests, runners, manifests and evidence are in research/D08_HOST_RESEARCH_BUNDLE.tar.xz. Archive SHA-256: 50bd7441b24c2c922be396fee2b4e8ff471fdc776378916f6d474e8a5858f84a. Per-file SHA-256 values are in evidence/D08_HOST_RESEARCH_SHA256SUMS.txt.

Limitations: neither study is Blender 5.3.0 evidence; neither models actual Boolean output, Sample Nearest tie-breaking, the full POINT birth rule, arbitrary attribute propagation, or GUI layout. No performance benchmark was run. The required /workspace and official Blender 5.3.0 build 02f0899d78e3 were unavailable. No product source, main, tag, release asset, pre.5, TEST17, TEST20/22/23/24, 46 public inputs, R42 behavior, or workflow was modified. No release, merge, promote, PR, or Actions run occurred.

Next: after the exact Blender 5.3.0 binary is available, run the corrected 40-case frozen 0.1.0 geometry baseline, then instrument actual D08 predecessor indices, projection intermediates, birth IDs and seam/cleanup outputs before considering any candidate. Investigate provenance-selective restoration only if exact POINT/EDGE correspondence can be established.