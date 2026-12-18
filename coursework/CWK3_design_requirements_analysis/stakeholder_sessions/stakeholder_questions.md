# Stakeholder Questions – Design Requirements Analysis

Questions for the Week 5 customer engagement sessions (the lecturers act as the customers).
We have **two 10-minute sessions**, so the questions are ordered by how much each answer
changes our design. Record answers in the **Answer** column, then reflect and prepare
follow-up questions for the second session
(see the [Design Requirements Guide](../2026_10_14_Team2_AERO62520_DesignRequirementsGuide_v01.pdf), Section 3).

**Orig.** is the question's number in the original list; **N** marks questions added later, and
\* marks questions reworded to build on what we already know or merged to save time
(e.g. `24, 26*` combines original questions 24 and 26). Object questions we can answer by
measuring the objects in our kit box are listed at the end instead of being asked.

**How we run each session:**

1. At the start, ask: "Do you mind if we record this so we don't miss anything?" Only
   record if they agree (a phone voice memo, or the Teams recording and transcript).
2. Two people ask the questions in order; one person **types** the answers on a laptop,
   numbered to match the questions below. Keep typing even if recording, in case the
   recording fails.
3. Keep each answer short and move on; note anything that needs a follow-up instead of
   discussing it in the session.
4. Afterwards, copy the answers into the **Answer** column of this file (from the typed
   notes and the recording) and list follow-up questions for the next session.

The PDF version is only for reading on paper; answers go in this file.

## What we already know

These have been answered, so we no longer ask them (they were original questions 2, 6, 27,
41, N2 and N5). Questions 4, 7, 11, 22, 23, 43, 44, 46, 47, 48 and 49 were also removed after
session 1, because other answers already covered them:

- **Goal:** clear from the brief: complete the retrieval task successfully.
- **Trials and demonstration:** every trial is the same, and the final demonstration uses the
  same set-up (same area, objects and bin arrangement).
- **Environment:** an open area with obstacles. *Updated in session 2:* it may be maze-like,
  open, or most likely a combination of both.
- **Map:** no map is provided in advance, so the robot must work out the area itself.
- **Colours:** exact shades are not guaranteed. The team picks 3 colours, and there is one
  matching bin per colour; the bin is decided by colour only.

From session 1 (full answers in the tables below; recording transcript in
[`stakeholder_session_01_transcript.md`](stakeholder_session_01_transcript.md)):

- **Arena:** the netted area in our lab, with pop-up walls. Its size will come from the
  robot's own SLAM map, so we do not measure it by hand. Obstacles stay still during a run
  but could be anything (dustbins, blocks, traffic cones, steel).
- **Lighting:** the same as in the lab.
- **Objects:** 3 blocks per run, each isolated in a different location (not stacked); the
  robot must find them by itself. No distractor objects (session 2: "not on purpose").
- **Bins:** 205 mm cubes (outside) with a 150 mm square opening in the top (measured), placed
  next to the robot at the start point. One bin per chosen colour.
- **Run:** on the day, a fixed preparation time in the lab, 5 minutes to move to the
  demonstration area, a 20-minute run, plus 5 minutes. Full autonomy desired; how the robot
  starts, recovers and reports is up to us. No practice run in the demonstration area.
- **Success:** all 3 blocks in their matching bins, done safely; assessed on success first,
  then time, using the mark scheme. Collecting all three in one go is allowed. The robot can
  stop anywhere at the end.
- **Robot:** we may 3D print, laser cut and manufacture parts (guidance in Week 8). Height is
  up to us; keep the current width, or it may not fit through gaps between obstacles.
- **No markers:** AprilTags or other artificial markers are not allowed.
- **Safety:** safe according to the risk assessment.
- **Wi-Fi:** one team at a time, so no interference from other robots.
- **Order and method:** any order and any method; the blocks just need to end up in their
  matching bins.
- **Runs:** one run on the day.

