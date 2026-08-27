# Titan ROV — Vision Lock & Diver Detection Research Report

**Prepared for:** Team Titan (MATE ROV Competition, Pioneer division) and the National Institute of Oceanography and Fisheries (NIOF), Egypt
**Scope:** A teaching-style, step-by-step implementation plan for **Vision Lock** (lock onto any detected object, mark it, then either follow it or await a command) and **Diver Detection** (Vision Lock specialized to human divers), a hardware-narrowed comparison of **Raspberry Pi vs. Jetson Nano**, a full breakdown of the required perception-pipeline outputs, a robustness plan against eight real-world underwater conditions, and a suggested end-to-end timeline.
**Relationship to prior reports:** This report **narrows and extends** `03-vision-ai-architecture-report.md` (which covers the broader vision-AI architecture question — edge vs. topside, YOLO family choice, general dataset strategy) specifically for the Vision Lock / diver-detection capability and specifically for the **Raspberry Pi vs. Jetson Nano** hardware question, per the team's latest research brief (`My Notes/Research - Thu-26-08-2026.md`). Nothing here contradicts report 03/04's established facts; where this report's hardware conclusion differs in emphasis from report 03's original Jetson **Orin** Nano pick, that difference is explained explicitly in Section 4, and report 03's Orin Nano recommendation is preserved as the upgrade/contingency path.
**Date:** August 2026

---

## 1. Executive Summary

**The headline finding, stated plainly first:** the classic/original **Jetson Nano is not a sound hardware choice to newly commit to in 2026.** NVIDIA's own product-lifecycle page lists the **Jetson Nano Developer Kit** — the version a student team would actually buy — under products that **have already reached End of Life**, and the underlying compute module, while nominally listed as available through January 2027, has already been swept up in NVIDIA's 2026 phase-out of LPDDR4-based Jetson modules, with reported price increases as steep as **101% (from roughly $99 to roughly $199)** on top of already-strained supply.[^1][^2][^3] This directly answers the "if the classic Jetson Nano is discontinued or hard to source, say so" instruction in the brief: **it effectively is**, as a new purchase, in August 2026.

**Recommendation, direct answer to "Raspberry Pi vs. Jetson Nano":** For Team Titan's actual situation — a team that **already has a Raspberry Pi 4 (8GB) wired in as the ROV's main computer today**, running the camera and talking to the Arduino Mega over serial (per `02-team-titan-status-report.md` §3.2–3.3) — the right choice is **Raspberry Pi, specifically an upgrade to Raspberry Pi 5 paired with a Raspberry Pi AI HAT+ (Hailo-8/8L, 13–26 TOPS) or AI HAT+ 2 (Hailo-10H, 40 TOPS)**, not the classic Jetson Nano. Three independent reasons converge on this:

1. **The classic Jetson Nano loses on availability/price alone**, independent of raw performance (see above and Section 4).
2. **Raspberry Pi is not a clean-sheet choice for this team — it's the platform already integrated.** Migrating from RPi4 to RPi5 keeps the same OS family, the same camera driver stack (`picamera2`), the same Python/serial bridge code to the Arduino Mega, and the same general toolchain the software sub-team already knows. Migrating to any Jetson means a new OS image (JetPack/L4T), a new accelerator toolchain (TensorRT/CUDA instead of Hailo's runtime), and re-validating the camera and serial-bridge code from scratch.
3. **A Hailo-accelerated Raspberry Pi 5 closes most of the raw-throughput gap** that plain CPU-only Raspberry Pi vs. Jetson comparisons show (see the benchmark table in Section 4.4), while staying inside a simpler, cheaper, better-documented-for-beginners toolchain than CUDA/TensorRT.

**Contingency, exactly as the brief asked for:** if Team Titan's ambitions grow past a single Vision-Lock/diver-detection model — i.e., toward the fuller NIOF-grade pipeline report 03 already scoped (simultaneous diver-tracking + dehazing + defect-detection at higher resolution) — then the right Jetson-family answer is **not** the classic Nano but the **Jetson Orin Nano (Super)**, which is exactly what report 03 already recommended for the broader architecture. This report does not overturn that; it clarifies that the "Jetson Nano" named in the team's new equipment shortlist should, in practice, be read as "Jetson Orin Nano" once you check current 2026 availability — the two are not interchangeable, and the brief's own instruction to flag a substitute if the original is hard to source is triggered here.

**Vision Lock, in one paragraph:** Vision Lock is not one model — it is a **pipeline of three cooperating pieces**: (1) a detector (YOLO11 or YOLO26, per report 03) that finds and classifies objects frame-by-frame; (2) a tracker (ByteTrack) that keeps the *same* detected object assigned the *same* ID across frames, even through brief gaps; (3) a small state machine that watches the tracker's output and decides, per frame, whether the system is `UNLOCKED`, `ACQUIRING`, `LOCKED`, or has just `LOST` its target — and, once `LOCKED`, whether to autonomously follow the target (only if it's moving *and* the operator has armed follow-assist) or to hold position and wait for an operator command. Section 5 builds this step by step, explaining every new concept in plain language along the way.

**Diver Detection, in one paragraph:** technically identical pipeline to Vision Lock, narrowed to a single class (`diver`), fine-tuned on the VDD-C dataset (~105,000 labeled diver frames, already confirmed real and accessible by report 04), and wired into the same PID-based control-bridge pattern the team's own `Software_Tasks.pdf` already scoped for diver tracking — with the follow-vs-wait decision biased toward safety (never auto-follow a human without an operator-armed assist mode). Section 6 builds this step by step.

**On the perception-pipeline outputs:** Section 7 explains, output by output, exactly how each of the twelve required fields — target class, bounding box, confidence, center coordinates, size/orientation, tracking ID, estimated movement, estimated distance, horizontal/vertical/distance error, lock status, and the high-level movement command — is technically computed, from which model stage, using which algorithm.

**On robustness:** Section 8 goes condition-by-condition (orientation, distance, lighting, occlusion, turbidity, color change, background clutter, camera movement) and explains, with cited technique names, *how* each is actually handled — not just that it should be.

**On the float device and power budget (per the notes' hint):** checked directly against `Software Tasks.pdf` (Part 1) and report 02's electrical audit. The float is confirmed to be a **fully separate, independently-run, non-AI device** (ESP32-based, own PID depth-hold loop, own ~22 W power draw) — it does **not** share the ROV's power budget and does **not** directly constrain the ROV's vision-AI hardware choice. It is, however, useful evidence in a different way: it proves the team can already ship a working, competition-legal, real-time closed-loop PID controller on cheap embedded hardware — which is exactly the control pattern Vision Lock's centering/servoing loop reuses (Section 5.4). Separately, the ROV's *own* existing power budget (275.8 W total, of which the current Raspberry Pi 4 + Arduino Mega draw only 12.5 W — see report 02 §3.2) has comfortable headroom for either an RPi5+Hailo upgrade (~8–12 W) or a Jetson Orin Nano contingency (7–25 W), well inside the 30 A/48 V tether-fuse ceiling MATE's rules impose (report 03 §5.1, ELEC-020P).

---

## 2. What changed from report 03, and why this report exists

Report 03 already made the core architectural call — run inference on the ROV, not topside; YOLO11/26 + ByteTrack; VDD-C + Brackish + DUO as the dataset stack — and report 04 validated it against the MATE manual and the FIFISH commercial reference. That work stands.

What's new in the team's latest brief (`My Notes/Research - Thu-26-08-2026.md`) is narrower and more specific than report 03's scope:

- **Vision Lock as a named, standalone capability** needing its own step-by-step build plan (not just "a YOLO+ByteTrack pipeline" as a line item).
- **Diver Detection recrafted specifically around Raspberry Pi vs. Jetson Nano** — a narrower hardware question than report 03's broader "Jetson Orin Nano vs. a topside GPU" framing.
- **A precise, fixed list of twelve pipeline outputs** that must each be explained technically.
- **A precise, fixed list of eight robustness conditions** that must each be addressed with concrete technique, not just named.
- **A full suggested timeline** covering both prior planned/completed work and the new AI-specific work.

This report supersedes report 03 **only** on the narrow hardware question (Raspberry Pi vs. Jetson Nano specifically) — see Section 4 for exactly how, and why the two reports remain consistent rather than contradictory. Everything else here builds on top of report 03/04's findings rather than replacing them.

---

## 3. Suggested Full Timeline

This timeline folds together three things: what report 02 already found is **done**, what report 02 found is **planned but not built**, and the **new** Vision-Lock/diver-detection work this report scopes. It's anchored to today's date (August 27, 2026) and to the MATE 2027 season's expected rhythm (per `01-mate-pioneer-competition-analysis.md` §0: 2026 Worlds already concluded June 25–27, 2026; the 2027 manual and registration window typically open around **December**, roughly six months ahead of the following June's World Championship — watch `materovcompetition.org/pioneer` for the exact 2027 date).

