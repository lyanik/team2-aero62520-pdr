"""Make the PDR's Design Requirements spreadsheet (v02) from the submitted CWK3 v06 (26 Nov).

WARNING (8 Dec): since 3 Dec the workbook has been edited directly (CWK3 feedback, CL-031 to CL-047).
Re-running this script would rebuild it from CWK3 v06 and LOSE those changes. Edit the .xlsx instead.

Run from the repo root: python3 scripts/update_dr_spreadsheet.py
In:  coursework/CWK3_design_requirements_analysis/2026_11_13_Team2_CWK3DRA_DRSpreadsheet_v06.xlsx
Out: coursework/CWK4_preliminary_design_review/2026_12_18_Team2_CWKDesign_DRSpreadsheet_v02.xlsx

Only two things change, as the brief asks: Preliminary Evidence in the Verification Matrix
(column E; Final Evidence, Status and Result stay empty) and new rows in the Change Log.
Requirement wording is untouched: the CWK3 marking feedback has not arrived yet, and its changes
will be logged when it does. Every existing cell, formula and format is kept.
"""
from copy import copy

import openpyxl

SRC = "coursework/CWK3_design_requirements_analysis/2026_11_13_Team2_CWK3DRA_DRSpreadsheet_v06.xlsx"
OUT = "coursework/CWK4_preliminary_design_review/2026_12_18_Team2_CWKDesign_DRSpreadsheet_v02.xlsx"

D = "2026_12_18_Team2_CWKDesign_"
SBD, BOM = D + "SystemBlockDiagram_v01", D + "BillOfMaterials_v02"
REN, TD, MECH = D + "CADRenderings_v03", D + "TechnicalDrawings_v03", D + "MechanicalDesignOptioneering_v03"
EBD, ELEC = D + "ElectricalBlockDiagram_v01", D + "ElectricalDesignOptioneering_v01"
SAD, SW = D + "SoftwareArchitectureDiagram_v01", D + "SoftwareDesignOptioneering_v01"
GANTT = D + "GanttChart_v01"