Confirmed after session 1 (team discussion, 21 Oct):

- **Demonstration area:** the netted arena in our lab, so the lighting is the same as in testing.
- **Bins:** the bins we measured (205 mm cubes, 150 mm opening) are the ones used on the day.
- **Contact:** the robot may touch obstacles; only returning the blocks matters.
- **Blocks:** each in an isolated area. *Corrected in session 2:* not necessarily on the floor
  (see S7).
- **Timing and marks:** the clock stops when the task is completed. If time runs out with
  blocks undelivered, the attempt is marked accordingly (partial marks possible). The mark
  scheme is on Canvas.
- **Purchasing:** we cannot buy anything; parts must be made or sourced with university
  resources.

From session 2 (28 Oct; full answers in the Session 2 table; transcript in
[`stakeholder_session_02_transcript.md`](stakeholder_session_02_transcript.md)):

- **Blocks:** not necessarily on the floor; some may be on raised surfaces (S7); their height is not known yet.
  Never touching each other, and not flush against walls.
- **Layout:** maze-like corridors, open space with separate obstacles, or most likely both.
- **Map:** the robot must build its own map during the assessed run.
- **Bins:** arrangement not known yet; once placed they are not moved during the run.
- **Colours:** obstacles will not be in our colours on purpose, but this is not guaranteed.
- **Emergency stop:** not required, but wanted; a physical one is preferred over software.
- **Monitoring:** we may watch the robot's status on a laptop, as long as we do not interfere.
- **Re-confirmed:** one run in our lab arena under the same lighting; three blocks, each in
  its own area; bin chosen by colour only; any order and method, including all three at once;
  20 minutes, the clock stops on completion, partial marks possible; obstacles static,
  bumping into them is okay but should be avoided; no map provided; full autonomy; we may
  3D print, laser cut and manufacture parts.

Our resulting plan (a design choice for the Preliminary Design Review, not a requirement):
the RPLidar and RealSense depth camera are the main sensors.

## Session 1 (21 Oct) – core questions

The answers our [system design](../../../docs/design/software/ros2_system_design.md) and
[robot layout](../../../docs/design/mechanical/robot_layout.md) depend on most: arena and
walls, exact colour shades and lighting, bin sizes, scoring, and what we may add to the robot, plus
questions 7–8 for our problem statement. Questions 9–10 only if time allows.

| # | Orig. | Question | Answer |
|---|---|---|---|
| 1 | 1* | What are the exact boundaries, dimensions, shape and layout of the area the robot must work in, and how high are its walls? | Netted area with pop-up walls; no dimensions given. It is the arena in our lab, so its size will come from the robot's own SLAM map. |
| 2 | 17* | Could you give us the exact shade of each object and bin colour (for example RGB values, a colour code, or the paint or filament used)? Which colours count as separate categories: is pink its own colour or a shade of red, is purple separate from blue, and do the two reds or the two greens go in the same bin? | Use the objects in our bag. The bins will match the colours of the objects we pick, but the exact shade cannot be guaranteed. We tell the customers which three colours we want. |
| 3 | 5 | What lighting conditions should we expect, and can the lighting, shadows, or reflections change during a mission or between trials? | The same as here (the lab). |
| 4 | 24, 26* | What size are the bins and how high is their opening, and will their positions be fixed and known in advance? | Each bin is a 205 mm cube (outside) with a 150 mm square opening in the top (measured 21 Oct; the session said a 150 mm cube with a 10 cm hole). The customers show us where to put the robot, and place the bins next to it at the start point. |
| 5 | 19, 35, 36* | How many objects are there in each run, is there a time limit, and how is a run scored (objects in the correct bin, time taken, partial success)? | 3 objects, 20 minutes, marked against a mark scheme. |
| 6 | 30, 31* | Beyond the supplied Leo Rover and myCobot arm, may we add parts such as 3D-printed mounts, an extra battery or power electronics, and are there limits on the robot's size or mass? | Yes: we may 3D print, laser cut or manufacture parts (guidance on how in Week 8). Height and size are up to us, but the customers assume the robot keeps its current width: if it is wider, they cannot guarantee it fits through the gaps between obstacles. |
| 7 | N1 | Who will use this robot, and who else is affected by it? | We (the team) use it; the customers are affected by it. |
| 8 | N3 | Where would a real version of this system be used? | The customers have ongoing projects on similar systems: litter picking, search and retrieval, and collection and maintenance in challenging industrial environments. |
| 9 | 45 | Will the robot be permitted to use artificial markers, such as AprilTags, or other reference features in the environment? | No. |
| 10 | 51 | Will teams be allowed to perform a calibration or practice run in the final demonstration environment before their assessed attempt? | No. We can use the arena space in the lab as much as we want beforehand. On the day: a fixed preparation time in the lab, 5 minutes to move to the demonstration area, a 20-minute demonstration, plus 5 minutes. |

