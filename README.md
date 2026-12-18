# AERO62520 – Robotic Systems Design Project

## Project Goal

Develop a robot capable of autonomously searching for coloured objects,
retrieving them, returning them to the starting point, and placing them
in the corresponding coloured bin.

## Repository Structure

- `docs/` – requirements, design documentation, testing and decisions
- `docs/meetings/` – lab session logs (Wednesday) and team meeting notes (Monday and Thursday)
- `src/` – robot software
- `simulation/` – simulation files
- `config/` – configuration files
- `launch/` – ROS launch files
- `hardware/` – CAD, electronics and component documentation
- `coursework/` – shared group coursework
- `media/` – photos and demonstration videos
- `scripts/` – utility scripts

## Coursework Files

Team coursework folders are numbered by their Canvas coursework number, which is also
the order of their due dates (all deadlines 14:01).

| # | Coursework | Due | Folder |
|---|---|---|---|
| 1 | Workplace Charter | 16 Oct 2026 | `coursework/CWK1_workplace_charter/` |
| 3 | Design Requirements Analysis (submitted; awaiting feedback) | 13 Nov 2026 | `coursework/CWK3_design_requirements_analysis/` |
| 4 | Preliminary Design Review | 18 Dec 2026 | `coursework/CWK4_preliminary_design_review/` |
| 6 | Final Design Review | 19 Mar 2027 | `coursework/CWK6_final_design_review/` |
| 7 | Technical Evaluation Video | 7 May 2027 | `coursework/CWK7_technical_evaluation/` |

Individual courseworks are not stored here: Coursework 2 (Personal Webpage, 30 Oct 2026)
and Coursework 9 (Final CPD Portfolio, 14 May 2027).

- `coursework/briefs/` – university coursework instructions
- `coursework/university_templates/` – original university templates; keep unchanged

Edit the Team 2 working files in the relevant coursework folder.
Keep the original university templates unchanged.

## Team

Coordinators: Mila and Leyla. Technical work is shared; each member also leads one area.

| Member | Lead area |
|---|---|
| Mila Jovanoska | Meetings and sprint facilitation |
| Leyla Yanik | Repository, documentation and research |
| Lewis Cullinan | Hardware and integration |
| Yishan Xing | Software |
| Bowen Yu Cayden | Testing and validation |
| Tobi Bakare | SLAM and navigation, with Yishan (joined 18 Nov) |

## Ways of Working

Full details are in the
[Workplace Charter](coursework/CWK1_workplace_charter/2026_10_16_Team2_CWK1WC_WorkplaceCharter_v01.pdf)
([editable Word version](coursework/CWK1_workplace_charter/2026_10_16_Team2_CWK1WC_WorkplaceCharter_v01.docx)).
If a disagreement is not resolved through normal routines, follow the Conflict Resolution Flowchart:

[Complete Conflict Resolution flowchart](coursework/CWK1_workplace_charter/2026_10_16_Team2_CWK1WC_ConflictResolutionFlowchart_v01.pdf),
covering the Minor, Moderate and Serious pathways on one page.

The editable `.drawio` source is in the same folder; open it in [draw.io](https://app.diagrams.net)
and re-export the PDF after any change.

One-week sprints:

- Monday 17:00–18:00 — sprint planning (remote)
- Wednesday 14:00–18:00 — lab (stand-up, robot work and testing, debrief)
- Thursday 19:00–20:00 — review and retrospective (remote)

Every task goes on the [GitHub Projects board](https://github.com/users/lyanik/projects/1)
(including the Gantt chart) with an owner, a backup and a deadline.
Key decisions are recorded in [`docs/decisions/decision_log.md`](docs/decisions/decision_log.md).
Coursework files follow the brief's naming convention:
`YYYY_MM_DD_Team2_<CourseworkID>_<DocumentType>_vNN.<ext>`.

## Lab Instructions

The team follows the University's Leo Rover task guide:
[UoMMScRobotics/UOMDocumentationForLeoRover](https://github.com/UoMMScRobotics/UOMDocumentationForLeoRover).

## Coloured Block Perception

The rebuilt `aero_vision` pipeline detects seven reference colours and
visible 2D silhouettes, and uses aligned RealSense depth to publish surface
coordinates in the colour optical frame. `aero_interfaces` supplies the typed
`/aero/detections` message for future grasping consumers.
Colour/shape detection continues if depth is missing; such detections have
invalid 3D positions. Set `require_depth:=true` to require matched RGB-D input.

- [Mac / offline image, video and RGB-D debugging](docs/testing/mac_vision_debug.md)
- [RealSense build, launch, output contract and hardware checks](docs/testing/realsense_blocks.md)

On Ubuntu with ROS 2 and dependencies installed, stop the previous launch,
then build and start the D435i camera, detector and RViz:

```bash
bash scripts/run_vision.sh --build
```

For later starts, use `bash scripts/run_vision.sh`. The script selects the
installed ROS distribution (including the Lyrical VM), uses Reliable streams
and a 640x480x15 camera profile, and loads `~/aero-colours.json` if present.
It confirms colours from recent agreeing observations; uncertain labels are
`unknown`, while geometry and depth remain current-frame measurements.
Missing explicitly requested or invalid calibration files stop before camera
startup. The [RealSense guide](docs/testing/realsense_blocks.md) includes Git
update steps, near/far red/orange/pink calibration, colour confirmation,
experimental shadow filtering and advanced
launch arguments for an already-running driver.

Coordinates are visible-surface measurements, not grasp poses. VM logs showed
improved depth/preview delivery with Reliable QoS; real-camera colour accuracy,
measured depth accuracy and NUC acceptance still need hardware validation.

## Lab Command Conventions

Some commands in that guide use `colcon build --symlink-install` and `rclpy.shutdown()`.
Follow the conventions below instead.

## ROS 2 Development Conventions

Follow these rules, as instructed by the module lecturer:

- Build with a plain `colcon build`. Never use `--symlink-install`.
- Type node entry points as `def main(args: list[str] | None = None) -> None:`.
- Keep `rclpy.init(args=args)`, node creation and spinning inside the `try` block.
- Catch `KeyboardInterrupt` and `ExternalShutdownException`, then catch other exceptions with `except Exception as e: print(e)`.
- Do not call `rclpy.shutdown()` or add a `finally: node.destroy_node()` block in node entry points.

## Git Workflow

Team 2 uses Git and GitHub to manage project documentation, software development and collaboration.

### Working Directly on Main

Routine documentation updates can be committed directly to `main`, including:

- Weekly lab session logs
- Meeting notes
- Minor README updates
- Small corrections to existing documentation

Before making changes, ensure the local repository is up to date:

```bash
git switch main
git pull --ff-only origin main
```

### Feature Branches

Use separate branches for:

- ROS 2 package development
- Perception, navigation and manipulation code
- System integration
- Major changes to the repository structure
- Substantial changes to shared documentation

For example:

```bash
git switch -c feature/object-detection
```

Once development is complete, open a pull request for team review before merging into `main`.

### General Guidelines

- Pull the latest changes before starting work.
- Use descriptive commit messages.
- Commit related changes together.
- Keep documentation organised within the existing repository structure.
- Avoid committing large files, ROS 2 bag recordings, build outputs or temporary files.
- Communicate with teammates before making significant changes to shared files.
- Do not modify original university coursework templates.
