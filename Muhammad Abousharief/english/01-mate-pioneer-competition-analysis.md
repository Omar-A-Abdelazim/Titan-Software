# MATE ROV Competition — Pioneer Division: Full Analysis

*Prepared for Team Titan. All manual citations refer to the manual's own internal page numbers (the "2026 PIONEER CLASS N" footer on each page), not the Google Drive viewer's "Page X of 113" counter. Source document: `2026 PIONEER Manual_updated_12_17_Cover (1).pdf`, in the team's Drive folder under `Data From MATE 2026/`, copied for reference as needed.*

---

## 0. Timing note — read this first

**As of today (August 13, 2026), the 2026 MATE ROV World Championship has already happened.** It ran June 25–27, 2026, in St. John's, Newfoundland & Labrador, hosted by the Fisheries and Marine Institute of Memorial University. Registration for the 2026 season opened December 1, 2025, and the season's documentation deadline was May 21, 2026 (Pioneer Manual 2026, p.112; [materovcompetition.org/world-championship](https://materovcompetition.org/world-championship)).

That means the "2026 PIONEER Manual" in the team's Drive folder — and everything in this report — describes a season that has **already concluded**. If Team Titan has not yet registered or competed this cycle, the next opportunity is the **2027 season**, whose manual, mission tasks, and rules had not yet been published as of this writing. MATE's own closing recap for 2026 states plainly: "for everyone looking to call themselves a MATE ROV champion in 2027… the clock starts ticking now" ([MATE blog, "Home-Field Heroes and Dismantled Dynasties at the 2026 MATE ROV World Championship"](https://materovcompetition.org/blog/home-field-heroes-and-dismantled-dynasties-at-the-2026-mate-rov-world-championship)).

Practically, this document should be read as: (a) a still-highly-relevant baseline of how Pioneer-class scoring, rules, and mission design work, since MATE typically iterates rather than overhauls year to year, and (b) a snapshot of exactly what changed for 2026, so the team knows which parts of their existing prep (see companion report `02-team-titan-status-report.md`) are durable and which are season-specific and will need re-checking once the 2027 manual drops. Team Titan should watch `materovcompetition.org/pioneer` for the 2027 manual and registration window (historically opens ~December, roughly six months before the following June's World Championship).

---

## 1. What the Pioneer division is

The Pioneer class is one of five MATE ROV Competition classes (Scout, Navigator, Ranger, Pioneer, Explorer), sitting just below Explorer in technical demand. It is aimed at **first-time college/university teams**:

- Open to students at community/technical colleges and four-year universities competing for the first time.
- "First time" is defined precisely: 75%+ of the team hasn't competed before, and/or the four-year university has never fielded a team, and/or the two-year college hasn't fielded a team in the last three years.
- Two-year college teams may re-enter Pioneer in consecutive years if they notify MATE by December 31 of the prior competition year.
- Mixed high-school/college rosters are allowed under caps (high schoolers ≤50% of a community-college team, ≤25% of a university team, and they must be enrolled at that institution).
- A student may compete on only one team, in only one class, per season.

(Source: [materovcompetition.org/pioneer](https://materovcompetition.org/pioneer); cross-checked against Pioneer Manual 2026, front matter.)

Format-wise, Pioneer teams operate as simulated "companies": they design/build an ROV (and, new in recent years, a non-ROV autonomous float), respond to a fictional Request for Proposals (RFP), complete underwater mission tasks against the clock, and are also scored on business-style deliverables — technical documentation, an engineering presentation, a marketing display, a one-page spec sheet, and optional corporate-responsibility work. This mirrors the real marine-technology industry rather than being a pure robotics contest (Pioneer Manual 2026, p.1–2).

---

## 2. Past contests — Pioneer class history

Pioneer is one of the newer classes in the MATE lineup (added as a distinct division to support first-time college teams; explicit "founding year" wasn't stated on MATE's own materials found during this research, but Pioneer results exist from at least 2023 onward).

| Year | World Championship host | Pioneer 1st place | Pioneer 2nd place | Pioneer 3rd place | Source |
|---|---|---|---|---|---|
| 2023 | — | Cabrillo Robotics Club (Cabrillo College) | — | — | Web search summary of MATE competition history |
| 2024 | — | (Pioneer class active; e.g. HydroVinci fielded a Pioneer entry with a published technical report) | — | — | [HydroVinci 2024 Pioneer Technical Report](https://20693798.fs1.hubspotusercontent-na1.net/hubfs/20693798/PN14%20HydroVinci%20Technical%20Report%20Pioneer%202024.pdf) |
| 2026 | St. John's, Newfoundland & Labrador, Canada (Jun 25–27) | **Military Institute of Science and Technology** ("MIST Mavirov," Bangladesh) | **Cal Poly** ("Pomona Subsea Initiative") | **MUN Corner Brook Centre for Research and Innovation** ("Western Wave") | [materovcompetition.org/world-championship](https://materovcompetition.org/world-championship); [MATE blog recap](https://materovcompetition.org/blog/home-field-heroes-and-dismantled-dynasties-at-the-2026-mate-rov-world-championship) |

Note: 2025 Pioneer-specific results were not directly retrieved in this pass (the 2025 World Championship was in Alpena, Michigan, per MATE's blog metadata, but a Pioneer-class podium for 2025 wasn't confirmed from the sources checked). If the team wants a complete year-by-year Pioneer history, MATE's [Archives page](https://materovcompetition.org/archives) is the best next stop.

### The actual 2026 Pioneer World Championship final scoreboard

This is real, final competition data — genuinely useful as a benchmark for "what does a competitive Pioneer score look like." Retrieved directly from MATE's published results PDF ([2026 WC PIONEER Final Scores](https://20693798.fs1.hubspotusercontent-na1.net/hubfs/20693798/2026/2026%20MATE%20World%20Championship/2026%20WC%20PIONEER%20Final%20Scores.pdf)):

| Rank | Team # | Team name | Organization | Country | **Total score** (max 815) |
|---|---|---|---|---|---|
| 1 | PN07 | MIST Mavirov | Military Institute of Science and Technology | Bangladesh | **624.67** |
| 2 | PN04 | Pomona Subsea Initiative | Cal Poly | USA | 536.67 |
| 3 | PN06 | Western Wave | MUN Corner Brook Centre for Research and Innovation | Canada | 535.50 |
| 4 | PN03 | Sequoia Marine Solutions | California State University | USA | 511.50 |
| 5 | PN01 | TritonTech | Edmonds College | USA | 502.17 |
| 6 | PN02 | Robo Raiders | Pasadena City College | USA | 427.83 |
| 7 | PN10 | Red Sea Rovers | King Abdulaziz University | Saudi Arabia | 374.67 |
| 8 | PN08 | Nautix | Vortex Academy | Egypt | 342.83 |
| 9 | PN05 | Titan Alliance | Albany Technical College | USA | 246.50 |
| 10 | PN11 | Penguins | Zagazig University | Egypt | 184.50 |
| 11 | PN09 | Blue Fins | Shanghai Jiao Tong University | China | 174.00 |

A few things worth noting for Team Titan specifically:

- **Two Egyptian universities fielded Pioneer teams at the 2026 Worlds**: Vortex Academy ("Nautix," 8th of 11, 342.83 pts) and Zagazig University ("Penguins," 10th of 11, 184.50 pts). Egypt also had a strong showing in Explorer class — AASTMT ("Triton") took **3rd place in Explorer** — and fielded teams across Explorer, Ranger, and Pioneer via Vortex Academy and others. This is useful competitive context if Team Titan is Egypt-based: there is an established, if still-developing, Egyptian presence at MATE, and recent regional scores (Nautix's 342.83, Penguins' 184.50, both out of 815) suggest real room to place higher with strong execution on the product-demonstration tasks specifically — note that the bottom three finishers (Titan Alliance, Penguins, Blue Fins) all scored 0 on portions of the Product Demonstration component, which was the single largest score swing between 1st (260/395 on that component) and last place.
- The total possible score at the **World Championship** is 815 points — higher than the base 745 stated in the manual's own Scoring Overview (Pioneer Manual 2026, p.8–9) — because Worlds adds the new 2026 Collaborative Bonus Mission (worth up to 30 points, see §5.6 below) and appears to score Safety slightly differently on-site (90 vs. the manual's stated 80). Regional competitions likely stick closer to the base 745-point structure; confirm with your specific regional coordinator if applicable (Pioneer Manual 2026, p.8, NOTE under Scoring Overview).
- Score gaps are large and non-linear: 1st to 2nd is an ~88-point drop, but 5th to 6th is a ~75-point drop and 7th to 8th only ~32 points — meaning mid-table finishes cluster tightly and a handful of missed sub-tasks can swing rank by 3–4 places.

---

## 3. What Pioneer looks like structurally in 2026

The manual (113 pages) is organized in five parts (Pioneer Manual 2026, p.2–3, Table of Contents):

| Part | Contents | Pages |
|---|---|---|
| Front matter | Overview, "think like entrepreneurs" framing, MATE philosophy, Pioneer class demonstration intro | 2–6 |
| **Part 1** | Product Demonstration: scoring overview, RFP/context, weight restrictions, the 4 mission tasks, Collaborative Bonus Mission preview | 7–58 |
| **Part 2** | Vehicle Design & Building Specifications: safety, mechanical/electrical/fluid/control-system specs, laser rules | 58–91 |
| **Part 3** | Competition Rules: general conduct, procedural rules, design/safety considerations | 92–97 |
| **Part 4** | Engineering & Communication: spec sheet, technical documentation, presentation, marketing display, corporate responsibility | 98–108 |
| **Part 5** | Submission Guidelines & Key Deadlines | 109–112 |

---

## 4. Scoring system — centerpiece deep dive (Manual p.8–9 and p.26–57)

### 4.1 Top-level scoring overview (Pioneer Manual 2026, p.8–9)

This is the manual's own summary table, transcribed directly:

| Category | Sub-item | Max points |
|---|---|---|
| **Product Demonstrations** | (base total, plus a time bonus) | **350** |
| | Weight restrictions | 10 |
| | Product demonstration organizational effectiveness | 10 |
| | Jobsite Safety & Environmental Analysis (JSEA) | 5 |
| **Engineering & Communication** | Technical documentation | 100 |
| | Engineering presentations | 100 |
| | Marketing displays | 50 |
| | Company Spec Sheet | 20 |
| | Corporate Responsibility (optional at some regionals) | 20 |
| **Safety** | Initial Safety and Documentation Review | 20 |
| | Safety and Workmanship Inspection | 50 |
| | Jobsite Safety and Environment Analysis (JSEAs) | 10 |
| **TOTAL** | | **745** |

Note: regional contests may not require all Engineering & Communication components, and Corporate Responsibility points may not be offered at every regional (Pioneer Manual 2026, p.8, NOTE). As shown in §2 above, the actual World Championship total (815) differs from this base because of the new Collaborative Bonus Mission and slightly different on-site Safety scoring.

**Engineering & Communication = 40% of the total score** — this is stated explicitly later in the manual (p.108–109) and is worth repeating here: technical documentation and the presentation alone are worth 200 of the base 745 points (27%), more than the entire base product-demonstration mission tasks combined once you exclude the time bonus.

### 4.2 Timing structure (Pioneer Manual 2026, p.9)

New for 2026, each product-demonstration run is structured as:

- **5 minutes** to set up at the station (ROV may be placed in water for trim/test)
- **15 minutes** to attempt all tasks
- **5 minutes** to break down and exit

A 1-point-per-minute penalty applies if the team hasn't cleared the station after the teardown window (Pioneer Manual 2026, p.94–95).

At the World Championship specifically, tasks are split across **three physical venues** — an ice tank, a wave tank, and a flume tank — with ROVs operating in the wave and flume tanks and the autonomous float operating in the ice tank. Because the venues are ~3 km apart, each team gets only **one attempt per task** at Worlds (Pioneer Manual 2026, p.8–9). Regional competitions may combine all four tasks into a single run and may offer multiple attempts — check with your regional coordinator (Pioneer Manual 2026, p.9).

### 4.3 Weight restrictions (Pioneer Manual 2026, p.26)

| Weight (in air) | Points |
|---|---|
| < 18 kg | +10 |
| 18.01–25 kg | +5 |
| 25.01–35 kg | +0 |
| > 35 kg | Not allowed to compete |

Measured on a digital scale during onsite safety inspection at Worlds. Vehicles must be safely hand-launchable and personally transportable by the team (no powered winches, no vehicles too heavy to carry) (Pioneer Manual 2026, p.26).

### 4.4 Organizational & Operational Effectiveness (10 pts) (Pioneer Manual 2026, p.26–27)

Scored on teamwork, collaboration/communication, project management, problem-solving under obstacles, and system design/control — judged via the product-demonstration rubric, which MATE posts separately (target post date was March 1, 2026, per the manual; prior-year rubrics can be used as a proxy in the meantime).

### 4.5 TASK 1 — Seabed 2030: A Kaleidoscope of Corals in Cold Water (Pioneer Manual 2026, p.27–33) — 85 points total

| Sub-task | Requirement | Points |
|---|---|---|
| 1.1 Collect basket stars | Return 2 basket stars (O-balls on ½" PVC base, <15 N in water) to surface/pool side | 5 pts each, 10 total |
| 1.1 Collect coral, by substrate | Collect 2 coral specimens by the PVC/end-cap "substrate" (not the chenille pipe cleaners) | 10 pts each, 20 total |
| 1.1 Collect coral, not by substrate | Same specimens collected touching the pipe cleaners instead | 5 pts each, 10 total (mixing methods across the 2 corals is allowed) |
| 1.2 Model coral garden — photogrammetry (autonomous) | 3D model shows all 8 colored targets = 20; 4–7 targets = 15; 1–3 = 10; 0 targets but a model exists = 5 | up to 20 |
| 1.2 — length measurement | Within 5 cm of true length (station judge reveals true length after your attempt) | 10 |
| 1.2 — scale model to length | 5 | |
| 1.2 — estimate height from scaled model (within 5 cm) | 5 | |
| **(Photogrammetry route subtotal)** | | **up to 40** |
| 1.2 Model coral garden — manual CAD (alternative route) | Measure length (10) + height (10) + build scaled 3D CAD model showing both dimensions (10) | up to 30 |
| 1.2 Model coral garden — manual paper drawing (alternative route) | Measure length (5) + height (5) + 3-view technical drawing, front/top/side (10) | up to 20 |
| 1.3 Fly a transect over the coral garden | Maintain position over the garden in a current (Worlds) / fly a transect (regional) to video it | 15 |

Important scoring rule: **only one of the three Task 1.2 modeling methods scores**, but teams may attempt more than one — MATE keeps whichever nets the higher score (Pioneer Manual 2026, p.32). The coral garden itself is ½" PVC, 1–2.5 m long, ~36 cm wide, unknown height, with eight 10×10 cm colored target squares (Pioneer Manual 2026, p.29–30).

### 4.6 TASK 2 — SmartAtlantic Alliance: Better Information, Better Decisions (Pioneer Manual 2026, p.34–43) — 135 points total

| Sub-task | Requirement | Points |
|---|---|---|
| 2.1 Invasive species ID — image recognition | Identify/count European Green crabs on a 50×50 cm board (mixed with Rock/Jonah crab images) via computer vision, bounding boxes + on-screen count | 15 |
| 2.1 Invasive species ID — manual count | Same, counted by hand instead | 5 |
| 2.1 Report via QR form | Upload count to MATE's Invasive Species Reporting Form, show confirmation | 5 |
| 2.2 Iceberg survey | Survey 5 numbered perimeter points on a PVC/bubble-wrap iceberg | up to 10 (all 5 = 10; 1–4 = 5) |
| 2.2 Keel depth measurement | Within 5 cm = 10; 5.01–10 cm = 5; >10.1 cm = 0 | up to 10 |
| 2.2 Threat to 4 surface oil platforms | Correct green/yellow/red classification (Hibernia, Sea Rose, Terra Nova, Hebron) using judge-provided lat/long + keel data | all 4 correct = 10; 3 correct = 5; ≤2 = 0 |
| 2.2 Threat to subsea assets | Correct classification within 25 nm using keel-vs-water-depth ratio | all-or-nothing, 5 |
| 2.3 Retrieve buoy (simulated acoustic release) | Turn handle to release retrieval buoy | 10 |
| 2.3 Recover lobster pot | Off bottom (5) + returned to surface (5); pot weighs <20 N, no dragging by rope | 10 |
| 2.4 Attach recovery line to buoy anchor | Company-built line/mechanism fully encompasses the U-bolt; line must be fully controlled, no loose line in pool | 10 |
| 2.4 Return recovery line to surface | 5 | |
| 2.5 Recover old eDNA sensor | <10 N in water, in a marked 50 cm yellow area | 5 |
| 2.5 Calculate species frequency | From judge-provided 10-species count sheet, compute % frequency | 10 |
| 2.5 Install new eDNA sensor | Placed upright in marked area, no longer touching ROV (10) + connected to observatory port via 2 m cable (10) | 20 |
| 2.5 Remove biofouling | Rotate inner sheet 3 full rotations until judge-specified color shows 3 times | 10 |

A December 16, 2025 edit clarified: the sensor is called the "eDNA sensor" (not "eDNA biodiversity sensor"), and the station judge — not the team — provides the frequency data sheet (Pioneer Manual 2026, p.2, Edits log; p.41).

### 4.7 TASK 3 — Wind-Powered Offshore Oil Platform: Scalable Solutions for Global Energy Needs (Pioneer Manual 2026, p.44–46) — 60 points total

| Sub-task | Requirement | Points |
|---|---|---|
| 3.1 Place bubble-curtain device | Around the micropile location, before the micropile is installed | 10 |
| 3.1 Guide micropile into place | Hand-lowered by a teammate via a 3.1 m guide pipe; ROV may not touch it before installation (−5 pt penalty per premature touch, max 2 penalties) | 10 |
| 3.1 Pull the release pin | Frees the micropile (pin becomes debris) | 10 |
| 3.2 Retrieve wind-farm power connector | From the subsea wind-farm platform | 5 |
| 3.2 Lay power cable through waypoint | Between two posts ~40 cm from the micropile; must remain in place | 10 |
| 3.2 Remove oil-platform port cover | Cover becomes debris, must be recovered/controlled by run end | 5 |
| 3.2 Install power connector into port | Velcro-hook-to-loop connection, must stay installed for the run | 10 |

The micropile must stay installed for the entire run or the guiding points are forfeited (re-installation is allowed if the rope is still attached) (Pioneer Manual 2026, p.44).

### 4.8 TASK 4 — MATE Floats Under the Ice (Pioneer Manual 2026, p.47–54) — 70 points total

**This task is the direct real-world counterpart to the float device Team Titan has already scoped internally** (see `00-reference/Software_Tasks.pdf`, Part 1). Full detail here so the team can cross-check their existing design assumptions:

| Sub-task | Requirement | Points |
|---|---|---|
| Design/construct a non-ROV vertical profiling float | Submit non-ROV device documentation (DOC-004-equivalent) | 5 |
| Pre-descent communication | Float transmits ≥1 defined data packet to the station before descending | 5 |
| Profile 1 — complete via buoyancy engine | | 10 |
| Profile 1 — complete via other mechanism (e.g. thrusters) | (alternative to above) | 5 |
| Profile 1 — hold 2.5 m ± 33 cm for 30 s | | 5 |
| Profile 1 — hold 40 cm ± 33 cm for 30 s | | 5 |
| Profile 1 — penalty: breaks surface or touches ice sheet | | **−5** |
| Profile 2 — identical structure | Same point values as Profile 1 | 10/5, 5, 5, −5 |
| Post-recovery — transmit ALL data packets | | 10 |
| Post-recovery — transmit AT LEAST ONE packet (not all) | (alternative to above) | 5 |
| Graph own data (depth vs. time, ≥20 packets, on a screen/device) | | 10 |
| **Fallback:** no float built, or float fails to transmit after recovery → graph MATE-provided data instead | Replaces both "transmit all packets" and "graph own data" lines above | 10 |

**Key numbers for engineering/firmware validation — matches Team Titan's own spec almost exactly:**

- Target depths: **2.5 m** and **0.4 m (40 cm)** — confirmed, matches the team's internal spec.
- Tolerance band: **±33 cm** on both depths, per the rule text (Pioneer Manual 2026, p.51). ⚠️ **Flag for the team**: the manual's own worked numeric example for the 2.5 m check gives an acceptable range of 2.27–2.83 m, which is only ±28 cm, not ±33 cm as the rule text states — the 40 cm example (0.07–0.73 m) *does* match ±33 cm exactly. This is either a manual typo or an intentionally tighter display-verification band at 2.5 m specifically. **Recommend posting to the MATE Forum Board for official clarification before finalizing firmware constants**, and in the meantime, coding to the tighter ±28 cm at 2.5 m would be the safer choice.
- Hold duration: **30 consecutive seconds**; if the float drifts outside the tolerance band mid-hold, the 30-second clock resets and a **new, uninterrupted** window is required — this matches the team's internal spec ("لو خرج عن النطاق ولو لثانية واحدة، الزم العداد يرجع صفر من الأول").
- Verification cadence: proof of the 30-second hold requires **7 sequential data packets at 0, 5, 10, 15, 20, 25, and 30 seconds** — i.e., **a data packet every 5 seconds**, exactly matching the team's internal spec.
- Required data-packet fields: company number, time (UTC/local/float-relative), pressure (Pa/kPa) and/or depth (m/cm), plus any additional company-chosen data. MATE's own worked example: `PN01 1:51:42 UTC 9.8 kpa 1.00 meters`.
- Sequence (matches team's internal 5-step state machine almost exactly): descend to 2.5 m → hold 30 s → ascend to 0.4 m → hold 30 s → repeat the full profile a second time → surface for recovery → transmit stored data.
- Physical limits: max height <1 m (incl. antenna), max diameter/length/width <18 cm; **no tether/airline to the surface** (fully autonomous, matches the team's "ممنوع أي سلك من السطح" requirement); **new for 2026**, floats must have a recovery-aid loop/handle ≥5 cm wide protruding ≥5 cm (can exceed the 18 cm limit) so the recovery ROV can grab it.
- Power: onboard batteries only, **12 VDC max, 5 A max**, single fuse required within 5 cm of the battery's positive terminal. **New for 2026: NiMH or AGM chemistry only — no alkaline, no LiPo.**
- **Cameras are explicitly NOT allowed on the float.**
- Recovery: at Worlds, a MATE-piloted ROV recovers the float (clock stops during recovery); at regionals, the team's own ROV recovers it.

### 4.9 Preview of the Collaborative Bonus Mission @ World Championship (Pioneer Manual 2026, p.55–57)

**Brand new for 2026** and worth flagging prominently: the first-ever **saltwater + real-sonar** task at a MATE World Championship, hosted at "The Launch" (Memorial University) using a **Cerulean Sonar Omniscan 450FS Imaging Sonar** — provided free to every company, no purchase required. Teams add a quick-release mount (CAD/STL/STEP files provided by MATE) to their ROV, get roughly 20 minutes to integrate the sonar and connect it to a company laptop running Cerulean's SonarView software (must be pre-installed — MATE offers no on-site install support), and roughly 10 minutes to remove it afterward. This mission scored up to 30 points at the actual 2026 Worlds (see the final-scores table in §2). Full task details were only released after standard documentation was submitted, so the base manual doesn't contain the specific mission steps — the team should look for MATE's separate "2026 MATE Collaborative Bonus Mission Tasks" and "Score Sheet" PDFs if replicating this for practice ([linked from materovcompetition.org/pioneer](https://materovcompetition.org/pioneer)).

### 4.10 Product Demonstration Resources & Responsibilities (Pioneer Manual 2026, p.57–58)

Teams must design/build their own float and all task-specific tools; MATE supplies all in-pool mission props. Collection baskets are allowed if pre-weighed and deployed/retrieved only by the ROV (no hand-pulling; anything left in the pool counts as debris against the team).

---

## 5. Vehicle design & building specifications (Pioneer Manual 2026, p.58–91) — summary

| Area | Key requirement |
|---|---|
| General | One ROV only per company; no detached camera "eyeballs" unless hard-mounted |
| Operating envelope | −2°C to 30°C fresh/chlorinated water; Worlds ice tank as cold as −2°C; pool depth up to 4 m at Worlds; all construction/calibration must be done by students, not mentors |
| Weight/size | Max 35 kg (see weight-points table, §4.3); manual hand launch/recovery only, no powered winches |
| Electrical power | MATE-supplied only — 48 VDC (≤56 V) or 12 VDC (≤14.8 V), never both on one vehicle; no surface-side step-down for 48V systems (must convert onboard) |
| Float (non-ROV device) power | 12 VDC/5 A max, single fuse, **NiMH/AGM battery only (new 2026)**, no cameras allowed |
| Control systems | Computer/electronic control with H-bridge or BLDC motor controllers required (no simple relay/switch boxes); **new 2026**: IP-30 shielding required on powered control-box connections; proper strain relief mandatory (tape/glue/zip-ties alone don't count) |
| Cameras | Must be piloting-capable and powered via the MATE-supplied DC line — no USB webcams plugged straight into a laptop |
| Lasers | Visible-range only (red ≤5 mW or green ≤1 mW), Class I/II/IIIa, powered only from the surface supply (no onboard laser batteries), beam stop required and **must stay attached to the ROV at all times (2026 clarification)**; laser specs due to MATE by **May 15, 2026** |
| Safety inspection | **New 2026**: split into two separate passes — a pass/fail Safety inspection (30 pts, 3-strike DQ from the underwater component only) and a separate points-based Workmanship inspection (20 pts, −5 per issue) |

---

## 6. Competition rules (Pioneer Manual 2026, p.92–97) — summary

- **All design/build/coding work must be done by students** — mentors/parents/teachers may advise only, not build or write code. Commercial/off-the-shelf components are allowed with justification, but a fully-assembled commercial ROV is not permitted; SeaMATE kits count as a "commercial vendor" component needing the same buy-vs-build justification.
- Demo team is capped at **6 students**; only they may be in the station or pilot/launch the vehicle.
- No swapping assigned time slots; a no-show forfeits the score with no exceptions.
- Tether-pulling to help recovery is penalized (warning, then −5 pts per repeat infraction).
- At Worlds, PFDs are required poolside, plus closed-toe shoes and safety glasses.
- Diver assistance is allowed only in the Offshore Engineering Basin, only hands/arms in the water, and costs **5 points per assist** — the clock does not stop.
- No cell phones, social media, or streaming from inside the station during a run — broadcasting outside the station is an automatic disqualification.
- Chief judge rulings on challenges are final; pursuing them further risks a penalty.

---

## 7. Engineering & Communication (Pioneer Manual 2026, p.98–108)

| Component | Points | Key 2026 notes |
|---|---|---|
| Company Spec Sheet | 20 | One page; framed by MATE as "an easy 20 points" if the required fields/format are followed exactly |
| Technical Documentation | 100 | Judged by a separate professional panel; **new 2026**: content must be original each year — reused prior-year material must be explicitly flagged with MATE's provided example phrasing |
| Engineering Presentation | 100 | 15 min presentation + up to 15 min Q&A; **slides/PowerPoint are NOT allowed** — face-to-face/handout based; ROV must be present but unpowered; **new 2026**: up to two ≤30-second videos allowed to demo otherwise-unshowable features |
| Marketing Display | 50 (up to 60 at Worlds per the final scoreboard) | Board capped at 36"×48"; **new 2026 for Worlds teams**: digital PDF due May 21 pre-scored, PLUS a required printed physical copy re-scored on site |
| Corporate Responsibility (optional) | 20 | Four categories (education, community, environment, knowledge-sharing); **new 2026**: MATE wants depth in 2–3 categories rather than shallow coverage of all four |

**New 2026 AI policy** (Pioneer Manual 2026, p.99): using AI as a *tool* (efficiency, filling knowledge gaps) is allowed and must be disclosed/described in the documentation and presentation — but AI may **not** be used to *write or prepare* the technical documentation or presentation itself.

---

## 8. Submission guidelines & key deadlines (Pioneer Manual 2026, p.109–112)

| Deadline | What's due |
|---|---|
| Dec 1, 2025 | Registration opens |
| Apr 30, 2026 | Last day to register for the fluid-power quiz; last day to submit laser specs |
| May 12, 2026 | Last day to register a team for the World Championship |
| **May 15, 2026** | Video demonstration submission deadline (11:59 PM Hawaii time) — no exceptions, no extensions |
| **May 21, 2026** | Full documentation packet due: technical documentation, spec sheet, electrical/fluid/non-ROV device SIDs, non-ROV device design doc, company safety review, JSEA, marketing display, corporate responsibility (optional) |

**New 2026**: every submitted file's name must include the team's assigned Company ID. All docs must be searchable PDFs (technical doc ≤8 MB, other docs ≤2 MB each); everything submitted in a single email; no revisions accepted after the date-stamped submission.

*(For the 2027 season, expect this whole calendar to shift forward roughly one year — watch for the new manual and dates.)*

---

## 9. Everything flagged "NEW for 2026" / "NOTE for 2026" in the manual

Consolidated list, useful as a quick "what's different this year" briefing if the team has prior-season materials to compare against:

1. Product-demo timing restructured to 5 min setup / 15 min tasks / 5 min teardown, with a per-minute late-exit penalty.
2. World Championship moved to a three-venue format (ice/wave/flume tanks), one attempt per task.
3. eDNA sensor renamed; station judge (not the team) provides frequency data.
4. Floats now require a MATE-graspable recovery loop/handle.
5. Brand-new Collaborative Bonus Mission — first saltwater + real-sonar task, Cerulean Omniscan 450FS provided free.
6. JSEA scope narrowed to deck/dive/poolside operations only (not shop/tool safety).
7. Electrical SID no longer requires fuse calculations — just report Full Load Amps (FLA) in water.
8. Safety inspection split into separate Safety (pass/fail) and Workmanship (points-based) passes.
9. Transparent electronics enclosures strongly recommended.
10. New venue-specific numbers: max pool depth 4 m at Worlds, tasks within 8 m of pool side, station ≤3 m from pool edge.
11. Significant new float battery restrictions: NiMH/AGM only, no alkaline, no LiPo.
12. New IP-30 shielding requirement for powered control-box connections.
13. MATE now supplies compressed air at Worlds stations.
14. Laser beam stop must stay attached to the ROV at all times.
15. New AI-usage policy: AI-as-tool is fine and must be disclosed; AI-as-document-writer is prohibited.
16. Technical documentation must be original content each year, with reused material explicitly flagged.
17. Engineering presentation may now include up to two ≤30-second videos.
18. Marketing display now requires a dual submission (digital pre-scored + physical on-site) at Worlds.
19. Corporate Responsibility judged for depth in 2–3 categories, not shallow breadth across all four.
20. Document filenames must now include the team's Company ID.

---

## 10. The "Pioneer Mission Fly Through" video ([youtu.be/8zsv5DNZ_fQ](https://youtu.be/8zsv5DNZ_fQ))

Title: **"2026 Pioneer Mission Fly Through,"** published by MATE's official YouTube channel, 7:45 long, ~1,140 views. This is a **wordless 3D-animated fly-through** of the mission field — there is no dialogue, no captions/subtitles are available (confirmed via YouTube's own "Subtitles/closed captions unavailable" notice), and the description contains no further detail beyond a link to materovcompetition.org. It appears to be one of a matched set of "Mission Fly Through" videos MATE published for each class (Ranger, Scout, Explorer, Pioneer all have their own). Based on the thumbnails of the sibling videos (which show on-screen overlays like "Task 2 – 135 Points +10"), the video's function is a visual walkthrough of the mission field layout and task locations with point-value callouts overlaid on screen — consistent with, and not adding new information beyond, the written task descriptions already extracted in §4.5–4.9 above (the "135 points" overlay visible on the related Ranger-class video thumbnail, for instance, exactly matches this manual's own Task 2 point total for Pioneer). Video playback was unstable in this environment (buffered indefinitely past the first minute), so frame-by-frame overlay text beyond what's visible in thumbnails could not be captured. **Recommend the team watch it directly** — [youtu.be/8zsv5DNZ_fQ](https://youtu.be/8zsv5DNZ_fQ) — for a quick visual/spatial sense of the mission field, but no unique factual content beyond the manual is expected from it.

---

## Source list

- `2026 PIONEER Manual_updated_12_17_Cover (1).pdf` — Team Titan Drive folder, `Data From MATE 2026/` (primary source; page citations throughout use the manual's own printed page numbers)
- [materovcompetition.org/pioneer](https://materovcompetition.org/pioneer) — official Pioneer class page, eligibility rules, resource links
- [materovcompetition.org/world-championship](https://materovcompetition.org/world-championship) — 2026 results, team lists, championship details
- [2026 WC PIONEER Final Scores (PDF)](https://20693798.fs1.hubspotusercontent-na1.net/hubfs/20693798/2026/2026%20MATE%20World%20Championship/2026%20WC%20PIONEER%20Final%20Scores.pdf) — actual final scoreboard
- [MATE blog: "Home-Field Heroes and Dismantled Dynasties at the 2026 MATE ROV World Championship"](https://materovcompetition.org/blog/home-field-heroes-and-dismantled-dynasties-at-the-2026-mate-rov-world-championship)
- [HydroVinci 2024 Pioneer Technical Report (PDF)](https://20693798.fs1.hubspotusercontent-na1.net/hubfs/20693798/PN14%20HydroVinci%20Technical%20Report%20Pioneer%202024.pdf) — evidence of 2024 Pioneer-class activity
- [youtu.be/8zsv5DNZ_fQ](https://youtu.be/8zsv5DNZ_fQ) — "2026 Pioneer Mission Fly Through," MATE YouTube channel
- General web search results on MATE ROV Competition/Pioneer class history (see inline citations)