## Session 1 (21 Oct) – further questions

| # | Orig. | Question | Answer |
|---|---|---|---|
| 11 | 3 | What types of obstacles, narrow passages, restricted areas, or other environmental features should the robot expect, and can these change between trials? | The environment stays static during the 20-minute run. Obstacles could be anything the customers choose (for example dustbins, blocks, traffic cones, steel); the robot must navigate around them. |
| 12 | 9 | Will the locations of target objects be known in advance, or must the robot find them through autonomous searching? | Not known in advance: the robot must find them by searching autonomously. |
| 13 | 16* | Some objects share a colour but have different shapes (for example the green block and the green cylinder). Is the destination bin decided by colour alone, or does shape matter too? | Colour only. The shapes vary because the objects are toys. |
| 14 | 25 | How many bins will there be, which colours will they represent, and can multiple bins share a colour? | Three bins, each a unique colour. We pick the three colours and tell the customers which ones. |
| 15 | 28 | What constitutes a successful deposit: must the entire object be inside the correct bin, and are there restrictions on how the object is released or positioned? | It must be done safely; no other conditions. Collecting all three blocks in one go is up to us (the customers want all three blocks retrieved). |
| 16 | 33 | Once the mission begins, what level of autonomy is expected, and what human intervention, if any, is permitted? | Full autonomy is desired; whatever intervention is needed. |
| 17 | 8 | Must the robot return to the exact starting pose, to a designated starting area, or to another defined drop-off location, and what positioning tolerance is acceptable? | The robot can stop anywhere; the blocks just need to be returned to the start (the bins). |

## Session 1 (21 Oct) – detailed design

| # | Orig. | Question | Answer |
|---|---|---|---|
| 18 | 29 | Are there any restrictions on how the robot may acquire, hold, transport, or deposit objects, including the use of custom grippers, storage mechanisms, or physical contact with the environment? | No restrictions. |
| 19 | N4 | Will Wi-Fi be available in the demonstration area, and could there be interference from other teams' robots? | Only one team runs at a time, so there is no interference from other robots. (The Wi-Fi part of the answer was unclear in the recording; our notes say uni Wi-Fi, with the robot using the rover's own Wi-Fi depending on the uni service.) |
| 20 | 10 | Can target objects be hidden, partially occluded, clustered together, or placed close to walls, corners, or obstacles? | The blocks are not stacked: each is isolated, in a different location. Whether one counts as near a wall depends on the definition. |
| 21 | 20 | Will there be non-target or distractor objects that the robot must recognise and leave untouched? | Only the three blocks were mentioned; no distractor objects. |
| 22 | 21 | May the robot retrieve objects in any order, or is a particular colour, shape, or object sequence required? | Any order. Order and method are up to us; the blocks just need to end up in their matching bins. |
| 23 | 32 | What exactly marks the start and end of a mission, and how will the robot be instructed to begin? | The customers place the robot in the environment; how it is started is up to us. The run ends when the 20 minutes are up or the task is completed. |
| 24 | 34 | If the robot fails to detect, approach, grasp, transport, or deposit an object, what recovery attempts or operator interventions are allowed? | Whatever we think is appropriate. |

