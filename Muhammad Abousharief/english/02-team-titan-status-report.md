# Team Titan — Current-State Status Report

*Audit of everything in the team's Drive folder (`Titan Rov`) plus the two internal reference PDFs in `00-reference/`. Cross-referenced against the MATE Pioneer 2026 manual requirements (see companion doc `01-mate-pioneer-competition-analysis.md`) and against a professional survey-ROV reference spec, to give an honest built-vs-required picture for both the MATE competition track and the NIOF track.*

---

## 1. Who Team Titan is, per their own documents

- **Team name / ROV name:** Team TITAN / ROV "**Titamarine**"
- **Institution:** Delta University for Science & Technology, Egypt
- **Status:** Rookie team, established 2025, **first year competing** in MATE (stated explicitly on their own Company Specification Sheet)
- **Advisors:** Dr. Walid Raslan, Dr. Ahmed Abdelkader (Abdal-Kader)
- **Mentors:** Eng. Khaled Elgayyar, Eng. Mohamed Yasser, Eng. Youssef Elgayyar
- **Sub-teams:** Mechanical, Software, Electrical, Non-Technical (marketing/business)
- **Safety Officer:** Yousef Mohamed Omar
- **Titamarine specs (per their own Spec Sheet):** cost $752, size 25.3×33.8×45.7 cm, weight 12 kg, ~220 total student work-hours logged, 90 km from home institution to the competition venue

Source: `Pioneer_TITAN_Company Specification Sheet.pdf`, `ROV mate porposal.pptx` (Drive folder `submitted Documents` / `ROV`).

---

## 2. Important open question: where does the team actually stand in the 2026 season?

This needs to be surfaced clearly, not buried. The team's Drive contains a **complete, high-quality, formally-submitted MATE Pioneer documentation package** dated around March–May 2026 (Technical Report, Company Safety Review, Spec Sheet, Corporate Responsibility, JSEA, Non-ROV Device Documentation, and SID — see §4 below). That's real, submission-ready work.