### 3.1 Status recap — what's already done vs. planned-but-not-built

| Track | Status | Source |
|---|---|---|
| Float hardware + firmware (MATE Task 4) | ✅ **Done** — ESP32 PID depth-hold, matches spec exactly | Report 02 §3.3, §4 |
| MATE documentation package (Tech Report, Safety Review, Spec Sheet, Corporate Responsibility, JSEA, SID) | ✅ **Done** | Report 02 §3.5 |
| ROV mechanical/electrical hardware | ✅ **Built and photographed**, 12 kg, 275.8 W budget | Report 02 §3.1–3.2 |
| ROV teleoperation code (joystick → thruster mixing) | ✅ **Done**, functional | Report 02 §3.3 |
| Part 2 — ROV control without AI (collision avoidance, PID station-keeping, VCCM/PCCM/HCCM cruise modes, path planning, DVL+gyro localization) | ❌ **Not built** — blocked on DVL hardware, which doesn't exist in the BOM yet | Report 02 §3.3, §6; Report 03 §2.1 |
| Part 3 — AI/control bridge (diver-coordinates → motor command; defect → position tagging) | ❌ **Not built** — depends on Part 2 and Part 4 | Report 02 §6 |
| Part 4 — AI models (Vision Lock, Diver Tracking, Dehazing, Defect Detection) | ❌ **Not built** — no code, datasets, or trained models found anywhere | Report 02 §3.4, §6 |
| MATE Task 1–3 mission-specific tooling (photogrammetry, crab-ID, micropile install) | ❌ **No evidence found** | Report 02 §4 |

**Reading this straight:** the AI/vision track (this report's subject) is currently at zero built code — a "planning-stage-only" track, per report 02. That's the honest starting line for the timeline below.

### 3.2 Phased timeline

Each phase lists a rough duration; treat these as planning estimates for a part-time student team, not hard deadlines. Phases can overlap where noted.

| Phase | Calendar window (from Aug 27, 2026) | Work | Depends on |
|---|---|---|---|
| **P0 — Hardware decision & procurement** | Weeks 1–2 (through mid-Sep 2026) | Decide RPi5 + AI HAT+/HAT+2 vs. Jetson Orin Nano Super per Section 4; order hardware (expect **shortage-driven lead times and elevated 2026 pricing on both families** — order early); choose and order a camera module (still an open decision per report 03 §9); set up JetPack or Raspberry Pi OS + Ultralytics environment on a team laptop for baseline development | None — can start immediately |
| **P1 — Dataset acquisition & annotation pipeline** | Weeks 1–4 (parallel with P0) | Download VDD-C, Brackish, DUO/URPC (report 03 §4); download/prepare UIEB for the dehazing sub-task; set up Roboflow or CVAT for the team's own footage; **start collecting the team's own pool footage immediately** — don't wait for hardware to arrive | None — can start immediately |
| **P2 — General Vision Lock, baseline model (cloud/laptop)** | Weeks 3–7 (mid-Sep–late Oct 2026) | Fine-tune COCO-pretrained YOLO11n/YOLO26n on Brackish+DUO for general object Vision Lock; integrate ByteTrack via `model.track()`; build and bench-test the lock/acquire/follow/lost **state machine** (Section 5) entirely on a laptop webcam or recorded pool footage first — no ROV hardware needed yet | P1 |
| **P3 — Diver Detection model** | Weeks 5–9 (overlaps P2) | Fine-tune a single-class (`diver`) YOLO model on VDD-C + supplemental Roboflow diver set + team pool footage; validate against VDD-C's held-out test split; this can train in parallel with P2 on the same cloud GPU budget | P1 |
| **P4 — Edge deployment & optimization** | Weeks 8–12 (Nov 2026) | Export trained models to the target hardware's runtime — **NCNN or Hailo `.hef` for Raspberry Pi 5**, or **TensorRT engine for Jetson Orin Nano** (contingency path); benchmark real on-device FPS (Section 4.4 gives expected ranges); quantize as needed | P0, P2, P3 |
| **P5 — Robustness pass** | Weeks 10–14 (overlaps P4) | Apply the augmentation/preprocessing techniques in Section 8 (turbidity simulation, CLAHE, color correction, mosaic/occlusion augmentation, motion-blur augmentation); retrain and re-validate; this is iterative, not a one-shot step | P2, P3 |
| **P6 — Control-bridge integration** | Weeks 12–16 (Dec 2026) | Wire the twelve outputs (Section 7) into a PID-based control bridge (Section 5.4/6.4), reusing the same PID pattern the float already proves out; **note the same blocking dependency report 03/04 already flagged**: true DVL-based standoff-distance holding cannot be finished until DVL hardware is acquired (Part 2 gap) — build the sonar-altimeter or size-proxy fallback described in Section 7.8 in the meantime, don't block the whole pipeline on DVL | P4, and (partially) the Part 2 DVL gap — see note |
| **~Dec 2026 — MATE 2027 registration window (expected)** | — | Watch `materovcompetition.org/pioneer` for the 2027 manual; confirm whether Vision Lock/diver-follow behavior is still governed the same way as the 2026 rules report 04 already checked (autonomous/AI-assisted behavior was confirmed allowed during scored runs — re-verify against the 2027 manual once published, rules can change year to year) | External — MATE's schedule |
| **P7 — Waterproofing & thermal validation** | Weeks 16–20 (Jan 2027) | Pot/seal the chosen compute module and camera in the housing; run sustained full-load thermal tests **in water**, not just air (report 03 §2.5, §8 Phase 5); validate real power draw against the ROV's actual bus | P0, P4 |
| **P8 — Pool integration testing** | Weeks 18–24 (Jan–Feb 2027) | Full in-water test: detection accuracy, tracking stability, lock/follow behavior with real thrusters engaged, link-degradation fallback behavior, PID gain tuning for the vision-based loop specifically (it needs different gains than a DVL-based loop) | P6, P7 |
| **P9 — NIOF field validation** | Weeks 22–28 (Feb–Mar 2027) | Repeat validation in open-water/field conditions once available — natural light variability, real marine life, worse visibility than pool; this is where the turbidity/dehazing robustness work in Section 8 earns its keep | P8 |
| **P10 — Documentation & competition readiness** | Weeks 26–32 (Mar–Apr 2027) | Update the Technical Report and Spec Sheet to describe the new AI subsystem (cost, power, behavior); disclose AI use per MATE's AI-use policy (already confirmed required by report 04, Part 4 p.99); write the operator runbook; train pilots on lock/follow-assist controls and every fallback behavior | P8, P9 |
| **Competition window (2027 Worlds, expected)** | ~Jun 2027 (exact date TBD by MATE) | Run at regional/Worlds | All above |

**Net honest assessment:** this is roughly a **6–8 month runway** from a standing start (today) to a competition-ready, field-tested Vision Lock + diver-detection system, assuming steady part-time student effort and no major hardware delays. The single biggest external risk to this schedule is **2026's Jetson/Raspberry Pi supply and pricing volatility** (Section 4.2–4.3) — order hardware in Phase P0, not later, precisely because lead times and prices have both been moving against buyers all year.

---

## 4. Hardware: Raspberry Pi vs. Jetson Nano (with contingency)

### 4.1 Direct answer to the question asked

The brief asks for a **direct, non-dodging comparison of Raspberry Pi vs. Jetson Nano specifically**, plus an explicit call-out if the classic Jetson Nano turns out to be hard to source, with a named substitute. Here it is, both halves:

**Is the classic Jetson Nano discontinued/hard to source in 2026? Yes, functionally.** NVIDIA's own official Jetson Product Lifecycle page lists the **Jetson Nano Developer Kit** — under the heading "The following Jetson Developer Kits have reached End of Life" — directly alongside the Jetson TX1/TX2/Xavier NX/AGX Xavier dev kits.[^1] The underlying **Jetson Nano production module** (for teams building a custom carrier board rather than using the beginner-friendly dev kit) is separately listed as "available through January 2027," but that's a different, harder path for a student team than buying the plug-and-play dev kit most tutorials assume.[^1] On top of that, 2026 saw NVIDIA accelerate end-of-life timelines across its older LPDDR4-based Jetson lineup due to a global DRAM shortage, and reporting from CNX Software and Hardware Busters documents a Jetson Nano module price increase of roughly **101%, from about $99 to about $199**, as part of an across-the-board Jetson price hike in mid-2026.[^2][^3] Put together: the thing a team would actually buy (the dev kit) is EOL, and the thing that technically remains orderable (the bare module) got dramatically more expensive during the same shortage that pushed the Raspberry Pi 5's own price up (Section 4.3). **This is exactly the "discontinued or hard to source" scenario the brief asked us to flag explicitly, with a citation.**

**Given that, does Raspberry Pi still win the comparison on its own merits, or only by default?** Both — see the reasoning in Section 1 and the benchmark data in 4.4. Raspberry Pi wins on (a) what the team already has integrated, (b) toolchain simplicity, and (c) current sourcing reality; a Hailo-accelerated Raspberry Pi 5 also closes enough of the raw-performance gap that the "by default" framing undersells it.

**Named substitute for the Jetson family, per the brief's instruction:** the **Jetson Orin Nano (Super)** — the same board report 03 already recommended for the full multi-model pipeline. It is current, in production, and its price ($399 as of July 2026, after NVIDIA's own lineup-wide increase) is now the honest going rate for a *new* Jetson purchase in 2026, not a legacy price that's about to evaporate.[^4][^5]