EVIDENCE = {
    "RQ1.1": f"Design: SLAM builds the map and Nav2 plans every long move, with the rover driven only through twist_mux; one mission state machine goes start → blocks → bins. See {SAD}; {SW}.",
    "RQ1.1.1": f"CAD: every added part stays inside the 449 mm wheel width (widest added part: the optional basket tray, 132 mm left of the centre line; the wheels stay the widest point). See {REN} (pages 1–3); {MECH} §6, §9.",
    "RQ1.2": f"Default: one block per trip, held in the gripper (failsafe). Optional basket: pockets with 20/25 mm walls on a pinned dovetail rail; drive test planned before it is used. See {MECH} §5; {TD} sheets 6–10.",
    "RQ2.1": f"Arm on a raised table, joint 1 on the plate's front edge; reach estimate ≈305 mm to a block on a 200 mm platform; MoveIt 2 plans the pick from the camera's block position. See {MECH} §2; {SW}.",
    "RQ2.1.1": f"Adaptive gripper opens 20–45 mm (all three cubes: 19.7, 20.0, 29.8 mm); grasp tests on 28 Oct and 10 Nov picked each cube. See {BOM}; {MECH} §5.",
    "RQ2.1.2": f"Reach estimate from the table (arm base 279 mm up): ≈295 mm at 150 mm, ≈305 mm at 200 mm, ≈310 mm at 250 mm surfaces. Reach test at 150/200/250 mm planned in Lab 10. See {MECH} §2, §9.",
    "RQ2.2": f"Bin colours found at the start (FIND_BINS state); each block is placed in the bin whose colour matches its detection. See {SAD}; {SW}.",
    "RQ2.2.1": f"The arm places the block from above the bin's 150 mm opening with the gripper pointing down (PLACE state; gripper checked first for a dropped block). See {SW}.",
    "RQ2.3": f"Failure handling in the mission manager: missed grasp retried up to 2 times, out-of-reach approach repeated once, then the block is skipped. See {SW}.",
    "RQ3.1": f"Search with the Leo Rover's own camera (block candidates) and close-up confirmation with the RealSense on a printed clamp in the middle of the arm table's front edge, 15° down at 274 mm (moved from the mast after the Lab 10 test, 2 Dec). See {SAD}; {SW}; {MECH} §4.",
    "RQ3.2": f"Colour detection calibrated on the team's reference cubes (scripts/calibrate_colour.py); image capture started with the final camera position (Lab 9). See {SW}.",
    "RQ3.2.2": f"Tracker rejects detections of the wrong size or shape, or seen only once; repeated failed picks mark a position as not a block. See {SW}.",
    "RQ3.3": f"FIND_BINS state at the start: the robot turns and locates the three bins by colour and size before searching. See {SAD}; {SW}.",
    "RQ3.4": f"Lidar low on the plate: scan plane at 246 mm crosses the wide part of cones and bins; pillars block ≈26° (filtered); RealSense depth covers what is below the scan. See {MECH} §2; {REN} page 3.",
    "RQ4.1": f"slam_toolbox builds the map live during the run from the lidar (no map loaded). See {SAD}; {SW}.",
    "RQ4.2": f"GO_TO_BIN state after each pick returns the block to the start area (bins kept in the map). See {SW}.",
    "RQ4.3": f"Nav2 plans around obstacles in the lidar + depth cost map; a blocked path is retried once from another side, then skipped. See {SW}.",
    "RQ4.3.1": f"Nav2 footprint padded around the robot's outline (from the CAD), forwards-only driving. See {SW}; {MECH} §2.",
    "RQ5.1": f"Operator panel calls one /aero/mission/start service; the robot starts stopped until released. See {SAD}; {SW}.",
    "RQ5.2": f"Mission manager runs every state on its own after the start command; the laptop only monitors. See {SW}.",
    "RQ5.3": f"One-block-per-trip mission with a time check (elapsed + return time) and an optional basket for one return trip; full-run timing planned in Semester 2. See {SW}; {GANTT}.",
    "RQ5.3.1": f"Time-up rule: when elapsed time plus the estimated return time reaches the limit, the robot places any block it carries, then finishes. See {SW}.",
    "RQ5.4": f"Laptop operator panel shows the mission state and has Start and E-stop buttons, over Wi-Fi; RViz2 for monitoring. See {SAD}; {SW}.",
    "RQ5.5": f"Final mission state published to the operator panel; run logger (ros2 bag) records every run for review. See {SW}.",
    "RQ5.6": f"One safety_supervisor publishes a latched /aero/estop that locks twist_mux and stops the arm; starts engaged; bench test passed 18 Nov (Lab 08). See {SW}; {ELEC}.",
    "RQ5.6.2": f"Physical e-stop is the rover's own power button (lecturer, Lab 10, 2 Dec): it cuts the drive at once, and the rover's Wi-Fi goes with it, so the safety_supervisor's 2 s lost-link timeout stops the arm (the NUC, Jetson and arm run on the one payload power bank). No extra part on the robot. See {SW}; {ELEC}.",
    "RQ5.8": f"INIT state self-check of drive, arm, lidar and cameras before the start; failure → STOPPED. See {SW}.",
    "RQ6.1": f"Screwed where load enters the rover/arm (10 × M5 base plate, 4 × M6 table, 4 × M4 arm); every module has an end stop and a locating feature; table stress ≈1.1 MPa (factor > 50). See {MECH} §3, §7; {TD}.",
    "RQ7.1": f"Payload on one USB-C power bank (99.75 Wh, Anker Prime 26K 300W) strapped on the arm table: NUC, Jetson, switch and (through a 20 → 12 V buck converter) the arm, ≈35–90 W, ≈1–2.4 h against the 25 min needed (decisions 2 and 3 Dec). The rover keeps its own battery for the drive. See {ELEC}; {EBD}; {BOM}.",
    "RQ7.2": f"Printed table-edge cable clips (5) and cable ties; the arm's Ethernet, the camera cable and the power bank's cables leave the table by the rear-right pillar and run along the deck's right edge; the arm's 12 V runs on the table top from the buck converter; nothing crosses the battery bay or the robot; USB strain relief at the sensors. See {MECH} §6; {TD} sheet 11.",
    "RQ8.2": f"Localisation watchdog: stale map→base TF (>1 s) or a jump of more than 0.3 m stops the robot. See {SW}.",
    "RQ8.3": f"Run logger on the NUC (ros2 bag record of /aero/*, /tf, /scan, /map) writes one file per run. See {SW}.",
    "RQ9.1": f"All sensors chosen and placed for the netted lab arena: lidar sees walls and obstacles, colours calibrated under lab lighting. See {MECH} §2; {SW}.",
    "RQ9.2": f"Arm moves planned with MoveIt 2 and the camera and its bracket, the power bank and the rear stack as collision objects; drive keeps clear of obstacles with a padded footprint that includes the camera, which sits ≈30 mm ahead of the front wheels at 255–290 mm above the floor; the bracket's lowest point is ≈250 mm, level with the top of the tallest 250 mm platform, so it could touch a platform edge if the robot drove into one. The padded footprint must keep the front clear of platforms; checked in the Lab 10 drive tests. See {SW}; {MECH} §4.",
    "RQ10.1": f"Starts stopped; e-stop chain; parts screwed or locked; cables strain-relieved; everything comes off for service without tools at the rear. See {MECH} §6–7; {SW}; {ELEC}.",
}