## Session 1 (21 Oct) – testing and the final demonstration

| # | Orig. | Question | Answer |
|---|---|---|---|
| 25 | 40 | What information about the final test or demonstration scenario will be provided to teams, and when will it be made available? | Nothing more: it is a very simple set-up. |
| 26 | 37 | Will reliability be assessed across repeated trials or different environmental and object configurations, and how many runs should we expect? | One run on the day (the 20-minute demonstration). |
| 27 | 50 | Will the final evaluation prioritise the number of correctly retrieved objects, completion time, reliability, or a combination of these measures? | Success first, then time. |
| 28 | 38 | Must the robot explicitly recognise and report that its mission is complete, that no target objects remain, or that it cannot proceed? | Up to us. |
| 29 | 39 | What safety-related behaviours are expected during autonomous operation, beyond the laboratory safety procedures already documented? | It must be safe according to the risk assessment. |
| 30 | 42 | If customer expectations or scenario details change, how will revised requirements be communicated and which specification should take precedence? | Through feedback on our requirements. |

## Session 2 (28 Oct)

The two customers may give different answers to the same question. Ask **both** where
possible, note **who** said what, and if they disagree ask which to follow (changes come
through feedback on our requirements).

| # | Question | Answer |
|---|---|---|
| S1 | Our chosen colours are green, orange and blue. Could any obstacles be in these colours (for example orange traffic cones), and can you avoid that? *Follow-up:* should we expect similarly coloured background surfaces or traffic cones? | Not on purpose: they will do their best to keep our colours out of the arena, but cannot guarantee it. Background surfaces: our decision; no further answer. |
| S2 | How will the three bins be arranged at the start point: side by side, how far apart, and on which side of the robot? Will their order, spacing and orientation stay fixed? *Follow-up:* may we measure or calibrate their positions during the preparation time? | Not known yet. Once placed, the bins stay in the same order and orientation and are not moved during the run. Measuring or calibrating their positions during preparation: unclear in the recording. |
| S3 | Is there a minimum gap between a block and the nearest wall or obstacle? Our gripper needs about 75 mm around a block. *Follow-up:* could a block be placed directly against an obstacle? | No guaranteed gap given, but blocks will not be flush against walls or surfaces ("I don't think so"). |
| S4 | Is a physical emergency-stop button required on the robot, beyond the existing stopping arrangements and the lab risk assessment? *Follow-up:* which documented safety criteria should we demonstrate? | Not required, but they would like an emergency stop. Software is acceptable; a physical one would be better. |
| S5 | During the run, may we watch the robot's status on a laptop over Wi-Fi, without controlling it? *Follow-up:* does a status panel on the laptop count as permitted monitoring? | Yes, as long as we do not interfere with the robot. |
| S6 | Re-confirm with both customers: any order is fine; one run; we may collect all three blocks in one go; keep the current width; scored on success first, then time. *Follow-up:* has any of this changed since 21 October? | Confirmed: any order and any method, including all three at once, as long as the blocks are in the bins at the end. One run, 20 minutes, clock stops on completion, partial marks possible. Width and scoring were not re-asked. |
| S7 | Will the blocks always be on the floor, or could any be on shelves or other raised surfaces? And will each block always be on its own, or could two be placed close together? (Session 1: each block is isolated; "on the floor" was our own reading and was not on the recording.) | **Not necessarily on the floor**: blocks may be on raised surfaces ("placed on the [raised surfaces]"; in the recap: "not [all on] the floor, but each in its own area"). The recording is unclear, but this was confirmed by a team member who was there. Blocks are definitely not right next to (touching) each other. |
| S8 | May we use a map of the arena built during our earlier lab sessions, or must the robot build its map during the assessed run? If an earlier map is allowed, may we use it even though the obstacles will be in different places? (Added by Mila.) | No: the robot builds its own map during the assessed run (recording partly unclear). |
| S10 | Will the obstacles be arranged like a maze, so the robot has to follow corridors to reach the blocks? (Our notes from before session 1 say "an open area with obstacles, not a maze"; the arena is about 6 m × 3.5 m, paced out.) *Follow-up:* how narrow can a corridor be? | Either is possible: maze-like corridors or open space with separate obstacles. Most likely a combination of both. |
| S9 | Closing: have any previously agreed conditions changed? If the two of you give different answers, who will give the final clarification through feedback on our requirements? | Not asked in these words. The recap of session 1 was confirmed, and the customers had nothing further to add. |