However: the official **2026 MATE Pioneer World Championship final results** (fetched directly from MATE's own published scoreboard for this report — see `01-mate-pioneer-competition-analysis.md` §2) list only 11 Pioneer teams that competed at Worlds in St. John's, June 25–27, 2026, and **Team Titan / Delta University is not among them.** (Two other Egyptian Pioneer teams — Vortex Academy's "Nautix" and Zagazig University's "Penguins" — did compete and placed 8th and 10th respectively.)

This is not necessarily bad news — it most likely means one of:
- Team Titan competed at a **regional** event and didn't place high enough to advance to Worlds, or
- Team Titan registered/prepared documentation but didn't end up attending a 2026 regional or Worlds event at all, or
- There's a regional-only track this season that wasn't captured in the World Championship team list.

**Recommendation:** the team should settle internally which of these it was, since it changes how this documentation package should be used. If they didn't get to compete, this entire submitted package is essentially ready to be refreshed and resubmitted for the **2027 season** once MATE publishes the new manual — most of the engineering content (safety systems, power budget, float engineering) will likely carry over with only mission-specific updates needed. If they did compete at a regional and have score feedback, that feedback should be folded into this report's gap analysis, since actual judge feedback outranks anything inferred here from documents alone.

---

## 3. What currently exists — inventory by domain

### 3.1 Mechanical

- A real, photographed, physically-built ROV exists (`Media/ROV.png`) — HDPE frame chassis, acrylic electronics housing with O-ring end caps, visible thruster housings. The team's own Technical Report states the housing is rated for 35–45 m depth.
- A real, photographed manipulator/gripper arm exists (`Media/Arm.png`) — 3D-printed, rubberized gripper tips, described in the proposal deck as "360° rotating manipulator."
- A real, photographed variable-buoyancy float exists (`Media/float.png`) — dual graduated syringes, threaded rod, stepper motor.
- An active SolidWorks part library exists (16 files, Mechanical design folder, dated Mar 21–Apr 21): gripper/hook hardware, gearing (gear left/right covers), electronics housing parts (electronics part, pcb bottom cover, flash cover/holder), and a strain-relief part. **None of these CAD files could be visually verified** — Google Drive has no preview for native `.SLDPRT`/`.SLDASM` files, so this audit could only confirm they exist by filename/size/date, not review their actual design quality.
- Two very large CAD-related zip archives exist (a 34.6 MB "float with electronics housing" package and a 384.7 MB tube/enclosure CAD package), suggesting active pressure-housing work, but these weren't opened.
- Gap signal: the `Media/ROV.png` photo shows **exposed/loose wiring** at the bottom of the vehicle at the time it was taken — i.e., wiring management/finishing was still in progress as of that photo, which is exactly the kind of thing MATE's Safety & Workmanship inspection scores (Pioneer Manual 2026, p.70: "rat's nest" wiring is explicitly penalized).

### 3.2 Electrical

This is one of the stronger areas. The team has a real, internally-consistent power budget (found identically in three places — `Data sheets and wiring diagram/final ROV sid during competetion.pdf`, `ROV/` folder, and `submitted Documents/submitted sid for ROV.pdf`):

| Subsystem | Power |
|---|---|
| 4× horizontal thrusters | 144 W |
| 2× vertical thrusters | 90 W |
| 2× gripper/arm motors | 28.8 W |
| Raspberry Pi 4 (8GB) + Arduino Mega | 12.5 W |
| LED flash | 0.5 W |
| **Total** | **275.8 W** (≈5.7 A base @ 48V, 8.6A with 1.5× safety factor) |

Architecture: 48V/30A surface supply → tethered (with a 25A tether fuse) → onboard 48V→12V and 12V→5V buck converters → Raspberry Pi 4 as main computer with a 1080p camera → Arduino Mega handling 8× BTS7960 motor-driver modules (each individually 5A-fused) for the 6 thrusters + 2 arm motors, plus sensor inputs from a BMP280 (pressure/temp), an MPU-6050 IMU, and a YL-83 water-leak detector.

This matches almost exactly what their own **Company Safety Review** claims and appears to have been independently verified at the component level: measured Full Load Amps of 18.5A → correctly fused at 25A (the manual's 125%-of-FLA rule), fuse placement measured at 25 cm from the battery (within the 30 cm max), triple-O-ring sealing, propeller shrouding, Anderson Powerpole connectors (a MATE-recommended standard). This level of specificity (measured currents, not just claimed ones) is a genuine strength.

**Gap:** the datasheet folder contains no DVL (Doppler Velocity Log) or any other velocity/position sensor — only pressure, IMU, and leak-detection sensors. This matters for §5 below.

### 3.3 Software / control

Code exists and is functional-looking, but it is **teleoperation-only**:

- `arm.py` — pygame + pyserial joystick control for the gripper (grip + rotation), sends `"grip,rot\n"` over serial to an Arduino.
- `rov_final.py` — 6-thruster joystick mixing (4 horizontal + 2 vertical), reads 3 joystick axes, clamps motor values to ±255, sends CSV over serial.
- `rov_horizontal.py` / `rov_vertical.py` — earlier, simpler single-axis precursor scripts.
- `rov_final2.py` — confirmed **empty** (0 bytes).
- Two Arduino `.ino` sketches (motor-side firmware) exist but couldn't be read (Drive shows them as binary, no preview).
- **The float's control firmware is real and considerably more sophisticated** than the ROV's: per `Non-ROV Device Documentation-3.pdf`, it's an ESP32-based closed-loop PID depth controller, driving a NEMA17 stepper + M6 lead screw actuating a quad-syringe buoyancy engine (200 mL total displacement), reading an MS5540 depth sensor (0.1 mbar resolution), executing the exact mission sequence MATE's Task 4 requires (descend to 2.5 m, hold 30 s, rise to 40 cm, hold 30 s, repeat), logging to SD, and transmitting telemetry over ESP-NOW. Power draw: 22.19 W @ 1.85A.

**No trace was found anywhere in the Drive of the more advanced control features the team has already scoped in their own internal planning document** (`00-reference/Software_Tasks.pdf`, Part 2 — collision avoidance, PID station-keeping/hover, the three cruise-control modes (VCCM/PCCM/HCCM), path planning, or DVL+gyroscope-based localization). Code-wise, the ROV today is manually piloted via joystick with simple thruster mixing — none of Part 2's autonomy features have working code in the Drive. This is elaborated in §5.

### 3.4 AI / computer vision

**No code, datasets, or trained models were found anywhere in the Drive.** The marketing poster references "ROV Vision" as one of the ROV's eight labeled subsystems, and the team's internal `Software_Tasks.pdf` (Parts 3 and 4) scopes out four distinct AI tasks in real detail (Vision Lock/object tracking via YOLOv8/YOLO11 + ByteTrack/DeepSORT, diver tracking via a VDD-C-based classifier, image dehazing via U-Net or FUnIE-GAN, and defect detection via a YOLO variant trained on crack/rust/corrosion imagery) — but none of these have any corresponding implementation, dataset, or model artifact anywhere in the audited Drive folders. This is currently a **planning-stage-only** track — the gap between "scoped in a document" and "any code exists" is total.

### 3.5 Documentation & business deliverables (MATE-required)

This is the team's **strongest, most complete area**. The `submitted Documents` folder contains a full, formally-written MATE Pioneer package, all internally consistent with each other and with the electrical/mechanical facts above:

| Document | Pages | Status |
|---|---|---|
| Technical Report | 25 | Complete — Design Rationale, full System Design breakdown, Critical Analysis/testing methodology, Safety, Project Management |
| Company Safety Review | 4 | Complete, with specific measured values (FLA, fuse placement, etc.) |
| Company Specification Sheet | 1 | Complete, matches MATE's required one-page format |
| Corporate Responsibility | 16 | Complete — team history, vision/mission across MATE's four required categories |
| Job Safety & Environmental Analysis (JSEA) | 3 | Complete for the float's launch/recovery operations; one date field left blank |
| Non-ROV Device Documentation (float) | 3 | Complete, detailed engineering description |
| System Interconnect Diagram (SID) | 1 | Complete, consistent across all three copies found in the Drive |

This is a genuinely complete MATE submission set on paper. The main risk isn't content quality — it's **process hygiene**: the SID exists as three separate copies in three folders rather than one canonical source, `DOCUMENT 1F.docx` (a university funding-request template) was left entirely blank/unsigned, and the code folder shows no version control, so there's real risk of an outdated copy accidentally being resubmitted next season if the team doesn't consolidate to single-source files before 2027 prep begins.

### 3.6 Media / branding

Also a strength: a complete logo suite (5 color variants), merchandise assets (stickers in 4 sizes, t-shirt designs), and a full, professional engineering marketing poster (55 MB, print-resolution) with named team roster, safety-feature callouts, an 8-subsystem ROV diagram, and SDG-14/industry-context framing. Real build photos exist for the arm, float, and full ROV. This tells us the "Non-Technical" sub-team is functioning well and MATE's Marketing Display (worth up to 50–60 points, §4.7 of the companion report) is close to submission-ready, modulo the loose-wiring issue visible in the ROV photo potentially needing a re-shoot.

### 3.7 Planning / administrative

- `ROV/DOC 1 ROV.docx` shows a real Jan 30–Feb 26, 2026 budget/timeline (weekly ~300–400 EGP electrical line items) — evidence of actual project management, not just engineering.
- `ROV/DOCUMENT 1F.docx` — a university "Innovators Support Fund" request letter template, **left entirely blank/unsigned**. If this funding request was never actually submitted, that's worth flagging as a possibly-missed opportunity, not just a documentation gap.
- Root-level files "طلب تصنيع مجسمات للتدريب عليها ادوات" (docx + PDF, identical) — a signed administrative letter from Dr. Walid Raslan to the university's Secretary General, requesting the workshop fabricate PVC training props (10× 1" pipes, 107× 1" T-joints, 14× elbows, and related fittings) for team training ahead of MATE 2026. This is real evidence the university is providing institutional support for training infrastructure, separate from the ROV build itself.
- Two early-stage proposal decks show real design iteration: an earlier "AquaTech ROV / DEFENDER" concept (Dec 2, 2025) preceded the current "Titamarine" branding — normal and healthy iteration, not a gap, but useful team history.
- A reference technical report from a different, unrelated team ("Luminous"/"Sobek," Mansoura, Egypt, an earlier MATE season) is stored in the `ROV` folder — apparently kept as a structural example, not the team's own work. Worth a note so nobody mistakes it for Team Titan's material later.

---

## 4. MATE Pioneer readiness — mapped against the manual's actual requirements

| Requirement (per Pioneer Manual 2026 — see companion report) | Team Titan status |
|---|---|
| Company Spec Sheet (20 pts) | **Done** — matches required format |
| Technical Documentation (100 pts) | **Done** — 25-page report covering all required sections |
| Company Safety Review + JSEA | **Done**, with specific measured data |
| Non-ROV Device (float) documentation + SID | **Done**, detailed and consistent |
| Corporate Responsibility (up to 20 pts, optional) | **Done** — 16 pages across all 4 categories |
| Marketing Display (up to 50-60 pts) | **Near-done** — poster exists, professional quality; would benefit from an updated ROV photo without exposed wiring |
| Weight ≤ 35 kg (ideally <18 kg for full 10 pts) | Titamarine is **12 kg** — comfortably inside the top weight-scoring band |
| ROV hardware: frame, propulsion, manipulator, camera, sensors, power system | **Built and photographed** — real hardware exists |
| Float (Task 4: MATE Floats Under the Ice) hardware + firmware | **Built and functioning**, with closed-loop PID depth control matching the manual's exact depth/tolerance/timing spec (see companion report §4.8) |
| Task 1 (Seabed 2030 — coral collection, photogrammetry/CAD modeling, transect) capability | **No evidence of task-specific tooling or code** (no photogrammetry pipeline, no coral-collection end-effector design referenced) |
| Task 2 (SmartAtlantic — crab image recognition, iceberg survey, buoy/lobster-pot recovery, eDNA sensor service) capability | **No evidence** of crab-recognition code, iceberg-survey tooling, or eDNA-sensor handling design in the Drive |
| Task 3 (Wind-powered oil platform — micropile install, connector/cable tasks) capability | **No evidence** of task-specific end-effector or procedure design |
| Onboard control sophistication (organizational/operational effectiveness scoring, 10 pts) | Manual joystick teleop only — functional, but doesn't yet demonstrate the "system design and control" sophistication the rubric rewards |
| Workmanship / wiring finish | Photo evidence shows unfinished wiring management as of the last ROV photo — needs verification that this has since been resolved |

**Bottom line for MATE readiness:** the *paperwork and float* tracks are essentially competition-ready. The *mission-task-specific* tracks (Tasks 1–3, worth 85 + 135 + 60 = 280 of the 350 base product-demonstration points) show no dedicated preparation evidence in the Drive — no photogrammetry code, no crab-ID code, no task-specific grippers/tools referenced beyond the general-purpose manipulator arm. This may simply not be documented yet (practice runs/tool-fabrication may be happening physically without corresponding Drive files — the PVC-prop procurement letter in §3.7 supports that some physical practice-rig work is underway), but as far as the Drive shows, this is the single biggest visibility gap for the competition track.

---

## 5. NIOF-grade gap analysis (benchmarked against `00-reference/Rov_Model.pdf`)

The team's own reference document (`Rov_Model.pdf`) is a commercial brochure for a professional-grade survey ROV series (an "E-series" line: NAVI MASTER-E, PLUS MASTER-E, GO-E) — almost certainly kept in the reference folder as the **capability benchmark for what NIOF would expect**, since it describes exactly the kind of industrial inspection/survey ROV a national oceanography and fisheries institute would use (tank/hull inspection, port structure assessment, seabed/environmental survey). Comparing Titamarine's current, documented state against that benchmark is the clearest way to see the size of the NIOF-track gap:

| Capability | Reference (NIOF-grade) spec | Titamarine — current documented state |
|---|---|---|
| Depth rating | 100–200 m depending on model | 35–45 m (per Technical Report) |
| Station-keeping in current | Holds position in up to 3 knots (~1.5 m/s) current, DVL + PID-based | **Not implemented** — no DVL hardware in BOM, no station-keeping code found (though it is scoped in `Software_Tasks.pdf` Part 2) |
| Navigation without GPS | Full DVL (forward + downward) + gyroscope-based localization, "Plus INS-U" system with mission planning, real-time tracking, defect tagging on a map | **Not implemented** — an MPU-6050 IMU (gyroscope) exists in hardware, but there is no DVL and no localization/mapping code |
| Collision avoidance | Distance-threshold-based auto-stop/redirect using DVL | **Not implemented** — scoped in `Software_Tasks.pdf` but no DVL to build it on, and no corresponding code found |
| Cruise-control modes (vertical/parallel/horizontal wall-following) | 3 distinct auto-pilot modes (VCCM/PCCM/HCCM) | **Not implemented** — scoped only, no code |
| Measurement tooling | Laser scaler (10 cm reference), altitude meter, dedicated measurement tool claiming 99.7% accuracy, AR virtual ruler, 3D modeling of inspected objects | **Not present** — no laser, no altitude meter beyond the pressure-based depth sensor, no measurement-specific tooling found |
| Imaging | 4K, 146° fisheye lens, 1/1.8" sensor, 10,000-lumen 4-lamp lighting, AI dehazing/plankton filtering, macro focus to 10cm, EIS | 1080p camera (per SID), single LED flash (0.5W) — **substantially lower spec**; AI dehazing is scoped in `Software_Tasks.pdf` but not implemented |
| Power system | Hot-swappable battery (can change while running), optional direct surface power for extended ops, fast charger (90% in 50 min) | Single 48V/30A tethered surface supply — functional for competition use, but no hot-swap/extended-endurance capability |
| Modularity | 4-port expansion dock for add-on tools (e.g. robotic arm) in <5 min swaps | One fixed manipulator arm; no documented expansion/quick-swap tooling system |
| Build/portability | Ultra-light, one-person deployable | Titamarine at 12 kg is very much in this spirit — **this is actually a point of alignment**, not a gap |

**Reading this table honestly:** Titamarine is, appropriately, a competition-scale ROV — light, inexpensive ($752), built to MATE's rules (which explicitly cap power, prohibit DVL-dependent tasks, and don't require any of the above). None of this is a criticism of the MATE-track engineering, which is solid. But if `Rov_Model.pdf` really does represent what NIOF expects, there is a **large, well-defined capability gap** between "a MATE Pioneer-class competition ROV" and "an oceanographic-institute-grade survey ROV" — concentrated almost entirely in three areas: (1) DVL-based navigation/positioning hardware and software, (2) precision measurement/imaging tooling (laser scaler, altitude meter, 4K+lighting), and (3) autonomous station-keeping/cruise-control software. All three are things the team has already *identified* in their own planning document — they just haven't been built yet.

---

## 6. Software architecture gap — planned (`Software_Tasks.pdf`) vs. built (Drive audit)

The team's own internal software task-breakdown document splits the work into four parts. Here's how each part maps to what was actually found:

| Part | Scope (per `Software_Tasks.pdf`) | Found in Drive? |
|---|---|---|
| **Part 1 — Float control** | Pressure→depth conversion, buoyancy-pump control, 5-step state machine (descend to 2.5m → hold 30s → rise to 40cm → hold 30s → repeat), 5-second data packets with local backup | **✅ Fully implemented** — matches `Non-ROV Device Documentation-3.pdf` almost exactly (ESP32, PID depth control, SD backup logging, ESP-NOW telemetry) |
| **Part 2 — ROV control without AI** | Collision avoidance (DVL-threshold), PID station-keeping/hover, 3 cruise-control modes (VCCM/PCCM/HCCM), path planning, DVL+gyroscope localization | **❌ Not found** — current code is joystick teleoperation with basic thruster mixing only; no DVL hardware to build these on |
| **Part 3 — Control/AI linkage points** | "Bridge" code translating AI diver-tracking coordinates into motor commands; data-linking code tagging AI-detected defects with the ROV's localized position | **❌ Not found** — depends on both Part 2 (localization) and Part 4 (AI models) being done first; neither exists yet |
| **Part 4 — AI model tasks** | Vision Lock (YOLOv8/11 + ByteTrack/DeepSORT), Diver Tracking (VDD-C dataset-based classifier), Dehazing (U-Net/FUnIE-GAN), Defect Detection (YOLO trained on crack/rust/corrosion) | **❌ Not found** — no datasets, training code, or model files anywhere in the audited Drive |

**This is the single clearest, most actionable finding in this audit.** The team has done real, careful *planning* for a full autonomy + AI stack (the task breakdown document itself is thoughtful and technically sound), and Part 1 proves they can execute against that kind of plan — the float firmware is genuinely sophisticated. But everything past Part 1 is currently unbuilt. Given that Part 2 (localization/station-keeping) is a hard prerequisite for Part 3, and Part 3 is a hard prerequisite for making Part 4's AI models actually useful onboard the vehicle, **Part 2 — starting specifically with acquiring a DVL and writing basic PID station-keeping — is the logical next investment** if the team wants to move from "MATE-ready" to "NIOF-ready."

---

## 7. Summary: prioritized gap list

Ordered roughly by what unblocks the most downstream work:

1. **Resolve the 2026 season status question** (§2) — confirms whether this whole package needs a light refresh or a full-effort resubmission for 2027.
2. **Acquire DVL hardware** — currently the single missing piece blocking Part 2 of the software plan, and by extension all of the NIOF-grade navigation/station-keeping/collision-avoidance capability.
3. **Build mission-task-specific tooling for MATE Tasks 1–3** — no evidence yet of photogrammetry code, crab-ID code, or task-specific end-effectors, and these are worth 280 of the 350 base product-demonstration points.
4. **Consolidate duplicate/scattered files** — the SID exists in 3 copies, code is split across 5 similarly-named scripts with one confirmed-empty file, and there's no README or version control — a process risk, not a technical one, but worth fixing before 2027 prep ramps up.
5. **Close the loop on the blank funding-request template** (`DOCUMENT 1F.docx`) — confirm whether this was ever actually submitted through another channel; if not, it may be worth pursuing.
6. **Re-photograph the ROV** once wiring is finalized, for the marketing display and technical report.
7. **Begin Part 3/4 of the software plan (AI models)** only after Part 2 lands — building the vision models before there's a localization system to link them to means redoing integration work later.
8. **Decide whether the NIOF-grade feature set (DVL nav, laser scaling, 4K/high-lumen imaging, hot-swap power) is a parallel long-term track or a post-MATE-season follow-on** — right now it's scoped in planning documents but has zero dedicated budget/timeline lines in the one budget/planning doc found (`DOC 1 ROV.docx`), which is entirely MATE-focused.

---

## Sources

- Team Titan Google Drive, folder `Titan Rov` — subfolders `code data`, `Data sheets and wiring diagram`, `Mechanical design`, `Media`, `ROV`, `submitted Documents`, plus two root-level files ("طلب تصنيع مجسمات للتدريب عليها ادوات" .docx/.pdf) and `Technical Documentations-20250215T200445Z-001.zip` (noted, not opened)
- `00-reference/Software_Tasks.pdf` — Team Titan's internal software task breakdown (Arabic)
- `00-reference/Rov_Model.pdf` — commercial ROV reference brochure ("E-series," used here as the NIOF-grade capability benchmark)
- `01-mate-pioneer-competition-analysis.md` (companion report, this session) — MATE Pioneer 2026 manual requirements and actual 2026 World Championship results
