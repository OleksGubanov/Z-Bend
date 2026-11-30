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
- TEST20 is an experimental D11 optimization, NOT ready for manual QA.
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
   regression, architecture, anchors, final positioning, layout and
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

## Current environment status

Host pipeline: 33/33 Python unit tests passed, syntax PASS. Wrong runtime
(Blender 4.3.2) correctly rejected before any native fixture. No compatible
5.3.0 executable is currently available locally; native pipeline and packaging
remain blocked. No native performance claim. We need access to the approved
5.3.0 build locally (e.g. author's matching portable distribution/working
environment) before running native tests. Do not change supported version or
use cloud computation to bypass the limits.
