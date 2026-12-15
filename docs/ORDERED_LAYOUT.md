# Ordered layout and flat Z-Bend architecture
15 December 2026 — branch `оптимизация`; experimental development, not a release.

## Author decisions
Immutable geometry reference: dev.3 a905543f621d6bebc172074f455f963f6f7df28e. dev.4/5 are references for independently verified improvements, not permission to alter behavior. Current branch still contains dev.5. Python only generates editable Geometry Nodes. Maximum four trees including ROOT (three calls), tools are leaves. Semantic Frames and Repeat Zones do not count as nesting. No Actions, no main changes, no release.

## ROOT component diagram
```mermaid
flowchart LR
 I[Input] --> S[Selective]
 S --> P[Prepare Mesh and Bounds]
 I --> R[Display Request]
 P --> G[Build Guide]
 G --> M[Straight Margins]
 M --> L[Map Length]
 L --> T[Thickness Sections]
 T --> U[Resolve Supports]
 U --> C[Build Cut Plan]
 C --> J[Process Islands]
 P --> J
 R -.-> J
 J --> D[Triangulate]
 D --> E[Restore Selected]
 E --> F[Final Position]
 G --> A[Resolve Anchor]
 A --> F
 F --> O[Preview and Output]
 S -->|Bypass| O
 I -->|Raw original| O
 P -->|Design bounds and Prepared| O
 M -->|Bent Guide| O
 C -->|Flat Guide| O
 J -->|Sliced and Cutters| O
 R --> O
 O --> Z[Output]
```
Conceptual dependencies; preserve actual ports and guards. Selective splits FACE surface, optional Realize, loose/nonmesh bypass and all-false semantics. Only Selective is output-only. Anchor uses initial pre-margins guide. Show Bounds is viewport-only highest-priority override: raw incoming geometry plus one design bounds wire; ignores Only Selective, no effective bounds, Custom available without selected faces, undefined Auto returns raw and existing warning. Render uses ordinary preview; disable Show Bounds before Apply. Gate costly stages and diagnostics for early preview/bounds.
```mermaid
flowchart LR
 D[Display Request] --> S[Select candidate and validity]
 S --> R[Restore non-result only]
 R --> M[Guide markers only]
 M --> A[Anchor Bent Guide only]
 A --> J[Join bypass unless Only Selective]
 J --> F[Invalid: exact raw input]
 F --> B[Bounds override]
 B --> O[Output]
```
Result already restored and positioned; preserve all-false, invalid and warning precedence. Guide markers are faceless Ico Sphere instances.

## Flattening
L1 ROOT -> L2 components -> L3 algorithms -> L4 tools. Promote supports and cut planning to ROOT. Preserve original island transaction (slice, deform, planar supports, complete pre-planar checkpoint); remove wrapper-only dispatch groups, not Repeat semantics. Dissolve One Point at L3 -> Check UV Linearity at L4. Triangulation: reflection, n-gon candidates, quad plan, alternate strip plan, native emission and certification; Beauty/disabled bypass planning. Guide: regular and exact special cases, profile solver, station reduction. Mapping: automatic, manual unsnapped, fit snap, exterior snap. Thickness: main/offset/uniform sections, four boundaries, comparisons, augmented stations, exact endpoint blends.
Candidate reusable tools (static textual sites, not actual GN instance counts): Has Flag 24, Vector Scale Add 17, Safe Positive Denominator 13, Finite check 11, Project Difference 10, Conditional Validity 10, Normalize Offset 10, Distance Within Tolerance 7, Scalar Scale Add 7, Add If 7, Parity 7, Abs Difference 6+, Closed Interval 28, Open Interval 14, Select Exact Value 8, Last Point Index 6, Select Matching Integer 6. Confirm actual signatures and counts on dev.3-derived graph. Separate strict/inclusive and int/float, retain exact operation order; don't wrap single native nodes. Shared sampler, boundary compare and exact blend from dev.4/5 are references.
```mermaid
flowchart LR
 A[Post-support mesh] --> B[Reflection]
 B --> C[N-gon candidates]
 C --> D[Quad plan]
 D --> E[Alternate plan]
 E --> F[Native triangles]
 F --> G[Certify or retain complete bend]
```

