# Local-only development pipeline (30.11.2026)

**Author decision:** no GitHub Actions, no hosted or self-hosted GitHub runners,
no paid services or automatic spending. Actions disabled in repository settings
and must remain disabled until explicit new authorization. Do not dispatch,
re-run or use Actions for release packaging. Historical workflows/evidence
remain as archive. All development commits use `[skip ci]` as a second guard.
GitHub remains source control and Releases hosting, not a compute provider.
This supersedes the historical CI and draft-packaging instructions in AGENTS.

## Approved reference and current work

- Published pre.5 (TEST16) and approved TEST17 source remain immutable.
- TEST20 was published as an explicitly authorized manual prerelease; author confirmed it is viable while identifying a Selective/Final Position defect. TEST22 candidate is not yet cleared for manual QA.
- Source branches and release rules remain unchanged; do not merge/publish
  without explicit acceptance. No changes to geometry algorithms for this
  infrastructure migration.
- Local implementation is in `impl/test20-symmetry`.
  New optimization branches inherit its tools. Do not run TEST20 tests against
  an older checkout and claim that the newer version passed.

## One command, standard-library Python, Windows/Linux

Run in the checkout of the exact candidate. No network, package install,
cloud runtime, GitHub Actions or GitHub authentication required by the runner.
The current target for native checks and comparative timing is explicitly
Blender **5.3.0 build 02f0899d78e3**; the executable must already be available.
The two baseline scripts (pre.5 and TEST17) are read offline from pinned local
git commits, or supplied by `--pre5 PATH --test17 PATH`; SHA-256 must match.

1. Fast host checks after small code changes, no Blender:

   `python tools/run_local_pipeline.py --mode host --out evidence/local-host-001`

2. Native smoke (strict executable verification, targeted native A/B, original
   island isolation), then stop on failure:

   `python tools/run_local_pipeline.py --mode smoke --blender "C:/Blender53/blender.exe" --out evidence/local-smoke-001`

3. Full gate on the same tested source before requesting author QA:

   `python tools/run_local_pipeline.py --mode full --blender "C:/Blender53/blender.exe" --out evidence/local-full-001`

   On Linux, pass the path to the installed 5.3 executable. Use `--xvfb`
   only if local Xvfb is already installed; otherwise use a graphical desktop.
   A GUI test failure is a failure, not a PASS/SKIP bypass. Full gate runs
   ordinary and narrow layout. Default 2 threads, 1800 seconds per command;
   override explicitly for a slower local machine. Timing is paired on the
   same machine, thread count and fixture, so don't compare raw timings
   taken on different CPUs or Blender builds.

   Scope is all planned TEST20 gate suites: native symmetry/isolated islands,
   all 57 generator checks (3 shards), 132 whole-root cases against each
   of pre.5 and TEST17, cleanup/peel/cutters/end-weld, editing, support warning
   regression, architecture, anchors, final positioning, independent Selective stack (10 cases), layout and
   paired dirty evaluation for 6/8/12 segments and OFF/Beauty/Symmetric/
   Alternate on window, support-dissolve and 4-island fixtures. Historical
   non-strict end-weld stress observations remain explicitly diagnostic;
   exact required cases must pass.

Each invocation requires a fresh evidence folder; successive invocations
cannot reuse a previous PASS. The runner records input SHA-256 (source, tests,
fixtures), exact runtime identity, each step's log, elapsed time, JSON report,
report checksum, and final `pipeline.json`. Host and smoke never authorize
manual QA. Missing runtime, missing report, changed inputs, failures or
timeouts leave the gate closed. Full local PASS is not author acceptance and
not permission to publish. Keep the compact JSON/native logs; commit reports
only as needed. Do not upload large caches or duplicate binaries.

## Local draft packaging, no GitHub Actions

After a successful full native gate, with the tested files committed to git:

`python tools/prepare_local_draft.py --evidence evidence/local-full-001 --commit FULL_SHA --out dist/test-draft-001`

It verifies the entire input manifest against the local commit, all full gate
reports and source SHA, then prepares the exact standalone `z_bend.py`,
SHA256SUMS, pipeline report and release notes. No network call, no automatic
release, no modification of old assets. Use GitHub Releases UI (or authorized
local `gh release create --draft ... --target FULL_SHA`) to upload the asset
directly; verify the draft, target commit and file. Do not use workflow
`build-test-draft.yml` or touch its configuration to package. If no authenticated
release upload route is available, preserve the local bundle and state the
blocker; never substitute a published release or use Actions. Final publication
still requires author approval.

## Local headless and parallel geometry checks

The Linux shell does not have a usable display. In this case run
`--mode headless` for the same native geometry suites and paired timing
without the two GUI layout checks. This records `headless_native_pass`, not
`manual_qa_ready`; the packager still requires full mode. On a graphical
machine use full mode. No silent PASS for an omitted GUI test.

Optional `--jobs 3 --threads 2` executes independent geometry suites in
three separate Blender processes (six evaluation threads). Keep the run
alone for timing; once geometry processes exit, performance and GUI steps
run sequentially. Host tests cover stable evidence order and rejection of
headless packaging. A failure does not authorize packaging.

## Current environment status (local Blender provided by author)

Author supplied `blender-5.3.0-linux-x64.tar(1).xz`, SHA-256
`dacb8264197a3f7fda6001285a5a506fc97ee943881261c2c3bd63c882f22e05`.
Extract into a transient local runtime directory, never commit/re-upload the
binary. Executable verified as **Blender 5.3.0 build 02f0899d78e3**.

Prior TEST20 source `d551593beca40e5e64f5fef38ef33e63025165ce`,
SHA-256 `5be482f793e89a7ff209a5607d81f8d32fe07d76d84d142a986dd7f5d88bc247`:
11 native symmetry cases, 8 island isolation cases, all 57 generator cases,
all 10 independent native geometry suites and 17 focused root A/B cases passed.
Full-window 12/12 paired times were provisional (concurrent test jobs):
2.93–3.82× ordinary Symmetric; 3.05–3.61× Alternate. The extended regression
showed identical meshes but extra exact-name removal warnings in five
all-planar Beauty cases. No manual gate was granted.

Current corrected TEST20 source `515a517aa9024e6762baf1db1af95086a24c64d1`,
SHA-256 `b2b187700cd044cfed8bee4abb6b38256c077be2e0217c31ef773c22c2d42c91`:
one reserved-prefix wildcard replaces four exact-name attribute removal nodes.
13/13 native symmetry checks (now including empty and loose-only input),
8/8 island checks and 10/10 focused root cases passed, including all five
previous warning mismatches. All 35 host tests passed after pipeline fixes.
Run the full headless or full graphical gate against this exact source;
prior source reports are evidence of development, not current release PASS.

Evidence: [native progress](diagnostics/test20-local-native-progress.json),
[window timing](diagnostics/test20-local-window-timing.json),
[warning correction](diagnostics/test20-quad-cleanup-warning-recheck.json).
Linux X server cannot create the required local Unix socket. Both GUI layout
checks remain blocked; do not waive them without author authorization.
No Actions or paid compute used.


## TEST22 targeted geometry gate
`python tools/run_local_pipeline.py --mode geometry --blender "C:/Blender53/blender.exe" --out evidence/local-geometry-001` runs every native geometry suite, including the independent Selective stack; skips GUI and performance explicitly. `geometry_native_pass` is not `manual_qa_ready`. Only mode `full` authorizes preparation for manual QA. All steps remain mandatory for the full gate. [TEST22](TEST22_SELECTIVE_POSITION.md).