### 4.2 Why this matters more than it might first appear

A team searching "Raspberry Pi vs Jetson Nano" today will find a large body of older tutorials, benchmark articles, and forum comparisons written between 2019 and roughly 2023, when the classic Jetson Nano was NVIDIA's actively-sold entry-level AI board and the comparison was a live, current one. Following that older guidance in 2026 without checking current sourcing would lead the team to spec a board that's no longer meaningfully purchasable new — a real risk for a rookie team's BOM planning. This is why the comparison needs to be re-run for 2026 specifically, not answered from general knowledge.

### 4.3 Current pricing and availability snapshot (August 2026)

| Item | 2026 price/status | Source |
|---|---|---|
| Jetson Nano Developer Kit (classic) | **Reached End of Life** per NVIDIA's own lifecycle page; remaining retailer stock only, no longer in regular production | NVIDIA Jetson Product Lifecycle[^1] |
| Jetson Nano production module (classic) | Nominally "available through January 2027," but price reported up **~101% (≈$99 → ≈$199)** amid 2026's LPDDR4 shortage-driven Jetson phase-out | CNX Software[^2], Hardware Busters[^3] |
| Jetson Orin Nano Super Developer Kit (8 GB) | **$399** as of July 2026 (was $249 at Dec 2024 launch) — part of an up-to-101% price increase across the whole Jetson lineup | Hardware Busters[^3], CNX Software[^6], Tom's Hardware context[^7] |
| Raspberry Pi 4 (8 GB) | **Already owned and integrated** by Team Titan as the ROV's current main computer | Report 02 §3.2 |
| Raspberry Pi 5 (8 GB) | Rose from **$80 (Nov 30, 2025) → $95 (Dec 1, 2025) → $125 (Feb 2, 2026) → $175 (April 2026)**, driven by the same LPDDR4 DRAM shortage | Tom's Hardware[^7], Raspberry Pi Foundation news[^8] |
| Raspberry Pi 5 (16 GB) | Reached **$205** by mid-2026 — over 70% above original MSRP | Tom's Hardware[^7] |
| Raspberry Pi AI HAT+ (Hailo-8/8L) | 13 TOPS or 26 TOPS variants; requires Raspberry Pi 5 (PCIe interface) | Raspberry Pi docs[^9] |
| Raspberry Pi AI HAT+ 2 (Hailo-10H) | **$130**, launched Jan 15, 2026; 40 TOPS INT4 (~equivalent CV throughput to the 26 TOPS AI HAT+); 8 GB onboard RAM; also requires Raspberry Pi 5 | Raspberry Pi Foundation news[^10] |

**Important consequence for Team Titan specifically:** every Raspberry Pi AI accelerator HAT connects over PCIe, which only the **Raspberry Pi 5** has — the team's *current* Raspberry Pi 4 cannot use an AI HAT.[^9] So "stay on Raspberry Pi" for the accelerated path still means **buying a Raspberry Pi 5**, not simply reusing the RPi4 already in the ROV. That's a real cost, but it is still a same-ecosystem upgrade (same OS, same Python/camera/serial code family) rather than a full platform migration, and at $175–305 (RPi5 + HAT) it remains cheaper than a Jetson Orin Nano Super at $399, before even counting the toolchain-switching cost.

### 4.4 Performance comparison (what the numbers actually say)

This section deliberately separates **raw published/community benchmark numbers** from the **verdict**, because report 03's own methodology principle applies here too: validate on the team's actual hardware and actual footage before treating any benchmark as final.

| Platform | Reported inference performance | Power draw | Notes |
|---|---|---|---|
| Raspberry Pi 5 (CPU only, no accelerator), YOLO26n via NCNN export | ~67 ms/image ≈ **~15 FPS** at 640×640, mAP50-95(B) 0.478 | 5–10 W typical | Ultralytics' own official benchmark, most favorable export format tested (NCNN beats ONNX/OpenVINO/TorchScript/etc. on Pi)[^11] |
| Raspberry Pi 4 (CPU only), lightweight detector (TFLite, SSD-class model) | ~24.6 FPS reported in one comparison study (smaller/simpler model than YOLO-nano — not directly the same workload) | ~5–7 W | Community benchmark; treat as a rough class-of-performance indicator, not a YOLO11/26-equivalent figure[^12] |
| Classic Jetson Nano (quantized detector, TensorRT INT8) | **~38 FPS at 46.3% mAP** | **5.1 W** | Academic edge-device benchmark (quantized SSD-class model)[^13] |
| Classic Jetson Nano, raw GPU compute | 230 GFLOPS | ~7 W | Community benchmark[^14] |
| Jetson Orin Nano 8 GB, YOLOv11 + tracking (TensorRT) | **16–17 FPS** at extended (~100 m) detection range for person detection+tracking | 7–25 W depending on power mode | NVIDIA developer forum benchmark; different workload profile (long-range, higher-resolution) than the small-object nano-detector numbers above, so not directly comparable FPS-for-FPS[^15] |
| Raspberry Pi 5 + Hailo AI HAT+ (13–26 TOPS) or AI HAT+ 2 (40 TOPS) | Not independently re-benchmarked for this report; Hailo's accelerator class is designed to bring Pi5 detector throughput into a similar practical FPS band as an entry Jetson for single-model YOLO-nano-class workloads — **validate directly on Team Titan's own trained weights before relying on vendor throughput claims** | Accelerator adds a few extra watts on top of the Pi5's own 5–10 W | Raspberry Pi Foundation product page[^9][^10] |

**Directionally, several independent comparison write-ups from 2026 claim the Jetson Orin Nano is roughly 15–36× faster than a bare (unaccelerated) Raspberry Pi 5 on heavier inference workloads, and one source claims a similar large multiple for Jetson-family boards generally vs. Raspberry Pi.**[^16] These are vendor-adjacent or blog-style comparisons, not independently reproduced benchmarks on Team Titan's own model — cited here for completeness and to be transparent about the scale of the gap the team would be trading away by not choosing Jetson, but **should be re-validated on the team's actual fine-tuned diver-detection weights once hardware is in hand (Phase P4 in Section 3), exactly as report 03 already recommends doing for the YOLO11-vs-YOLO26 choice.**

**What this means for Vision Lock/diver detection specifically:** the target frame rate for a single-camera, single-class (or small multi-class) diver/object lock-and-track loop is modest — on the order of **10–15 FPS is enough** for a PID-based centering loop tracking a human-scale target at ROV speeds (this is well below the ~180+ FPS INT8 headroom report 03 found on a Jetson Orin Nano, and also below what even an unaccelerated Raspberry Pi 5 already delivers via NCNN per the table above). The performance gap between Raspberry Pi and Jetson matters much more for report 03's *fuller* NIOF-grade pipeline (multiple simultaneous models at higher resolution) than it does for this report's narrower Vision-Lock/diver-detection scope — which is a second, independent reason a Hailo-accelerated Raspberry Pi 5 is an appropriate, not just a cost-driven, choice for this specific capability.

### 4.5 Ecosystem and integration fit (the argument beyond raw FPS)

| Factor | Raspberry Pi 5 (+ AI HAT) | Jetson Orin Nano (contingency) |
|---|---|---|
| Team's existing familiarity | **High** — RPi4 already integrated, `picamera2` camera code, Python/serial bridge to Arduino Mega already exists (report 02 §3.3) | **None yet** — new OS (JetPack/L4T), new toolchain |
| Toolchain for deployment | NCNN (pure CPU) or Hailo Dataflow Compiler/HailoRT (accelerated) — Ultralytics has first-class NCNN export support[^11] | TensorRT via JetPack SDK — the path report 03 already scoped in detail (report 03 §6, §8 Phase 3) |
| Camera ecosystem | Native Raspberry Pi Camera Module (CSI), well documented for underwater housings via existing hobbyist community | CSI or USB, per report 03's open camera decision (§9) |
| Power (with accelerator) | ~8–15 W (Pi5 + Hailo HAT) | 7–25 W (Orin Nano Super power modes) |
| Cost (single unit, 2026 prices) | ~$175 (Pi5 8GB) + $70–130 (HAT) ≈ **$245–305** | **$399** |
| Multi-model headroom (defect detection + dehazing + diver tracking simultaneously) | Limited — one Hailo accelerator is sized for roughly one YOLO-nano-class model at a time with margin | **Strong** — this is why report 03 picked it for the full pipeline |
| Sourcing risk in 2026 | Real, but easing (Pi Foundation is actively shipping and communicating price changes rather than discontinuing) | Real — same DRAM shortage, but Orin Nano is NVIDIA's current-generation product, not an EOL one |