## Layout references
[Node Arrange](https://github.com/Leonardo-Pike-Excell/node-arrange): Sugiyama ranking, barycenter ordering, dummy nodes, merge_edges by source socket, multi-input order restoration. Internal ctypes socket positions are ABI-sensitive. [Node Orthogonalizer](https://github.com/Andy294753951/node-orthogonalizer-blender): estimated sockets, H-V-H routing; per-link approach alone lacks global ordering and shared trunks. [Square Noodles](https://github.com/mkaic/square-noodles), [ELK](https://github.com/eclipse-elk/elk), [libavoid](https://github.com/mjwybrow/adaptagrams) are design references. No third-party code copied. Z Socket Alignment v0.7.3 reference: relative metrics cache, visible socket signatures and frame offsets; validate in actual 5.3 editor. Keep existing Graph.routes as logical authority, retain useful column layout. No separate universal addon.

## Routing primitives and author correction
Preserve bundle order before compactness. For downward H-V-H shifts, upper outside net turns furthest right, lower inside net turns first. Mirror for upward, rotate for other orientations. Never braid merely to reuse tracks. When endpoint order changes, separate the ordered turn from a dedicated permutation zone.

| Primitive | Contract | Status |
|---|---|---|
| STRAIGHT_H | horizontal ordered lanes | prototype |
| STRAIGHT_V | rotated straight | planned |
| TURN | ordered H-V-H offset, zero crossings | prototype |
| ELBOW | 90-degree bundle turn, inner/outer preserved | planned |
| CROSS | simple turn and outside detour; explicit adjacent swaps, interior H/V crossings only | prototype |
| BRANCH | directed same-source stem and taps, or farther-first separate turns | free common-column prototype |
| PORT | grid anchor and short actual socket adapter | planned |
| OBSTACLE | node rectangle plus margin | planned |

![Ordered offset and crossing zone](images/ordered_channels.svg)

For distinct fixed port rows in a free two-sided channel, closed overlapping vertical intervals impose precedence: lower-before-upper X for downward, mirrored for upward. Width follows longest precedence chain in the restricted H-V-H model, not simply peak overlap. Example green [0,6], blue [2,8], orange [4,12], purple [10,14]: peak overlap 3 but precedence chain 4; 4 lanes give zero crossings. If purple starts at 13 it can reuse orange's lane, yielding 3 lanes. Lane pitch S, edge margin M: W=2M+(N-1)S. Prototype integer grid uses unit margin. If order changes, normalize rows, swap inverted adjacent pairs in dedicated CROSS blocks, then apply ordered output offsets. Disjoint swaps share a block. Crossings equal inversion count for the isolated channel. No foreign corner/junction touch or collinear overlap. Not a global optimality claim.

### Author correction — Cross and Branch (15 December)

For CROSS, route a simple H-V-H turn first. Treat this route and its protected corners as constraints on the other line. Prefer a U-shaped outside detour instead of two opposing steps through the middle. For normalized adjacent rows lo and hi=lo+4, use B: (0,hi) → (2,hi) → (2,lo) → (4,lo); A: (0,lo) → (1,lo) → (1,lo-2) → (3,lo-2) → (3,hi) → (4,hi). There is exactly one proper interior crossing at (3,lo), with no junction. This uses reserved exterior clearance. The free-zone kernel now realizes this shape; arbitrary obstacle-aware contour selection, mirrored detours when blocked and general placement remain future integration work. This replaces the former inside staircase; it is a readability correction, not a claim of fewer bends or smaller area.

For same-source BRANCH, order downward separate bends from deepest to shallowest along X; mirror for upward. A lower branch turns earlier, a higher branch later. Prefer a shared vertical stem where the consumers share a clear column, with explicit taps and no duplicate collinear edges. When the stem cannot be shared, choose the ordered separate pattern. The isolated branch kernel supports both forms, distinct integer target rows on a common right boundary. It emits per-target paths and deduplicated directed edges split at all junctions. The validator checks endpoints, orthogonality, single parents, no overlapping edges or unsplit intersections. Distinct scopes, arbitrary obstacles, equal-row multi-input occurrences and global occupancy are not implemented here.

![Cross and branch primitives](images/cross_branch_primitives.svg)

## Global model
```mermaid
flowchart TD
 L[Logical graph and stable socket IDs] --> M[Cached metrics and port anchors]
 M --> P[Semantic blocks and grid columns]
 P --> N[Order nets at channel boundaries]
 N --> Z[Choose primitives and allocate tracks]
 Z --> T[Route shared trunks and branches]
 T --> C[Compact unused rows and columns]
 C --> V[Validate occupancy and logical connectivity]
 V --> B[Realize Blender reroutes]
```
Sparse H/V interval occupancy separately, protected corners/junctions, rectangles and frame/Repeat scope. Foreign perpendicular interior crossings allowed; minimize unnecessary ones, group them in crossing zones. Fan-out grouped by exact source socket and scope; directed tree, one parent per reroute, tap existing segment; never merge different nets. Preserve duplicate source-to-multi-input occurrences and order. Port anchors selective, not every socket. Cache relative metrics by signature, absolute frame offsets, conservative body estimates before draw; verify actual dimensions in 5.3. Noodle curvature remains user preference. Capacity before placement; compact only if constraints hold. Bounded repack then explicit diagnostic, keep valid logical graph. Initial pitch/margin/stub 20/20/30 unvalidated. Priorities: logical equivalence, zero body collisions and foreign overlap/touch, order, minimize crossings, area, trunk reuse, bends and length.
Logical validator follows reroute chains, preserves ordered multi-input multiset, frame/Repeat scope, field and Bundle types, anonymous attributes and 51 public socket IDs. Direct dev.3 A/B checks geometry and warnings. Native gate Blender 5.3.0 build 02f0899d78e3 before handoff.

## First checkpoint
`tools/layout/ordered_channels.py` implements isolated two-sided free-channel kernel, no bpy. Run `cd tools/layout && python -m unittest -v test_ordered_channels.py`. Local CPython: 7 tests PASS, 873 exhaustive permutations of 1–6 nets, 250 seeded irregular cases of 2–15 nets, author example, mirrored shift, track reuse and invalid inputs. Checks endpoints, orthogonality, foreign overlap/touch, crossing count equals inversion count, deterministic paths. No native Blender test or global fan-out/obstacle routing yet. Next: grid occupancy and trunk branch implementation, ROOT and complex group tests, native integration and direct A/B. z_bend.py unchanged. Direct git DNS unavailable; connector used for commit.

## Second checkpoint — corrected primitives
Local CPython: 12/12 tests PASS, including existing 873 exhaustive permutations, 250 irregular channel cases, exact outside detour coordinates, two branch fixtures and 250 random fan-out layouts checked in both shared and separate modes (500 cases). Deterministic results under reversed target insertion order. Source and tests uploaded as the exact locally tested Git blobs aa76a3c2761f3013b1f0b4ba8fbb267fdb30b353 and 892a134feb13c2d43d5e316b1c384bf4cd1442d2. No Blender run; no claim of global routing or finished modifier. Next integrate sparse occupancy, safe contour choice and shared trunk taps into real generated trees. z_bend.py, main and releases remain unchanged. No Actions.

## Third checkpoint — real generator
[dev.6 ROOT extraction and native targeted A/B](FLAT_ROOT_DEV6.md) implements the first UML-driven changes in the standalone generator, with 115/115 geometry + warning multiset matches against exact dev.3. Maximum depth remains eight trees including ROOT; layout routing not integrated. Manual backbone, automatic local channels; reject excessively wide global layer permutation prototype. Full gate closed.

## Fourth checkpoint — dev.7
[Anchor and island dispatch](FLAT_ROOT_DEV7.md): exact dev.3 native targeted A/B 115/115 geometry and warning multiset matches; maximum tree levels including ROOT reduced to seven. Raw Geometry input no longer duplicated at ROOT. Bounds and resolved anchor explicit. Compact global routing failed to complete; native local layered probes had excessive reroutes. Both rejected, not installed. Manual semantic backbone and bounded local channel routing remain the chosen approach. Full gate closed.

## 15.12.2026 — общий нормативный стандарт
[ZBEND_RULES.md](ZBEND_RULES.md) является актуальным обязательным сводом правил (ZBR-05–12); этот файл сохраняется как история проектирования и проб. Tool Library не создавать. Итерационные placement/routing budgets и responsive progress определены в ZBR-10/12. Никакой перенос экспериментального кода в DF3 без независимой реализации и проверки.