DATE = "2026-11-26"
LOG = [
    ("Whole workbook", "File name", "Modified",
     "Copied the submitted CWK3 workbook (2026_11_13_Team2_CWK3DRA_DRSpreadsheet_v06.xlsx) as "
     "2026_12_18_Team2_CWKDesign_DRSpreadsheet_v02.xlsx for the Preliminary Design Review. No requirement, "
     "assumption or constraint wording changed.",
     "PDR naming convention (CourseworkID CWKDesign). The CWK3 marking feedback has not been received yet; "
     "changes made because of it will be added as new rows when it arrives.",
     "PDR brief, Section 7; README for CWK4", "Implemented"),
    ("Verification Matrix", "RQ1.1–RQ10.1 (all 35 rows)", "Added",
     "Preliminary Evidence column filled for every requirement: a short description of how the design meets it "
     "and the name of the portfolio document that shows it. Final Evidence, Status and Result left empty.",
     "Shows the preliminary design against each requirement for the PDR; the Final Evidence will come from the "
     "tests in Semester 2.",
     "PDR brief, Section 7; Design Review Index", "Implemented"),
    ("Verification Matrix", "RQ1.1.1, RQ1.2, RQ2.1.2, RQ3.4, RQ5.6.2, RQ6.1, RQ7.2", "Added",
     "Mechanical evidence added: CAD renderings, technical drawings and mechanical optioneering (lidar low on the "
     "plate under a 10 mm acrylic arm table; printed camera mast and head; lift-off rear deck with the basket rail, "
     "NUC window and e-stop holder; calculations for scan clearance, blocked angles, table stress and mass).",
     "Links the mechanical design decisions of 11, 25 and 26 Nov to the requirements they serve.",
     "Decision log 11 Nov (layout), 25 Nov (camera mast), 26 Nov (rear deck); MechanicalDesignOptioneering_v01",
     "Implemented"),
    ("Verification Matrix", "RQ1.1.1, RQ5.6.2, RQ7.2", "Modified",
     "Preliminary Evidence updated for the rear redesign: rear deck v02 keeps the battery hatch clear (NUC on the "
     "deck's right half, basket tray on a short rail), e-stop moved to the arm table's rear-right corner, and "
     "printed cable clips with one cable route.",
     "Batteries are swapped often through the rear-left hatch; v01 needed the NUC lifted out and the deck removed "
     "for every swap.",
     "Decision log 27 Nov (rear deck v02); MechanicalDesignOptioneering_v01 §6", "Implemented"),
    ("Verification Matrix", "RQ2.1.2, RQ3.4, RQ6.1", "Clarified",
     "Preliminary Evidence names the tests still to run in Lab 10 (reach at 150/200/250 mm, lidar view test, "
     "sway test) so the evidence is not read as a pass.",
     "Estimates and calculations are preliminary; the success criteria in column D are unchanged.",
     "MechanicalDesignOptioneering_v01 §9", "Implemented"),
    ("2026-11-30", "Verification Matrix", "RQ1.1.1, RQ7.2", "Modified",
     "Rear deck v03: the battery hatch was measured from tape photos (158-310 mm behind the plate's front "
     "edge, 25 mm left of centre) and has a screw at its front-inner corner that is undone for every swap; the "
     "deck's left-hand tab and front strip are replaced by a bar on the red base plate and a locating peg, so "
     "nothing sits over the hatch or that screw. Lidar mounted turned 180 deg (TF yaw pi); arm, lidar and "
     "RealSense cable routes updated.",
     "v02 would have covered the hatch's corner screw, so the deck would have had to come off for every "
     "battery swap.",
     "Decision log 30 Nov; MechanicalDesignOptioneering_v01 §6", "Implemented"),
    ("2026-12-02", "Verification Matrix", "RQ3.1, RQ9.2", "Modified",
     "Camera mount changed: the RealSense moves from the printed mast (≈450 mm, 30° down, 15° in) to a printed "
     "clamp in the middle of the arm table's front edge (274 mm, 15° down, facing ahead). Depth runs at 640 x 480 "
     "(minimum distance ≈0.13 m). The camera is ≈30 mm ahead of the front wheels, so it is in the drive footprint.",
     "Lab 10 test (2 Dec): from the mast the table edge and arm base hid the gap between the rover and a block on a "
     "platform; held at the front edge the camera saw both.",
     "Decision log 2 Dec; MechanicalDesignOptioneering_v01 §4", "Implemented"),
    ("2026-12-02", "Verification Matrix", "RQ5.6.2, RQ10.1", "Modified",
     "Physical e-stop is now the rover's own power button; the printed holder and 22 mm mushroom button on the "
     "arm table's rear-right corner are dropped. Switching the rover off also drops its Wi-Fi, and the "
     "safety_supervisor's lost-link timeout (now 2 s) stops the arm.",
     "The lecturer confirmed in Lab 10 that the rover's button can be the physical e-stop, so no extra part, "
     "wiring or holes are needed.",
     "Decision log 2 Dec", "Implemented"),
    ("2026-12-03", "Verification Matrix", "RQ6.1, RQ7.1, RQ7.2", "Modified",
     "Evidence brought in line with the current design: payload on USB-C power banks (RQ7.1); table-edge clip v02 "
     "and cable ties on the pillars (RQ7.2); camera clamp v04 on the arm's front screws (RQ6.1). Bill of materials rewritten to match.",
     "Print check before the next print (3 Dec): clamp v02's pocket had no room for the cradle's M3 heads and one "
     "cheek would have printed over air; the camera clamp now hangs on the arm's front screws; the PLA pillar clip would have cracked snapping onto the steel pillar.",
     "Decision log 3 Dec; BillOfMaterials_v01", "Implemented"),    ("2026-12-03", "Verification Matrix", "RQ6.1, RQ7.1, RQ7.2", "Modified",
     "One power bank, strapped on the arm table, arm fed through a "
     "20 → 12 V buck converter; switch and Jetson stacked on the NUC; rear deck v05 in one piece; arm base turned "
     "180 deg, its cables leave the front; clips v03 (Ø12 loop, 5 off).",
     "Weight: two banks put the payload at ≈4.8 kg against the rover's ≈5 kg, one brings it to ≈4.15 kg. Side "
     "brackets would have sat beside the pivoting rocker extrusions. The 2 Dec rear deck prints were cut about.",
     "Decision log 3 Dec; robot_layout.md §3–4", "Implemented"),
]