**Bottom line recommendation, restated once more for clarity:** build **Vision Lock and diver detection on a Raspberry Pi 5 + Hailo AI HAT (or AI HAT+ 2)**, upgrading from the team's current Raspberry Pi 4. If and when Team Titan wants to run report 03's fuller multi-model NIOF pipeline simultaneously, budget for a **Jetson Orin Nano (Super)** as the upgrade path — not the classic Jetson Nano, which is no longer a sound purchase. This keeps the present report and report 03 fully consistent rather than contradictory.

---

## 5. Vision Lock — step-by-step implementation plan

### 5.1 What Vision Lock actually is (plain-language explanation)

Start from what the team's own notes describe: *"whenever the ROV sees an object, it can lock at it, mark it, and either follow it or take some action from the controlling team."* Broken into plain terms, Vision Lock needs to do four things, in order, every single video frame:

1. **Notice.** Look at the current camera frame and answer: is there anything in it that I recognize?
2. **Mark.** If yes, draw a box around it, say what it is, and say how confident I am.
3. **Keep track.** If I saw the same thing last frame too, remember that it's the *same* object, not a new one — give it a persistent ID.
4. **Decide.** Once I'm confident I've got a stable, real lock (not a one-frame flicker), decide: is this a target I'm allowed to follow automatically, and is it moving? If so, follow it. If not — or if the operator hasn't armed auto-follow — hold the lock, show the operator what I found, and wait for their command.

Each of those four steps corresponds to a distinct, well-understood piece of technology. Vision Lock isn't a single new algorithm to invent — it's these four pieces wired together correctly, plus a small amount of new "glue" logic (the state machine in 5.3) that doesn't exist as an off-the-shelf library.

### 5.2 Step 1 & 2 — Notice and Mark: the detector

This step is a **YOLO object detector**, exactly as report 03 already specified: **YOLO11** (nano or small variant) as the production baseline, with **YOLO26** as a pilot upgrade once the pipeline is stable (report 03 §3). No change to that recommendation here — it applies equally to Vision Lock's general-object case and to the diver-detection specialization in Section 6.

**How a YOLO detector "notices" something, explained simply:** the model doesn't scan the image looking for objects the way a person would. Instead, it divides the image into a grid and, for every location in that grid, asks three questions simultaneously: *"Is there an object centered near here? If so, what class is it, and exactly what box (position + width + height) would contain it?"* Modern YOLO versions (11 and 26) are **anchor-free**, meaning they don't need a pre-defined library of "typical object shapes" to compare against — they regress the box coordinates directly. This is why the detector's raw output is naturally already close to several of the twelve required outputs (class, box, confidence, center) — see Section 7 for exactly how each is read off.

**Training this step, concretely:**
1. Start from **COCO-pretrained weights** (already-trained on ~80 everyday object classes) rather than training from a blank slate — this transfer-learning shortcut, already recommended in report 03 §4.3, gives the model a strong general "what does an object look like" prior before it ever sees an underwater image.
2. Fine-tune on **Brackish** (general underwater objects: fish, crab, shrimp, jellyfish, starfish) and **DUO/URPC** (fisheries species: sea cucumber, urchin, scallop, starfish) — both already confirmed real, accessible, native-YOLO-format datasets by report 04.
3. Do a final, shorter fine-tuning pass on the **team's own pool/field footage**, annotated in-house (Roboflow or CVAT) — this domain-matching step improves real-world accuracy more than adding more generic public data (report 03 §4.3).
4. Train on a cloud/laptop GPU (Colab, Kaggle), not the target edge board — the edge board is for *inference*, not training (report 03 §4.3, unchanged here).

### 5.3 Step 3 — Keep track: the tracker and the ID it assigns

A detector alone re-solves "what's in this frame" from scratch every frame, with no memory. If the same fish is in frame 1 and frame 2, the detector doesn't inherently know they're the same fish — it might even call them "Detection #1" and "Detection #2" with no relationship between them. **Tracking is the layer that adds memory across frames.**

**ByteTrack, explained simply:** ByteTrack keeps a small internal model, for every object it's currently tracking, of "where do I expect this object to be in the *next* frame, based on where it's been recently and how fast it was moving." This prediction comes from a **Kalman filter** — a standard, well-understood algorithm for estimating a moving object's next position from noisy past observations. When the new frame's detections come in, ByteTrack matches each one to its nearest *predicted* track (using how much the boxes overlap — Intersection-over-Union, or IoU) rather than starting fresh. If a new detection matches an existing track well, it keeps that track's ID. If nothing matches, a new ID is created. ByteTrack's specific innovation (relative to older trackers like DeepSORT) is that it does this matching in **two passes** — first with high-confidence detections, then a second pass that also considers *low*-confidence detections that a naive pipeline would have thrown away — which is exactly what makes it more resilient to a diver or object briefly going blurry, partially out of frame, or dimly lit for a frame or two, without immediately losing the lock. This is also why report 03 picked ByteTrack over DeepSORT: DeepSORT adds a second neural network (an appearance re-identification model) purely to help with this same matching problem, which costs extra compute that a Kalman-filter-plus-IoU approach doesn't need (report 03 §3.2). Ultralytics ships ByteTrack built in via `model.track()`, so no separate integration project is required.

### 5.4 Step 4 — Decide: the Vision Lock state machine (the genuinely new piece)

This is the part that doesn't come pre-built in any library — it's the small amount of glue logic that turns "a detector plus a tracker" into "Vision Lock" as the team's notes describe it. It is a **state machine** — the same core concept the team's own float firmware already uses successfully for its dive-sequence logic (`Software_Tasks.pdf`, Part 1, §3: "a way for the code to remember which step we're currently on, and move to the next step once a specific condition is met"). Vision Lock's state machine has four states:

- **`UNLOCKED`** — no confident, stable track currently exists. This is the default/idle state.
- **`ACQUIRING`** — a track has just appeared with a confidence above the detection threshold, but hasn't yet been stable for long enough to trust. Require **N consecutive frames** (e.g., 8–10 frames, tunable) of the *same* track ID staying above the confidence threshold before promoting it to `LOCKED`. This debounce step is what prevents a single flickering false-positive detection from being treated as a real lock.
- **`LOCKED`** — the system has a confirmed, stable target. This is the state where the twelve outputs in Section 7 are actively computed and published, and where the follow-vs-wait decision (below) is made every frame.
- **`LOST`** — the tracked ID disappeared (occlusion, target left frame, confidence dropped). Rather than instantly snapping back to `UNLOCKED` (which would, e.g., cause the ROV to immediately abandon a diver who's simply passed briefly behind a rock), hold in `LOST` for a short **grace period** (a few seconds, tunable) during which the last known position/heading is retained and the ROV holds its current position rather than lunging toward stale coordinates — this exact behavior is already specified in report 03 §7 ("on lost track... hold current position for a short grace period rather than lunging toward the last known offset"), reused here unchanged. If the track reappears within the grace period (ByteTrack's own short-term re-association, or a fresh detection at a plausible nearby position), return to `LOCKED`. If the grace period expires, return to `UNLOCKED` and hand control fully back to the operator.