**Follow-up, 4 Nov (Lab 6):**

| Question | Answer |
|---|---|
| How high are the raised surfaces (lowest and highest)? | Roughly the height of the rover (≈200 mm) |
| What are the obstacles like? | Large, much larger than the rover, e.g. traffic cones and black dustbins |
| How high are the arena walls? | Far higher than the robot |
| How big are the raised surfaces? | Each block sits on a small raised platform, not much bigger than the block itself (roughly 10–20 cm across), so it is always near the edge |

**Also asked:** should the ConOps include graphics or diagrams besides the arena layout? Answer:
include the visualisation, and whatever the lecture and guidance say to include.

Ask the lab staff (not the customers): what spare batteries, DC-DC converters or Leo
PowerBox can the university provide, since we cannot buy parts? The NUC needs 20 V and the
arm 12 V. Also ask them to confirm acceptable electrical protection, cable routing and physical
stopping arrangements for the parts we add.

## Answer ourselves: measure the objects in our kit box

We already have the objects the robot must pick up, so these questions are answered by
measuring them rather than asking the customer. Every trial and the final demonstration use the
same set-up (see "What we already know").

| Orig. | Question |
|---|---|
| 12, 13 | What shapes and sizes (including height) can the objects have, and is the set of shapes and sizes fixed in advance? |
| 14 | What are the minimum and maximum object masses, and what materials and surface properties should we expect? |
| 15 | Can objects have the same shape and size but different colours? |
| 18 | Will the objects be matte, glossy, reflective, transparent, textured, or otherwise visually challenging? |

### Object measurements

Our chosen objects: one cube each in **green, orange and blue** (see the
[decision log](../../../docs/decisions/decision_log.md)). Only these three are used in the arena.
Dimensions measured with digital callipers, masses with a kitchen scale (1 g resolution).
Only one edge was measured per cube, assuming all edges are equal.

| Object | Colour | Shape | Dimensions (mm) | Mass (g) | Material / finish |
|---|---|---|---|---|---|
| Green cube | Green | Cube | 20.0 (edge) | 5 | Painted wood, matte |
| Orange cube | Orange | Cube | 19.7 (edge) | 6 | Painted wood, matte |
| Blue cube | Blue | Cube | 29.8 (edge) | 17 | Painted wood, matte |

### Gripper measurements

| Item | Measurement (mm) | Notes |
|---|---|---|
| Outside width of jaws, fully open | 74.6 | |
| Outside width of jaws, fully closed | 32.7 | |
| Jaw travel | ≈ 42 | 74.6 − 32.7 |
| Gap between black pads, fully open | ≈ 43 | 45.3 between the white parts, minus two pads |
| Pad (foam) thickness | ≈ 2.8 | Each side |
| Gap between pads, fully closed | 0 | Pads meet (checked by hand) |
| Rated clamp width (gripper label) | 20–45 | `myCobot_gripper_ag`, maximum clamp weight 150 g |

The pads close fully, but the gripper is rated for objects **20–45 mm** wide. The blue cube
(29.8 mm) is well inside this range. The green cube (20.0 mm) is at the minimum and the orange
cube (19.7 mm) is just below it, so test both with the powered gripper before relying on them.