def main():
    wb = openpyxl.load_workbook(SRC)
    vm = wb["Verification Matrix"]
    done = set()
    for r in range(2, vm.max_row + 1):
        rid = vm.cell(r, 1).value
        if rid in EVIDENCE:
            vm.cell(r, 5).value = EVIDENCE[rid]
            done.add(rid)
    missing = set(EVIDENCE) - done
    unfilled = [vm.cell(r, 1).value for r in range(2, vm.max_row + 1)
                if vm.cell(r, 1).value and not vm.cell(r, 5).value]
    assert not missing and not unfilled, (missing, unfilled)

    cl = wb["Change Log"]
    last = max(r for r in range(2, cl.max_row + 1) if cl.cell(r, 1).value)
    n = int(cl.cell(last, 1).value.split("-")[1])
    for i, entry in enumerate(LOG, 1):
        date, (sheet, item, typ, desc, reason, ref, status) = (entry[0], entry[1:]) if len(entry) == 8 else (DATE, entry)
        r = last + i
        vals = [f"CL-{n + i:03d}", date, "Team 2 (Leyla; AI-assisted editing)", sheet, item, typ, desc, reason, ref, status]
        for c, v in enumerate(vals, 1):
            cell = cl.cell(r, c)
            cell.value = v
            src = cl.cell(last, c)
            cell.font, cell.alignment, cell.border = copy(src.font), copy(src.alignment), copy(src.border)
            cell.fill, cell.number_format = copy(src.fill), src.number_format
    wb.calculation.fullCalcOnLoad = True  # the XLOOKUP cells (column B) recompute when Excel opens it
    wb.save(OUT)
    print(f"wrote {OUT}: evidence for {len(done)} requirements, change log CL-{n + 1:03d}..CL-{n + len(LOG):03d}")


if __name__ == "__main__":
    main()