**The follow-vs-wait decision, once `LOCKED`** (this is the direct implementation of the notes' "either follow it or take some action from the controlling team, based on what it identified" requirement):

```
if state == LOCKED:
    if target_class in AUTO_FOLLOW_ALLOWED_CLASSES
       and estimated_movement > MOVEMENT_THRESHOLD
       and operator_has_armed_follow_assist:
        mode = FOLLOW        # engage the PID-based centering/standoff loop (Section 5.5 / 6.4)
    else:
        mode = HOLD_AND_WAIT # hold position, display target info + class + confidence to operator,
                              # await an explicit operator command (e.g. "follow", "inspect", "ignore")
```

This is a deliberate, safety-conscious design choice, not an arbitrary one: it means Vision Lock **never** silently starts chasing something on its own just because it recognized it — auto-follow requires *both* that the target is actually moving *and* that a human operator has explicitly armed follow-assist mode beforehand (mirroring the "Safety mode" joystick-button pattern the team's own `Software_Tasks.pdf` already flags as a need, and consistent with MATE competition norms and basic safety practice — report 03 §7).

### 5.5 Turning the lock into motion — the control bridge

Once `LOCKED` and in `FOLLOW` mode, the tracked target's pixel-space position and size need to become actual thruster commands. This is **image-based visual servoing (IBVS)**: rather than trying to fully reconstruct the target's 3D position in space (which is unreliable from a single camera — depth-along-the-viewing-axis estimates from monocular vision have high variance, a well-documented limitation in the visual-servoing literature[^17]), IBVS works directly in image coordinates — keep the target's bounding-box center as close as possible to the image center, using the *pixel offset itself* as the error signal fed into a PID controller. This is exactly the same PID pattern already planned for the float's depth-hold loop and for the ROV's future DVL-based station-keeping loop (`Software_Tasks.pdf`, Part 2, §2) — same control-theory pattern, different error source (image-space offset instead of a physical sensor offset), as report 03 §7 already establishes. Section 7.9–7.13 gives the exact per-output computation; this section is the conceptual bridge that ties detector → tracker → state machine → control loop into one coherent system.

---

## 6. Diver Detection — step-by-step implementation plan

Diver Detection is **Vision Lock, specialized**. Every mechanism in Section 5 — the detector, ByteTrack, the four-state state machine, the IBVS control bridge — applies unchanged. What's different is narrower and specific:

### 6.1 What's different from general Vision Lock

1. **Single class, not many.** The model is trained (or fine-tuned) to recognize one thing well — `diver` — rather than splitting its capacity across six or more general underwater object classes. A single-class model is both more accurate at that one task and lighter to run, which matters directly for the Raspberry Pi/Hailo throughput budget from Section 4.4.
2. **Dataset is diver-specific.** **VDD-C (Video Diver Dataset)**, from the University of Minnesota's Interactive Robotics and Vision Lab, is the primary training set: ~100,000+ annotated frames of real divers in pool and open-water (Caribbean) footage, released free for research use, with labels available directly in **YOLO format** — no conversion step needed.[^18] This matches exactly what the team's own `Software_Tasks.pdf` (Part 4, §2) already proposed as the starting dataset, and report 04 already independently confirmed it as real and accessible. Because the source footage is video (not independent still images), the frames are **temporally sequential** — useful for the team if they later want to experiment with video-aware (not just single-frame) detection approaches, though a standard frame-by-frame YOLO detector is sufficient for this project's scope.
3. **Safety-biased follow logic.** Per Section 5.4's decision logic, `diver` should sit in the `AUTO_FOLLOW_ALLOWED_CLASSES` set **only** when the operator has explicitly armed follow-assist — never as a silent default — precisely because the target is a human being in the water, not a competition prop.

### 6.2 Step-by-step build plan (diver-specific)

1. **Data:** download VDD-C's `images.zip` + `yolo_labels.zip` subset (the YOLO-native portion; the full 60+ GB TFRecord package is not needed — report 03 §4.1 already made this call and it's reused here). Supplement with a smaller Roboflow-hosted "underwater-divers" set (~900 images, CC BY 4.0) for visual diversity if the team's pool/testing conditions look different from VDD-C's source footage (report 03 §4.1). Begin collecting Team Titan's own pool footage of a diver (or a snorkeling stand-in during early testing) as early as possible — domain-matched footage from the team's actual test environment matters more for final accuracy than dataset size alone.
2. **Annotate** a first batch of the team's own frames (Roboflow or CVAT), focused especially on hard cases VDD-C may underrepresent: the diver at the edge of frame, partially occluded by bubbles/gear, at the specific lighting/turbidity levels of the team's own pool or NIOF field site.
3. **Train:** fine-tune COCO-pretrained YOLO11n (or YOLO26n) on VDD-C + the supplemental set, then a short final pass on the team's own annotated frames — same transfer-learning sequence as Section 5.2, applied to the single `diver` class.
4. **Evaluate on hard cases explicitly**, not just average accuracy: diver far from camera, diver in low light, diver partially out of frame, multiple divers simultaneously in frame (in which case: pick the highest-confidence/nearest track, and flag the ambiguity to the operator rather than silently guessing — report 03 §7, reused here). This matches the team's own `Software_Tasks.pdf` (Part 4, §2) instruction to explicitly test "hard cases (distant diver, weak lighting)."
5. **Track:** wire the trained detector into ByteTrack exactly as in Section 5.3 — no diver-specific changes needed here, ByteTrack's IoU+Kalman approach is class-agnostic.
6. **Bridge to control:** implement the IBVS loop from Section 5.5, with the specific addition of a **standoff-distance hold** (don't just center the diver — also maintain a safe following distance). Report 03 §7 already flags the correct approach and its current blocker: cross-check bounding-box size against a real distance sensor (DVL forward beam, or — new in this report, see Section 7.8 — a dedicated altimeter/echosounder) rather than trusting box size alone, but **this DVL cross-check is not implementable today** because Team Titan has no DVL hardware yet (report 02 §3.2, report 03 §2.1 correction). Use the sonar-altimeter or size-only fallback from Section 7.8 until DVL lands or a dedicated altimeter is added to the BOM.

### 6.3 Behavior specification (unchanged from report 03 §7, restated here for completeness)

On detecting a diver: (1) alert the operator (visual, optionally audible); (2) only engage follow-assist on deliberate operator arm — never silently; (3) maintain standoff distance via the best available distance signal (Section 7.8), not bounding-box size alone; (4) on lost track, hold position for the grace period described in Section 5.4 rather than lunging toward stale coordinates; (5) if the diver is moving faster than the ROV's max speed, cap commanded thrust rather than attempting to "catch up" aggressively, and let the operator take over.

### 6.4 Why this is where the hardware choice bites hardest

Diver detection is the one capability in this whole report where getting the false-negative rate down matters more than almost anything else — a missed diver-in-frame detection is worse than a missed fish detection. That pushes toward wanting the highest-confidence, most robust model the hardware budget allows, which is exactly why Section 8's robustness techniques (especially turbidity handling, Section 8.5, and lighting robustness, Section 8.3) matter more for this specific sub-task than for general Vision Lock — and why, if the team's testing shows a single Hailo-accelerated Raspberry Pi 5 doesn't leave enough throughput margin to run the diver detector *and* a dehazing pre-processing pass *and* ByteTrack simultaneously at an acceptable frame rate, the Jetson Orin Nano contingency from Section 4 is the right next step rather than trying to squeeze further optimization out of the Pi path indefinitely.

---

## 7. Output schema — how each required output is technically computed

The brief specifies exactly twelve outputs the perception pipeline must produce. Each is addressed here individually: what it is, and precisely which pipeline stage and algorithm computes it.

### 7.1 Target class
Produced directly by the YOLO detector's classification branch: for each candidate detection, the model outputs a probability distribution over the trained class set (e.g., `diver`, `fish`, `crab`, `pipe`, ...), and the highest-probability class above the confidence threshold is reported as the target class. For the diver-detection specialization (Section 6), this collapses to a single class (`diver`) vs. background.

### 7.2 Bounding box or segmentation mask
The YOLO detection head regresses a box directly — in modern anchor-free YOLO (11/26), each grid location predicts box parameters (center offset, width, height) relative to that location, decoded at inference time into absolute pixel coordinates `(x, y, w, h)`. This satisfies the requirement without needing a segmentation model. A **segmentation mask** is not required for this project's scope (a bounding box is sufficient for both Vision Lock's centering logic and diver-follow behavior) but remains available as a future option via Ultralytics' YOLO-SEG variant if the team later wants pixel-precise masks (e.g., for a defect-outline visualization) — not recommended now, as it adds compute the core lock/follow task doesn't need (consistent with report 03 §3.1's assessment of YOLO-SEG for this project).

### 7.3 Detection confidence
The product of the model's **objectness score** (how confident it is that *something* is there at all) and the **class probability** (how confident it is about *which* class), both produced directly by the detection head in the same forward pass as the box. This combined score is what's compared against the acceptance threshold (e.g., 0.4–0.5, tunable) before a detection is considered valid at all, and is also what the `ACQUIRING`→`LOCKED` promotion in Section 5.4 checks for stability across consecutive frames.

### 7.4 Target centre coordinates
Computed arithmetically from the bounding box: `center_x = x + w/2`, `center_y = y + h/2` in pixel coordinates (modern anchor-free YOLO architectures often predict the center directly rather than needing this derived, but the result is equivalent either way). This is the value directly consumed by the horizontal/vertical image-error calculations in 7.9–7.10.

### 7.5 Target size or orientation
**Size:** the box's width and height (`w`, `h`) from 7.2, used both as a proxy for relative distance changes (a shrinking box suggests the target is receding) and as an input to the size-based distance fallback in 7.8. **Orientation:** not needed as a full pose estimate for this project's single-class diver/general-object lock-on use case (a bounding box has no inherent orientation) — if a future task needs orientation (e.g., aligning to an elongated pipe or ship-hull section for defect inspection), this would require either an **oriented bounding box (OBB)** model variant or a lightweight added step (e.g., PCA-based major-axis estimation on a segmentation mask) — noted here as a documented future extension, not part of the current scope, consistent with report 03 §3.1's assessment that OBB/pose variants aren't needed for this project today.

### 7.6 Tracking ID
Assigned and maintained by **ByteTrack** (Section 5.3): each track carries a persistent integer ID, matched frame-to-frame via Kalman-filter position prediction plus IoU-based association, including ByteTrack's two-pass matching that also considers low-confidence detections to survive brief blur/occlusion/lighting dips without immediately dropping the ID.

### 7.7 Estimated target movement
Derived from the same Kalman filter that ByteTrack already maintains internally for each track: the filter's state includes not just estimated position but estimated **velocity** (rate of change of position) in image-space pixels per frame, which converts to a directional "moving left/right/up/down/toward/away" signal directly, and — once a real-world distance estimate is available (7.8) — into an approximate real-world lateral speed via similar-triangles geometry (angular rate × distance ≈ lateral velocity). This is also the value the `FOLLOW` vs. `HOLD_AND_WAIT` decision (Section 5.4) checks against `MOVEMENT_THRESHOLD`.

### 7.8 Estimated target distance (if available)
This output is explicitly qualified "if available" in the brief, and for good reason: monocular vision alone is a genuinely unreliable distance sensor, especially underwater. Three tiers, in order of preference, matching report 03's own stated preference for sensor-fused distance over vision-only estimates (report 03 §7):

1. **Best: a dedicated acoustic sensor.** An echosounder/altimeter such as the Blue Robotics Ping Sonar (a low-cost, purpose-built underwater distance sensor, ~100 m range) or the forward-beam of a DVL if/when Team Titan acquires one, gives a direct, reliable distance-to-nearest-object reading independent of vision.[^19] This is the same sensor class the FIFISH commercial reference product uses for its own "Distance/Altitude Lock & Track" feature (report 04, guardrail 5) — vision-only lock is a reasonable approximation of it, not a full replacement.
2. **Fallback: monocular depth estimation.** If no acoustic distance sensor is fitted, a lightweight monocular depth network such as **UDepth** — designed specifically for underwater scenes, using a MobileNetV2 backbone with a Transformer-based refinement stage, reported to run at 51.5 FPS for its coarse depth-projection stage on a Jetson TX2-class board[^20] — can produce an approximate depth map that the target's pixel region can be sampled against for a rough distance estimate.
3. **Weakest, but zero-hardware: bounding-box-size proxy.** Using a calibrated size-vs-distance curve (built from a known reference object size — e.g., an average human diver's shoulder width or the FIFISH-style 10 cm laser-scaler concept, though Team Titan has no laser scaler) to infer rough distance from how large the target's box is in the frame. This is the noisiest option and should be treated as a last resort, exactly as report 03 flags (§7): "size alone is unreliable as a distance proxy."

When none of the three is confidently available, the pipeline should report **distance: unavailable** explicitly rather than fabricating a number — this is what "if available" in the brief is asking the design to handle honestly.

### 7.9 Horizontal image error
`horizontal_error = (target_center_x - image_center_x) / (image_width / 2)`, normalized to roughly `[-1, +1]` (or left in raw pixels if the PID gains are tuned for pixel units instead). This is the textbook **image-based visual servoing** error term (Section 5.5) — the literature on IBVS-based following explicitly frames the control objective as "keep the observed bounding box centered in the camera image," using this exact pixel-offset quantity rather than an explicit 3D lateral-position estimate.[^17] It becomes the input error to the yaw/lateral-thrust PID loop.

### 7.10 Vertical image error
Same formula as 7.9, on the y-axis: `vertical_error = (target_center_y - image_center_y) / (image_height / 2)`. Feeds the vertical-thruster PID loop.

### 7.11 Distance error
`distance_error = estimated_target_distance - desired_standoff_distance`, using whichever tier of 7.8 is currently available. Feeds the forward/reverse-thrust PID loop that holds the diver-follow standoff distance described in Section 6.3. When distance is `unavailable` (7.8), this loop should be disabled/held-neutral rather than fed a fabricated error.

### 7.12 Target-lock status
Directly the current state of the Vision Lock state machine from Section 5.4: `UNLOCKED` / `ACQUIRING` / `LOCKED` / `LOST`, published every frame so both the control bridge and the operator UI can react to it (e.g., only engage the PID loops in 7.9–7.11 while `LOCKED`).

### 7.13 High-level ROV movement command
The three PID loops (7.9 horizontal → yaw/lateral thrust, 7.10 vertical → vertical thrust, 7.11 distance → forward/reverse thrust) each produce a small correction value every control cycle; combined, they form either (a) a **symbolic command** for logging/operator display (e.g., `"yaw right 15%, ascend 5%, hold forward thrust"`), or (b) a raw thruster-mix vector consumed directly by the same motor-mixing code the team's existing teleoperation script (`rov_final.py`) already implements — this is the literal "bridge between the model's output and the control system's input" the team's own `Software_Tasks.pdf` (Part 3, §1) already calls for, now fully specified end-to-end. This output is gated by 7.12: it is only issued while `LOCKED` **and** in `FOLLOW` mode (Section 5.4); while `HOLD_AND_WAIT`, the high-level command is simply "hold position," and full manual control remains with the operator at all times regardless of lock state.

---

## 8. Robustness — condition-by-condition technique breakdown

The brief lists eight conditions the model must be robust to. Each is addressed here with the concrete technique(s) that actually handle it, and how.

### 8.1 Different orientations
**Technique: geometric augmentation (rotation, flips) during training.** Because a diver or object can appear at any roll/pitch/yaw relative to the camera underwater (unlike, say, a street-level pedestrian detector that can assume a mostly-upright world), training includes randomized rotation and horizontal/vertical flips so the detector doesn't implicitly learn "objects are always upright." Ultralytics' default YOLO training pipeline already includes configurable rotation/flip augmentation; the key adjustment for this project is making sure it's **enabled and tuned aggressively enough** for underwater footage specifically, rather than left at defaults tuned for ground-level/terrestrial datasets.

### 8.2 Different distances
**Technique: multi-scale training plus mosaic augmentation, and — specifically for far/small targets — YOLO26's small-object improvements.** YOLO's standard training recipe already varies input/object scale across training via random-resize and via **mosaic augmentation**, which combines four training images into one, naturally exposing the model to objects at a wider range of apparent sizes within a single training example. For the specific case of a distant, small-in-frame diver or object, YOLO26's architectural changes — ProgLoss and STAL, explicitly designed to improve small-object detection (report 03 §3.1) — are a direct, cited improvement over YOLO11 for this exact condition, and are part of why report 03 recommends piloting YOLO26 once the baseline pipeline is proven.

### 8.3 Different lighting
**Technique: photometric augmentation (brightness/contrast/gamma jitter) during training, plus CLAHE-based preprocessing.** Standard YOLO training augmentation already randomizes brightness, contrast, saturation, and hue per training image, which builds in tolerance to moderate lighting variation. For the more extreme low-light conditions typical of deeper or turbid water, underwater-detection research has additionally used **CLAHE (Contrast Limited Adaptive Histogram Equalization)** as a preprocessing/augmentation step — one underwater-robustness study mixed a minority (~10%) of CLAHE-enhanced frames into each training batch alongside the original frames, rather than enhancing 100% of the data, so the model learns to handle both raw and enhanced lighting conditions rather than becoming dependent on enhancement always being present at inference time.[^21]

### 8.4 Partial occlusion
**Technique: mosaic augmentation, random erasing/CutMix-style occlusion simulation, and ByteTrack's tolerance for low-confidence frames.** At the *training* level, mosaic augmentation (8.2) already exposes the model to objects cut off at image boundaries; **random erasing** — deliberately blacking out or replacing random rectangular regions of training images — directly simulates a diver's arm, gear, or part of an object being hidden behind something, forcing the model to learn to recognize targets from partial evidence rather than requiring the whole object to be visible.[^22] Underwater-specific research has extended this idea further with techniques such as **U-Mosaic**, an underwater-adapted variant of mosaic augmentation aimed specifically at improving detection of partially-hidden or small underwater objects.[^23] At the *tracking* level (not just training), ByteTrack's two-pass, low-confidence-inclusive matching (Section 5.3) is itself a occlusion-robustness technique: a diver who's 80% occluded for two frames still produces a low-confidence detection that ByteTrack can use to keep the same track ID alive, rather than the ID being dropped and a new one created once the diver re-emerges.

### 8.5 Turbidity
**Technique: synthetic turbidity/haze injection during training, plus an optional real-time dehazing preprocessing stage.** Two complementary approaches: (1) **training-time simulation** — since real labeled turbid-water footage is scarce, synthetic haze, reduced contrast, and blur can be deliberately injected into clear training images using OpenCV (e.g., blending in a haze layer, reducing local contrast, adding blur) to simulate the visual effect of suspended particulates, so the detector sees turbid-like conditions during training even without a large real turbid dataset;[^21] (2) **inference-time dehazing** — a real-time dehazing model (U-Net or FUnIE-GAN, per the team's own `Software_Tasks.pdf` Part 4, §3 and report 03 §7) runs as an optional preprocessing stage before detection, using either a classical **Dark Channel Prior**-based approach or a learned GAN-based approach trained on paired hazy/clear image data (real pairs if available, or the **UIEB** — Underwater Image Enhancement Benchmark — dataset if not).[^24] Per report 03 §7, this is reasonably treated as a **lower-priority second pass**: modern YOLO detectors are already moderately robust to haze on their own once trained with the augmentation in (1), so dehazing is valuable headroom, not a hard prerequisite for a working first version.

### 8.6 Color changes
**Technique: color-space (HSV) augmentation during training, plus an optional white-balance correction preprocessing stage.** Underwater color distortion is physically different from a simple lighting change — water absorbs red wavelengths fastest with depth, producing a systematic blue/green color cast rather than random noise, which is why underwater-image-correction research specifically targets it with dedicated methods rather than generic color augmentation alone. At training time, standard HSV-space color jitter (varying hue/saturation/value in training images) builds in some tolerance. At inference time, a **Gray-World-based white-balance correction** — an improved variant that specifically compensates for the underwater red-channel attenuation problem rather than a naive gray-world assumption, which research shows can actually over-correct if it doesn't account for that attenuation — can be applied as a lightweight preprocessing step to normalize color cast before detection.[^25][^26]

### 8.7 Background clutter
**Technique: hard negative mining (bootstrapping) using domain-matched empty/cluttered frames.** Background clutter — coral, rocks, sediment, competition props — causes false positives when the detector mistakes cluttered background texture for a real target. The standard, well-established fix is **hard negative mining** (also called online hard example mining, OHEM): after an initial training pass, run the model on frames known to contain *no* real target, collect the false-positive detections it produces, and explicitly add those exact "confusing" background regions back into training as labeled negatives.[^27] This iterative bootstrapping process (originating in classical face-detection research but standard practice in modern object detection) directly and specifically teaches the model to distinguish "looks a bit like a diver/object" clutter from the real thing, which generic augmentation alone does not reliably fix.

### 8.8 Camera movement
**Technique: motion-blur augmentation during training, plus tracking-level tolerance, plus (if the chosen camera supports it) hardware/software stabilization.** ROV thruster vibration and current-induced camera motion causes frame-to-frame blur and jitter that a model trained only on sharp, static footage handles poorly. Three layers: (1) **training-time motion-blur augmentation** — synthetically blurring a fraction of training images in randomized directions/magnitudes so the detector doesn't require tack-sharp frames to work;[^28] (2) **tracking-level tolerance** — ByteTrack's Kalman-filter-based prediction (Section 5.3) already smooths over a frame or two of degraded/blurred detection without losing the track, functioning as a second line of defense beyond the detector itself; (3) **hardware/optional software stabilization** — if the chosen camera module supports Electronic Image Stabilization (the FIFISH reference product's camera does, per report 04 guardrail 5's EIS citation), enabling it reduces blur at the source before the frame ever reaches the detector; if not available in hardware, a lightweight frame-to-frame optical-flow-based digital stabilization pass is a documented (if more compute-costly) software alternative worth prototyping only if motion-blur augmentation alone proves insufficient in Phase P5 testing (Section 3.2).

---

## 9. Required datasets and libraries

### 9.1 Datasets

| Dataset | Purpose | Size / format | Link |
|---|---|---|---|
| **VDD-C (Video Diver Dataset)** | Primary diver-detection training set | ~100,000+ annotated diver frames; VOC/YOLO/TFRecord/TFSequence label formats available | [University of Minnesota Data Repository](https://conservancy.umn.edu/items/3b926c46-c328-40d8-841f-069ef8ab1ce2); [IRVLab project page](https://irvlab.cs.umn.edu/projects/detection-marine-debris)[^18] |
| **Roboflow "underwater-divers"** | Diver-detection visual-diversity supplement | ~900 images, CC BY 4.0 | Roboflow Universe (search "underwater-divers") — per report 03 §4.1 |
| **Brackish** | General underwater object detection (fish, crab, shrimp, jellyfish, starfish) | 14,674 images, 12,444 annotated, 6 classes, native YOLO/COCO/AAU BB formats | [Roboflow — public.roboflow.com/object-detection/brackish-underwater](https://public.roboflow.com/object-detection/brackish-underwater) — per report 03 §4.2, confirmed by report 04 |
| **DUO / URPC** | NIOF-relevant fisheries species (sea cucumber, sea urchin, scallop, starfish) | 7,782 images (6,671 train / 1,111 val), 4 classes | Roboflow mirror — per report 03 §4.2, confirmed by report 04 |
| **UIEB (Underwater Image Enhancement Benchmark)** | Paired hazy/clear images for training the dehazing model (Section 8.5) | Real-world paired underwater image dataset | Search "UIEB underwater image enhancement benchmark" — per team's own `Software_Tasks.pdf` Part 4 §3 |
| **COCO** | Pretrained base weights for transfer learning (Section 5.2) | Standard 80-class pretrained YOLO checkpoints, shipped directly with Ultralytics | Bundled with `ultralytics` package |
| **Team's own pool + NIOF field footage** | Domain-matched fine-tuning data (highest real-world-accuracy impact per image) | Ongoing collection, in-house annotation | N/A — internal |

### 9.2 Libraries and tools

| Tool | Role | Notes |
|---|---|---|
| **Ultralytics YOLO (`pip install ultralytics`)** | Training, export, and inference for YOLO11/YOLO26 | Also provides built-in ByteTrack via `model.track()` |
| **ByteTrack** | Multi-object tracking / tracking-ID assignment (Section 5.3, 7.6) | Included in Ultralytics' `model.track()` — no separate install needed |
| **OpenCV (`opencv-python`)** | Augmentation (haze/blur/color simulation, Section 8), color correction, general image I/O | Widely available on both Raspberry Pi and Jetson |
| **NCNN** | Fastest-measured ARM export format for Raspberry Pi inference (Section 4.4) | Ultralytics export target: `model.export(format="ncnn")`[^11] |
| **Hailo Dataflow Compiler / HailoRT** | Compiling and running models on the Raspberry Pi AI HAT+/HAT+2's Hailo accelerator | Required only if the Hailo-accelerated path is used (Section 4) |
| **NVIDIA JetPack SDK + TensorRT** | OS, CUDA, and inference-optimization stack for the Jetson Orin Nano contingency path | Standard Jetson deployment path, already detailed in report 03 §6 |
| **ONNX / ONNX Runtime** | Interchange export format between training and either deployment target | Intermediate step before NCNN, Hailo, or TensorRT export |
| **Roboflow or CVAT** | Dataset annotation tooling for the team's own footage | Either is suitable; report 03 §8 Phase 0 already recommends setting this up early |
| **FUnIE-GAN** / **U-Net** (dehazing) | Underwater image dehazing/enhancement models (Section 8.5) | Open-source reference implementations available on GitHub; train on UIEB or synthetic pairs |
| **UDepth** | Underwater-specific monocular depth estimation (Section 7.8, tier 2) | Open-source reference implementation, IRVLab[^20] |
| **`picamera2`** | Raspberry Pi camera interface | Already used implicitly by the team's existing RPi4-based camera setup |
| **`pyserial`** | Python↔Arduino Mega serial bridge for motor commands (Section 7.13) | Already used by the team's existing `arm.py`/`rov_final.py` scripts (report 02 §3.3) — the exact channel the high-level movement command should be sent over |
| **A Python PID library (e.g. `simple-pid`) or a custom PID implementation** | The control loops in Section 5.5 / 7.9–7.11 | Reuses the same PID pattern already proven on the float (`Software_Tasks.pdf` Part 1) |
| **Blue Robotics Ping Sonar (or equivalent echosounder/altimeter)** | Best-tier distance sensing (Section 7.8, tier 1) — hardware, not software | Only needed if the team decides to add acoustic distance sensing ahead of full DVL acquisition[^19] |

---

## 10. Summary of key citations

[^1]: [Jetson Product Lifecycle — NVIDIA Developer](https://developer.nvidia.com/embedded/lifecycle) — official NVIDIA page listing the Jetson Nano Developer Kit under "reached End of Life," and the bare Jetson Nano module as "available through January 2027."
[^2]: [NVIDIA phases out several Jetson modules due to high LPDDR4 RAM prices and tight supplies — CNX Software (April 2026)](https://www.cnx-software.com/2026/04/30/nvidia-phases-out-several-jetson-modules-due-to-high-lpddr4-ram-prices-and-tight-supplies/)
[^3]: [NVIDIA Jetson Prices Jump Up to 101% — Hardware Busters](https://hwbusters.com/news/nvidia-jetson-prices-jump-up-to-101-the-249-orin-nano-super-is-now-399/) — cites the Jetson Nano module price rising ~101% (≈$99 → ≈$199).
[^4]: [Jetson Orin Nano Super developer kit available from NVIDIA — The Robot Report](https://www.therobotreport.com/jetson-orin-nano-super-developer-kit-available/)
[^5]: [Nvidia's new $249 AI development board... — Tom's Hardware](https://www.tomshardware.com/tech-industry/artificial-intelligence/nvidia-launches-new-usd249-ai-development-board-that-does-67-tops)
[^6]: [NVIDIA increases the price of Jetson modules and devkits by up to 101% — CNX Software (July 2026)](https://www.cnx-software.com/2026/07/22/nvidia-increases-the-price-of-jetson-modules-and-devkits-by-up-to-101/)
[^7]: [Raspberry Pi 5 price increases drastically as AI shortage bites — Tom's Hardware](https://www.tomshardware.com/raspberry-pi/raspberry-pi-5-price-increases-drastically-as-ai-shortage-bites-16gb-version-now-usd205-second-price-increase-in-three-months-over-70-percent-more-expensive-than-original-msrp)
[^8]: [1GB Raspberry Pi 5 now available at $45, and memory-driven price rises — Raspberry Pi Foundation](https://www.raspberrypi.com/news/1gb-raspberry-pi-5-now-available-at-45-and-memory-driven-price-rises/); [More memory-driven price rises — Raspberry Pi Foundation](https://www.raspberrypi.com/news/more-memory-driven-price-rises/)
[^9]: [AI HATs — Raspberry Pi Documentation](https://www.raspberrypi.com/documentation/accessories/ai-hat-plus.html)
[^10]: [Introducing the Raspberry Pi AI HAT+ 2 — Raspberry Pi Foundation](https://www.raspberrypi.com/news/introducing-the-raspberry-pi-ai-hat-plus-2-generative-ai-on-raspberry-pi-5/)
[^11]: [YOLO26 on Raspberry Pi: Setup & Benchmarks — Ultralytics Docs](https://docs.ultralytics.com/guides/raspberry-pi)
[^12]: Community/academic benchmark discussion, Raspberry Pi 4 TFLite object-detection throughput — [arnabkumardas.com Jetson Nano vs Raspberry Pi 4 benchmark](https://www.arnabkumardas.com/topics/benchmark/nvidia-jetson-nano-vs-raspberry-pi-4-benchmark/); [IJACSA quantized object detection paper](https://thesai.org/Downloads/Volume16No5/Paper_3-Quantized_Object_Detection_for_Real_Time_Inference.pdf)
[^13]: [Quantized Object Detection for Real Time Inference — IJACSA](https://thesai.org/Downloads/Volume16No5/Paper_3-Quantized_Object_Detection_for_Real_Time_Inference.pdf) — classic Jetson Nano quantized-model benchmark (~38 FPS, 46.3% mAP, 5.1 W).
[^14]: [Nvidia Jetson Nano vs Raspberry Pi 4 Benchmark — Arnab Kumar Das](https://www.arnabkumardas.com/topics/benchmark/nvidia-jetson-nano-vs-raspberry-pi-4-benchmark/)
[^15]: [100m Person Detection & Tracking at 35+ FPS on Jetson Orin Nano (8GB) — NVIDIA Developer Forums](https://forums.developer.nvidia.com/t/100m-person-detection-tracking-at-35-fps-on-jetson-orin-nano-8gb/323764)
[^16]: Community comparison articles, 2026 — [Jetson Orin Nano vs Raspberry Pi 5 for AI — EdgeAIStack](https://edgeaistack.ai/blog/jetson-orin-nano-vs-raspberry-pi-5-ai/); [Jetson Orin Nano vs Raspberry Pi 5 in 2026 — Multiembedded](https://multiembedded.com/jetson-orin-nano-vs-raspberry-pi-5-which-is-better-for-edge-ai-in-2026/) — vendor-adjacent comparison sources; treat performance-multiple claims as directional, validate on Team Titan's own hardware and weights.
[^17]: Image-based visual servoing methodology — [Underwater Multi-Robot Convoying using Visual Tracking by Detection (arXiv:1709.08292)](https://arxiv.org/pdf/1709.08292); [Person Following by Autonomous Robots: A Categorical Overview (arXiv:1803.08202)](https://arxiv.org/pdf/1803.08202)
[^18]: [Video Diver Dataset (VDD-C) — University of Minnesota Data Repository](https://conservancy.umn.edu/items/3b926c46-c328-40d8-841f-069ef8ab1ce2); [VDD-C — Experts@Minnesota](https://experts.umn.edu/en/datasets/video-diver-dataset-vdd-c)
[^19]: [Ping Sonar Altimeter and Echosounder — Blue Robotics](https://bluerobotics.com/store/sonars/echosounders/ping-sonar-r2-rp/)
[^20]: [UDepth: Fast Monocular Depth Estimation for Visually-guided Underwater Robots (arXiv:2209.12358)](https://arxiv.org/pdf/2209.12358)
[^21]: Underwater YOLO robustness / lighting and turbidity simulation research — [An Empirical Study on the Robustness of YOLO Models for Underwater Object Detection (arXiv:2509.17561)](https://arxiv.org/pdf/2509.17561); [YOLO-Based Pipeline Monitoring in Challenging Visual Environments (arXiv:2507.02967)](https://arxiv.org/html/2507.02967v1)
[^22]: General object-detection occlusion-augmentation technique (random erasing / CutMix-style simulation) — standard computer-vision data-augmentation practice, applied to underwater detection per the sources in [^21] and [^23].
[^23]: Underwater-specific mosaic augmentation ("U-Mosaic") for small/occluded object detection — referenced in underwater YOLO detection literature search results (2026), e.g. works discussing enhanced mosaic strategies for underwater small-object detection.
[^24]: Underwater dehazing — [Underwater image dehazing using a hybrid GAN with bottleneck attention and improved Retinex-based optimization — Scientific Reports / Nature](https://www.nature.com/articles/s41598-025-11815-z)
[^25]: Underwater color correction methods — [Color correction methods for underwater image enhancement: A systematic literature review — PMC/PLOS ONE](https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0317306)
[^26]: [A robust color enhancement for underwater images — ScienceDirect](https://www.sciencedirect.com/science/article/pii/S1110016826000785)
[^27]: Hard negative mining / bootstrapping — [Training Region-based Object Detectors with Online Hard Example Mining (arXiv:1604.03540)](https://arxiv.org/pdf/1604.03540)
[^28]: Motion-blur / camera-motion robustness in video object detection — [MCL Research on Motion YOLO — USC Media Communications Lab](https://mcl.usc.edu/news/2025/07/13/mcl-research-on-motion-yolo/)

---

## 11. Open questions carried over (unchanged from report 03/04, restated for completeness)

- **Camera hardware** is still an open decision (report 03 §9) — this affects both the Raspberry Pi (CSI `picamera2`) and Jetson (CSI/USB) deployment paths differently enough that it should be finalized alongside the Section 4 hardware decision, not after.
- **DVL hardware** still does not exist in the team's BOM (report 02 §3.2, report 03 §2.1) — this blocks the highest-quality tier of the distance-estimation and standoff-holding features in Sections 6.4 and 7.8/7.11 until acquired; the fallbacks described there are workable in the meantime, not a full substitute.
- **Team's real weight/power/cost budget** for the actual ROV still does not exist in any source document (report 03 §9, report 04) — the RPi5+Hailo (~$245–305) or Jetson Orin Nano Super ($399) addition looks safe against the team's self-reported numbers (12 kg, 275.8 W, $752) but has never been checked against an authoritative internal budget, because one hasn't been produced yet.
- **2026/2027 hardware pricing is unusually volatile** (Section 4.3) — re-check current pricing immediately before ordering (Phase P0), since both the Raspberry Pi and Jetson lines have moved substantially in price multiple times within 2026 alone.
