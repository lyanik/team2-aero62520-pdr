# CWK4 – Preliminary Design Review

**Mechanical pack updated (8 Dec):** `CADRenderings_v03.pdf` (8 pages), `TechnicalDrawings_v03.pdf` (16 sheets: under-table camera bracket v05, rear deck v06, bank saddle, **converter bracket v01** for the arm's Mean Well DDR-60G-12, stack carrier released 9 Dec, two assembly sheets) and `MechanicalDesignOptioneering_v03.pdf` (10 pages) replace v02 (3 Dec review); the Design Review Index lists the v03 names (Index Change Log updated). Working companions (not separate submission items): [cable-routing sheets CR-01 Rev C](../../docs/design/mechanical/cable_routing/README.md), [assembly checks](../../docs/design/mechanical/assembly_checks.md).

**Due:** 18 Dec 2026, 14:01 (Canvas, one submission for the team; marks scaled by Peer Review 2).
Brief: [`Preliminary Design Review Coursework v2.0.pdf`](../briefs/Preliminary%20Design%20Review%20Coursework%20v2.0.pdf).

**File names:** `YYYY_MM_DD_Team2_CWKDesign_DocumentType_vNN.ext` (CourseworkID is `CWKDesign`,
not `CWK4`; −5 % per file that doesn't follow it). Working files below use the due date, `2026_12_18`.

**The index is everything:** any document not listed in the Design Review Index is not marked,
and a missing index costs −15 %. If a file name or version changes, update the index (and its
Index Change Log tab).

## Parts

Owners as agreed by the team (18 Nov). **Team deadline: everyone's part done by 1 Dec**, leaving
time to review and assemble before submission. Exceptions: the preliminary evidence, index and AI
statement depend on the other documents, so they are finished after 1 Dec.

| Part | Owner | Weight | Document(s) | Format | Status |
|---|---|---|---|---|---|
| Index | Bowen | −15 % if missing | `DesignReviewIndex_v02.xlsx` | `.xlsx` | **Updated 16 Dec:** every entry matches the latest file in this folder |
| System Design | Bowen, with Tobi | 15 % | `SystemBlockDiagram_v02.pdf` (10 %), `BillOfMaterials_v06.xlsx` (5 %) | PDF; `.xlsx` | **Both done** (block diagram added 14 Dec) |
| Mechanical Design | Leyla | 15 % | `CADRenderings_v03.pdf` (2.5 %), `TechnicalDrawings_v03.pdf` (2.5 %), `MechanicalDesignOptioneering_v03.pdf` (10 %) | PDF; optioneering max 10 pages | ✅ **Done — reissued 8 Dec; agreed by the team 14 Dec** (v03: 8 A3 render/routing pages, 16 A3 drawing sheets, 10-page optioneering; the 12 V converter changed to a Mean Well DDR-60G-12 on a printed bracket in the table's front-right corner because the RSD-60G-12 didn't fit). Stack carrier released 9 Dec (Jetson holes from NVIDIA's P3768 board layout). Regenerate with `scripts/render_cad.py`, `draw_parts.py`, `build_optioneering.py` |
| Electrical Design | Lewis | 10 % | `ElectricalBlockDiagram_v02.pdf` (5 %, power **and** comms), `ElectricalDesignOptioneering_v02.pdf` (5 %, must include the power budget) | PDF; optioneering max 10 pages | **Done** (v02; rover battery corrected to 64 Wh, 16 Dec) |
| Software Design | Mila | 10 % | `SoftwareArchitectureDiagram_v01.pdf` (5 %, show NUC vs RPi), `SoftwareDesignOptioneering_v01.pdf` (5 %, must link the Git repo) | PDF; optioneering max 5 pages | ✅ **Done (16 Dec):** header set to Issued for PDR, diagram renamed, measured rover command timeout added |
| Sustainability | Mila | 5 % | `SustainabilityChecklist_v03.xlsx` | `.xlsx` | **Done** (15 Dec) |
| Updated Design Requirements | Leyla | 20 % | `DRSpreadsheet_v02.xlsx`: Change Log tab (10 %), Preliminary Evidence in the Verification Matrix (10 %) | `.xlsx` | ✅ **Up to date 16 Dec**: Preliminary Evidence for all 42 requirements, every cited file matches this folder; change log CL-020–061, including the CWK3 feedback (CL-031–045), the converter change (CL-046–047) and the corrections after Mila's software review (CL-053–055) and the new temperature requirement RQ7.5 (CL-058) and the Lab 12 results (CL-059–061). Edit the `.xlsx` directly: `scripts/update_dr_spreadsheet.py` would rebuild it from CWK3 and lose these changes |
| Project Plan | Yishan | 20 % (the brief's summary says 25 %) | `WorkPackageStructure_v04.pdf` (5 %), `GanttChart_v05.pdf` (5 %), `ResourceAllocationAndRoles_v04.pdf` (5 % + 5 %, one PDF, max 2 pages), `WorkplaceCharter_v06.pdf` (5 %, with change log) | PDF | ✅ **Done (15 Dec):** WPS v04, Gantt v05, Resource Allocation and Roles v04, Workplace Charter v06 (WP3 lead corrected to Leyla, 15 Dec). |
| AI Usage Statement | Yishan | −25 % if missing or inaccurate | `AIUsageStatement_v02.docx` → export to `AIUsageStatement_v02.pdf` | university template | **Being filled in (14 Dec):** each member adds their own AI use in their section of the docx (Leyla, Bowen and Lewis done; Mila, Yishan and Tobi to add theirs); Yishan checks it's complete, then exports to PDF |


Every optioneering document: A4, 11 pt sans-serif (e.g. Arial), single spacing, 2.54 cm margins,
PDF. Diagrams can be any size but must be readable at 100 % zoom on the provided laptop.

The brief's weights add up to 95 % if Project Plan is 20 % (its five parts are 5 % each) and 100 %
if it is 25 % — worth asking which is right.

## What already exists in the repo

| PDR document | Start from |
|---|---|
| System block diagram | [`system_architecture.md`](../../docs/design/software/system_architecture.md), [`wiring_diagram.svg`](../../hardware/electronics/wiring_diagram.svg) |
| BoM | Working file here (requirement IDs from CWK3) |
| CAD renderings, technical drawings | [`hardware/CAD/`](../../hardware/CAD/README.md): [`arm_table/`](../../hardware/CAD/arm_table/README.md) (acrylic arm table, lidar base plate, under-table camera bracket and cradle, bank saddle), [`rear_deck/`](../../hardware/CAD/rear_deck/README.md), [`basket/`](../../hardware/CAD/basket/README.md), [`cable_clips/`](../../hardware/CAD/cable_clips/README.md), tolerance coupon. Renderings and drawings are generated by `scripts/render_cad.py` and `scripts/draw_parts.py` |
| Mechanical optioneering | [`robot_layout.md`](../../docs/design/mechanical/robot_layout.md) (layout and alternatives), [`printed_parts.md`](../../docs/design/mechanical/printed_parts.md), [`decision_log.md`](../../docs/decisions/decision_log.md) (lidar position, one block per trip vs basket, arm mount, printed parts), [`scripts/arm_reach_estimate.py`](../../scripts/arm_reach_estimate.py) |
| Electrical block diagram and optioneering | [`hardware/electronics/README.md`](../../hardware/electronics/README.md) (data links, Stage A/B power, options incl. PowerBox, wiring rules, e-stop), power budget in [`robot_layout.md` §4](../../docs/design/mechanical/robot_layout.md#4-power). Battery, converter and NUC figures still `[VERIFY]` |
| Software architecture and optioneering | [`ros2_system_design.md`](../../docs/design/software/ros2_system_design.md) (what runs where §2, graph §3, decisions D1–D16), [`ros2_graph.png`](../../docs/design/software/ros2_graph.png), integration decisions in the decision log. Repo link: https://github.com/lyanik/team2-aero62520 |
| Preliminary evidence | The documents above, plus lab logs in [`docs/meetings/lab_sessions/`](../../docs/meetings/lab_sessions/) and test results |
| Work packages, Gantt, roles | [GitHub Projects board](https://github.com/users/lyanik/projects/1) (has a Gantt view); lead areas in the [main README](../../README.md#team) |
| Workplace charter | [`CWK1_workplace_charter/`](../CWK1_workplace_charter/) v02 (6 Nov). It has **no change log yet**; see below |

## Updated Design Requirements spreadsheet

CWK3 was submitted on 13 Nov; feedback (73/100) came on 3 Dec and is logged as CL-031–045. How the spreadsheet was first made: copy the submitted
`2026_11_13_Team2_CWK3DRA_DRSpreadsheet_v06.xlsx` here as
`2026_12_18_Team2_CWKDesign_DRSpreadsheet_v02.xlsx`, then:

- Log every change from the CWK3 marking feedback, and every new addition on any tab, in the Change Log tab (guidance is in the spreadsheet).
- Fill **Preliminary Evidence** in the Verification Matrix: a short description and the name of the portfolio document where the evidence is. Leave Final Evidence, Status and Result empty.

## Workplace charter change log so far

The PDR needs a charter with a change log. Changes from v01 (16 Oct) to v02 (6 Nov), from
comparing the two files:

| Section | Change |
|---|---|
| Header | Version V01, 16/10/2026 → V02, 06/11/2026 |
| Statement of purpose | Review timing: was "each Thursday retrospective and after coursework feedback"; now "next team meeting after coursework feedback and at each Peer Review, or sooner if a member asks" |
| Principles | "Keep feedback specific" → "give feedback that is constructive, specific and about the work" |
| Meetings | Times are for Semester 1 and re-agreed at the start of Semester 2; Thursday "review and retrospective" renamed "weekly review meeting" |
| Team rules | Absences can be reported on WhatsApp if Teams is down; voting rule spelled out (3 of 5 in favour, absent members can vote beforehand, abstentions don't count, area lead decides a tie and records why, with the flowchart's Decision-Making route for anyone who disagrees); the logbook is now the GitHub lab session log, with members sending progress to Leyla |
| Communication | WhatsApp also for urgent absences if Teams is unavailable |
| Conflict avoidance | Failures logged under Issues / blockers in the lab log, actions on the Projects board with an owner; the "parking lot" is the Risks / Problems section of the team meeting notes |

**Further changes introduced in v03 (subsequently agreed in v04):**

| Section | Change |
|---|---|
| Team | Tobi joined on 18 Nov (mechatronics background; SLAM and navigation with Yishan; CWK4 system design with Bowen and reviewing the mechanical design). The team is now six |
| Team rules | The former three-of-five rule was updated to four of six, with the area lead deciding when four votes are not reached (including a 3–3 split) |

The team agreed the updated charter on 14 Dec (v04), including the four-of-six voting rule. The final PDR submission version is `2026_12_18_Team2_CWKDesign_WorkplaceCharter_v05.pdf`, retaining the agreed rules and full change log.


Rendering setup and reference-model provenance: [`mycobot visual reference`](../../hardware/CAD/reference/mycobot_visual/README.md). Fetch the pinned meshes before running `scripts/render_cad.py`.
