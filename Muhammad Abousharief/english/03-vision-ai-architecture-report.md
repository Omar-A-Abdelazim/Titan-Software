
# Titan ROV — Vision AI Architecture Report

**Prepared for:** Team Titan (MATE ROV Competition, Pioneer division) and the National Institute of Oceanography and Fisheries (NIOF), Egypt
**Scope:** Real-time underwater computer vision — object detection, classification, and diver detection/tracking — and where that intelligence should physically run: on the ROV itself, or topside.
**Date:** August 2026

---

## 1. Executive Summary

**Run inference on the ROV, not topside.** Put a single NVIDIA Jetson Orin Nano Super (8 GB) inside the ROV's electronics housing, running YOLO11 (nano/small) for object and diver detection with ByteTrack for frame-to-frame tracking. Send only compact results — bounding boxes, class labels, tracked diver coordinates, defect log entries — up the ethernet tether, plus a low-bitrate compressed preview stream for the human operator's monitor. Do not stream raw or full-resolution video topside for processing.

The reasoning in one paragraph: a tethered Fast-Ethernet-class link (the realistic bandwidth ceiling for a 100–300 m copper ROV tether) can carry compressed video, but every frame that has to travel up the tether, get decoded, get processed by a topside GPU, and have a command travel back down adds roughly 100–250 ms of round-trip latency — on top of whatever latency the ROV's own DVL/gyroscope/PID control loop already has. Diver-following and collision-avoidance are closed-loop control problems; closing that loop through a tether is architecturally awkward and fragile (a degraded or disconnected tether kills vision-based autonomy entirely). Modern edge AI hardware has gotten cheap and low-power enough (a Jetson Orin Nano Super draws 5–25 W and costs well under the price of a decent topside gaming laptop) that the old argument — "edge compute is too expensive/hot/bulky for a small sealed housing" — is no longer true at this ROV's scale. This is also exactly what the commercial reference product for this project does: the FIFISH E-MASTER NAVI's own spec sheet lists "AI Functions: Vision Lock, Diver Tracking, Imaging Dehazing" as a capability of the ROV/camera module itself, not of its topside controller (which is a WiFi joystick-and-screen unit, not a compute box).

Model family: **YOLO11** (nano for detection+tracking on the live feed, small if the Orin Nano has FPS headroom to spare) as the production baseline — it's mature, has the deepest tutorial/community base, and has a well-trodden Jetson/TensorRT export path. **YOLO26** (first announced at YOLO Vision 2025 in October/November 2025, officially launched by Ultralytics on January 14, 2026 — corrected per validation pass; NMS-free, better small-object mAP) is a genuine upgrade and already has documented Jetson/TensorRT/DeepStream support — recommend the team pilot it in parallel once the YOLO11 pipeline is stable, and switch if it benchmarks better on their actual hardware.

Datasets: **VDD-C** (~105,000 annotated diver frames, native YOLO labels, free) for diver detection — this is what Team Titan's own software task breakdown already proposed, and it's the right call. For general underwater object detection, use the **Brackish** dataset (Aalborg University, ~12,400 annotated frames, native YOLO format, 6 classes) as the primary base instead of Fish4Knowledge (whose full archive is effectively inaccessible today; only a ~1,900-image Roboflow mirror survives). Given NIOF's fisheries mission, also pull the **URPC/DUO** underwater-creature dataset (sea cucumber, urchin, scallop, starfish) via Roboflow — it's directly relevant to NIOF's real-world use case, not just the MATE competition. Fine-tuning COCO-pretrained YOLO11 on these plus the team's own pool/field footage is sufficient; full from-scratch training is not necessary or advisable for a student team's data volume.

Estimated incremental cost for the vision-AI subsystem specifically (edge compute + camera + accessories, assuming the team's base ROV budget already covers structure, thrusters, tether, and a topside laptop): **roughly $450–650**. See the full bill of materials in Section 5.

One important caveat found while reviewing the provided reference material: the `Rov_Model.pdf` file in `00-reference/` is **not** Team Titan's own ROV specification. It is an Arabic-language explainer/summary of the same FIFISH E-MASTER NAVI commercial brochure that was uploaded as a separate PDF. No hard weight, power, cost, or camera-hardware constraint for Team Titan's own vehicle was found anywhere in the four uploaded files. Every FIFISH number cited in this report (tether length, camera specs, AI feature list, etc.) is used only as an industry sanity check on what's realistic and expected at this class of product — not as a constraint on Team Titan's build. Team Titan's own hard constraints (weight/power/cost budget, chosen camera, actual tether construction) still need to be supplied by the team; see Section 9.

---

## 2. Edge vs. Topside: Full Reasoning and Tradeoff Comparison

### 2.1 What Team Titan has already committed to (and why it matters here)

Team Titan's `Software_Tasks.pdf` already lays out the control architecture in detail, and it's worth being explicit about how much of it is already decided, because it constrains this decision:

- The float (MATE surface-marker task) is a fully separate, non-AI device — irrelevant to this report.
- The ROV's core control stack — collision avoidance (DVL-threshold based), station-keeping hover (a PID controller fed by DVL + gyroscope), the three cruise-control modes (VCCM/PCCM/HCCM), path planning, and localization (DVL + gyroscope, no GPS underwater) — is **designed to run entirely onboard the ROV**, on whatever flight controller / companion computer runs that PID loop. **Correction (per validation pass, see `04-validation-report.md`): this is the planned architecture only.** The companion status report (`02-team-titan-status-report.md`, §3.2–3.3, §6) found zero DVL hardware in the team's BOM and no station-keeping/localization code anywhere in the Drive — today the ROV is joystick-teleoperated with basic thruster mixing only. So while there is no existing "send sensor data topside and get a command back" pattern to disrupt, there is also no existing onboard PID/localization loop yet for the vision pipeline to plug into — that has to be built (DVL hardware acquisition + Part 2 of `Software_Tasks.pdf`) before the diver-follow bridge in §7 or the defect-position tagging in §8 Phase 4 can actually work end-to-end. The edge-vs-topside architecture conclusion below still holds either way (it's about where inference runs, not whether DVL exists yet), but treat DVL-dependent refinements as blocked on that hardware gap, not as ready-to-integrate.
- The document explicitly designs two "bridge" points between control and AI: (1) a diver-tracking model that outputs pixel coordinates, consumed by ordinary control code that converts those coordinates into motor commands — described as needing someone to "build a simple bridge between the model's output and the control system's input"; (2) a defect-detection model whose output gets time-correlated with the localization system's position estimate at that same instant.

Both of those bridges are trivial and low-latency if the AI model runs in the same place as the control loop it feeds (on the ROV). Both become a cross-tether round trip — twice, once for the frame going up and once for the command coming down — if the model runs topside. Given that literally every other sensor fusion and control loop in this ROV already runs locally, splitting only the vision pipeline off to a remote machine is the one architectural outlier, not the natural continuation of the existing design.

### 2.2 The latency case, with real numbers

Research into realistic tether and topside-GPU performance produced the following latency budget for a topside-processing architecture:

| Stage | Realistic added latency |
|---|---|
| Capture + onboard hardware H.264 encode | ~30–70 ms |
| Tether transmission (100 Mbps class link; propagation itself is negligible, ~1.5 µs at 300 m) | ~5–20 ms |
| Topside decode | ~10–30 ms (hardware-accelerated) up to 150 ms if unoptimized |
| GPU inference (RTX 4060-class, YOLOv8s/YOLO11s) | ~5–15 ms |
| Return command transmission | <5 ms |
| **Total, well-tuned topside pipeline** | **~100–250 ms glass-to-glass** |

An onboard edge pipeline (capture → inference → command, no compression/decompression round trip) realistically lands around **50–100 ms**. That gap — on the order of 100+ ms — sits right on top of human reaction time (~200–250 ms) for a manually-piloted feed, which is tolerable for a human watching a screen, but is a large fraction of the total loop budget for a closed-loop autonomous behavior like "keep the diver centered in frame" or "stop before hitting a wall." PID loops are sensitive to loop-delay; adding a variable ~100 ms of network/codec jitter on top of an already-tuned DVL/gyro PID loop is the kind of thing that turns a stable controller into an oscillating one, and it's exactly the kind of bug that's hard to diagnose during a competition run.

### 2.3 The bandwidth case (why it doesn't save you as much as it sounds like it would)

A 100–300 m ROV tether is not a data-center Ethernet run. The industry-standard small-ROV tether interface (Blue Robotics' Fathom-X, used as the reference point here because it's the most common example of exactly this class of product) uses a HomePlug-AV-style powerline chipset over a single twisted pair, explicitly capped at **Fast Ethernet (100 Mbps), not Gigabit** — Gigabit doesn't run reliably at that length over that gauge of wire, and real-world achievable throughput is often somewhat below the 100 Mbps ceiling in practice. That's still enough bandwidth for compressed video: raw uncompressed 1080p30 would need ~1.4 Gbps (impossible), but H.264 at 1080p30 needs only ~4–8 Mbps, comfortably inside budget.

The catch: to get raw camera video down to that 4–8 Mbps H.264 stream, **something on the ROV still has to run a real-time hardware video encoder.** A Raspberry Pi–class SoC has a hardware H.264 encoder block; the base Jetson Orin Nano notably does *not* have NVENC (only Orin NX/AGX do) — so ironically, if you go topside-processing, you still need a small onboard compute module, just a cheaper/cooler one than a full AI accelerator. In other words: "stream raw video topside" isn't actually compute-free on the ROV side. It swaps a ~$300–400, 5–25 W AI accelerator for a ~$35–100, lower-power encode-only board, but it doesn't get you to zero onboard electronics, and it adds the whole topside GPU + decode + inference + command-return chain on top of the housing you still have to build.

### 2.4 The reliability case

Tether link quality over 100–300 m of copper is a known soft spot for small ROVs — Blue Robotics' own community forum has reports of needing to physically shorten a tether run to hold a clean 100 Mbps link. If AI inference lives topside, any degradation of that link degrades the video feed and the AI's "eyes" at the same time, in the same failure mode, at the worst possible moment (typically exactly when the ROV is deep, far, or in high current — i.e., stressed conditions). If inference lives on the ROV, the safety-critical autonomous behaviors (collision avoidance, station-keeping, diver-follow) keep running locally on a degraded or even fully lost link — only the operator's live preview picture degrades, and detection results/telemetry (which need far less bandwidth than video) can be prioritized to survive longer than the video stream as link quality drops.

### 2.5 The cost/power/heat case (why the classic edge-AI objections are weaker than they look here)

The prompt's framing correctly flags that edge AI compute has historically been expensive, power-hungry, and hard to cool in a sealed housing. That's true at a coarser scale (e.g., trying to run a full desktop GPU underwater), but at this ROV's scale it doesn't hold up:

- **Price:** A Jetson Orin Nano Super developer kit is $249–$399 (NVIDIA raised Jetson pricing by up to ~101% in mid-2026 due to memory-market conditions, so budget toward the higher end and check current pricing before purchase). That's less than a single decent laptop GPU upgrade, and the team likely needs a topside laptop/PC regardless (for the operator display and control software) whether or not it also does AI inference.
- **Power:** 5–25 W depending on power mode — trivial next to thruster power draw, and well within what a tethered or battery-powered student ROV budgets for electronics.
- **Size:** The compute module itself is roughly deck-of-cards sized (SOM footprint ~70×45 mm), which fits inside a 15–20 cm diameter pressure tube alongside flight-controller electronics.
- **Heat:** This is the real engineering task, not a dealbreaker. The stock Jetson heatsink/fan assumes open air, which a sealed housing doesn't have — but a sealed housing submerged in water has something air-cooled electronics don't: the surrounding water itself is a far better heat sink than air, *if* the housing design includes a conductive thermal path (a metal plate or heat pipe) from the SOM to the housing wall. This needs to be designed and empirically validated in water (see Phase 5 of the implementation plan below), but it is a solved problem in principle, not a fundamental blocker.

### 2.6 When topside processing would actually be the right call

To be direct about the tradeoff rather than one-sided about it — topside inference is the better choice if any of the following become true for Team Titan:

- The vision workload grows to need **multiple large models running simultaneously at high resolution** (e.g., a full-size YOLO detector + a dehazing GAN + a defect classifier, all at once, all at 4K) — that could exceed a single Orin Nano's compute budget, and an Orin NX or a topside RTX-class GPU would have far more headroom.
- The team's actual housing design turns out to have **zero physical margin** for even a small compute module, and a beefy topside GPU already sits unused in the team's inventory.
- The team's tether design can guarantee **low-loss Gigabit+** throughput (e.g., via fiber + media converters rather than a HomePlug-style copper link) — bandwidth stops being a constraint, some of the calculus shifts, though the latency and reliability arguments above still favor edge.
- **During development**, not competition: it is genuinely easier to iterate on model training/debugging on a topside laptop or cloud GPU with full tooling than to repeatedly cross-compile and redeploy to an embedded Jetson. This isn't a reason to change the final architecture — it's a reason to train and validate models on a laptop/cloud GPU, then export/deploy the finished model to the Jetson, which is exactly what Section 8's phased plan does.

---

## 3. YOLO Model Family Recommendation

### 3.1 Comparison table

| Family | Best-in-class variant for this project | Accuracy (COCO mAP, nano) | Notes on speed/size | License | Fit for Team Titan |
|---|---|---|---|---|---|
| **YOLOv5** | v5n/v5s | ~28–37 | The oldest actively-used family; still extremely well documented, huge tutorial base | GPL-3.0 (open) / Ultralytics Enterprise for closed use | Fine fallback if the team wants maximum tutorial coverage, but strictly dominated by v8/11/26 on accuracy-per-FLOP |
| **YOLOv8** | v8n/v8s | 37.3 (v8n) | Team Titan's own document already names this. Excellent Jetson/TensorRT tooling maturity, huge community | AGPL-3.0 (open) / Enterprise | Safe, proven, exactly what's already been benchmarked on Jetson by the wider community (see Section 5) |
| **YOLO11** | 11n/11s | Beats YOLOv8n by 3–8 mAP points at [.5:.95] while staying smaller (2.2–6.4 MB nano weights); YOLO11m needs 22% fewer parameters than YOLOv8m for +1.3 mAP | Faster CPU/ONNX export than v8; still very mature Jetson support | AGPL-3.0 (open) / Enterprise | **Recommended production baseline** — best accuracy-per-compute of the "mature" generation |
| **YOLOv9 / YOLOv10** | — | Comparable to YOLO11 in the same generation | v10 removed NMS; v9 focused on programmable gradient info | AGPL-3.0 (open) / Enterprise | Not clearly better than YOLO11 for this use case; skip |
| **YOLO26** | 26n/26s | 40.9 mAP (nano) vs. 37.3 for YOLOv8n, at only 2.4M parameters, 1.7 ms on a T4 GPU | NMS-free + no Distribution Focal Loss → simpler, faster export to TensorRT/ONNX/CoreML/TFLite; ~43% faster CPU inference than YOLO11n in Ultralytics' own benchmark; adds ProgLoss+STAL specifically to improve **small-object detection** — directly relevant to spotting a diver or object at distance | AGPL-3.0 (open) / Enterprise | **Recommended upgrade path** — announced at YOLO Vision 2025, officially launched January 14, 2026 (corrected per validation pass), so less battle-tested in the field than v8/11, but Jetson/TensorRT/DeepStream export is already documented and mature enough to pilot now |
| **YOLO-NAS** | s/m/l | Strong accuracy-speed tradeoff via neural architecture search | Auto-designed per deployment target | Pretrained weights carry usage restrictions for commercial use (Deci/Qualcomm) | Skip — licensing friction not worth it versus Ultralytics' cleaner AGPL/Enterprise split |
| **YOLOX** | s/m | Anchor-free, decoupled head | Apache 2.0 (fully permissive) | Solid technically, but materially behind YOLO11/26 on accuracy-per-FLOP and has a smaller current tooling ecosystem | Skip |
| **YOLO-World** | v1/v2 | Open-vocabulary (detect via text prompt, no training needed) | Very high accuracy claims for zero-shot use | AGPL-3.0 / Enterprise | Interesting for rapid prototyping ("find anything that looks like X" before you have a labeled dataset), not for the final low-latency onboard detector — open-vocabulary models are heavier and slower than a purpose-trained nano detector |
| **YOLO-Pose / YOLO-Face / YOLO-SEG / YOLO-OBB** | — | Task-specific variants | — | AGPL-3.0 / Enterprise | Not needed: diver detection is a bounding-box problem, not pose estimation or face recognition; segmentation/oriented-boxes add compute the team doesn't need for this task |
| **YOLOv8-RT / YOLOv8-Lite** | nano/small | Ultra-lightweight, edge-focused | Optimized specifically for edge/IoT | AGPL-3.0 / Enterprise | Superseded in practice by YOLO11n/YOLO26n, which already hit this size/speed class with better accuracy |

### 3.2 Decisive pick

**Primary/production: YOLO11 (nano for the live detection+tracking loop, small if FPS headroom allows).** It is the best combination of accuracy, edge-deployment maturity, and community support available today for a student team without dedicated ML engineers — when something breaks at 11pm before a competition, YOLO11 has the largest base of Stack Overflow answers, GitHub issues, and Jetson-specific tutorials to draw on.

**Upgrade path: YOLO26**, once the YOLO11 pipeline is proven end-to-end. Its NMS-free architecture removes a post-processing step that matters at the margins for latency, and its explicit small-object-detection improvements are a good match for the "spot a diver or object before it's close" use case. Pilot it in parallel on the same hardware once the team has bandwidth, and switch if it benchmarks better on their actual footage and their actual Jetson — don't take Ultralytics' own benchmark numbers as the final word; validate on Team Titan's own data.

**License note:** Both are AGPL-3.0 by default from Ultralytics — free to use, but if the source/weights are used in a product and *not* open-sourced, an Enterprise license is required. For a student competition team and an academic/research institute (NIOF) that isn't selling this as a closed commercial product, AGPL-3.0 compliance (i.e., being willing to open-source the project) is very likely a non-issue, but flag it for a human/team judgment call if NIOF ever wants to operate this as a closed proprietary service (see Section 9).

**Tracking:** Use **ByteTrack** (already one of the two options Team Titan's own document named) over DeepSORT. ByteTrack is IOU + Kalman-filter based and needs no extra appearance-embedding network, so it adds negligible compute on top of the detector — DeepSORT's extra re-identification CNN forward pass per box is not worth the marginal robustness gain on a compute-constrained edge device. Ultralytics ships ByteTrack integration directly (`model.track()`), so this doesn't add integration risk.

---

## 4. Dataset Recommendation and Training Approach

### 4.1 Diver detection

**Primary: VDD-C (Video Diver Dataset)**, from the Interactive Robotics and Vision Lab (IRVLab) at the University of Minnesota. ~105,000 annotated frames of real divers (pool + open-water Caribbean footage), single class ("diver"), released in native **YOLO Darknet label format already** — no annotation-format conversion needed. Only the `images.zip` (7.6 GB) + `yolo_labels.zip` (28 MB) subset is needed for YOLO training, not the full 60+ GB TFRecord package. This is exactly what Team Titan's own `Software_Tasks.pdf` already proposed as the starting dataset for diver tracking — confirmed as the right, practical choice.

Supplement with a smaller Roboflow-hosted diver dataset (e.g. "underwater-divers", ~900 images, CC BY 4.0) for visual diversity if the team's own pool/testing conditions look different from VDD-C's source footage (lighting, water color, wetsuit style), and — critically — with the team's **own** pool and (once available) NIOF field footage, annotated in-house. Domain-matched footage from the actual test environment matters more for final accuracy than raw dataset size.

### 4.2 General underwater object detection

**Primary: Brackish** (Aalborg University, Denmark). 14,674 images, 12,444 annotated, 6 classes (fish, small fish, crab, shrimp, jellyfish, starfish), **native bounding-box annotations already in YOLO Darknet / COCO / AAU BB formats**, hosted with pre-built 80/10/10 splits on Roboflow (public.roboflow.com/object-detection/brackish-underwater), permissive Roboflow-standard license. This is a better-scoped starting point than Fish4Knowledge, whose original 87,000-hour raw video archive from the 2010–2013 EU project is effectively inaccessible today — only a small (~1,900-image) Roboflow-rehosted mirror survives, which is fine only as a toy sanity check, not a serious base dataset. Recommend dropping Fish4Knowledge from the plan and using Brackish instead.

**NIOF-specific addition: URPC/DUO.** Since NIOF's mission covers fisheries as well as general oceanography, pull the DUO dataset (a cleaned, re-annotated merge of the URPC 2017–2020 underwater-robot-picking-contest datasets) via Roboflow — classes are sea cucumber, sea urchin, scallop, and starfish, which are directly relevant to a fisheries-research use case, not just a competition prop set. This is worth calling out explicitly to the team and to NIOF as a way to make the vision system useful beyond the MATE competition itself.

**Not recommended for the detection task:** SUIM (segmentation masks, not bounding boxes — wrong annotation type for a YOLO detector; revisit only if the team later wants pixel-level scene/seafloor mapping) and URPC's original competition download links (dead; use the Roboflow/DUO mirror instead).

### 4.3 Training/fine-tuning approach

Fine-tuning a **COCO-pretrained YOLO11n (or YOLO26n)** checkpoint on a combination of VDD-C (diver) + Brackish + DUO (general objects), plus the team's own annotated footage, is sufficient. Full training from scratch is neither necessary nor advisable — it would need an order of magnitude more data and compute than a student team has access to, and transfer learning from COCO already gives the model a strong general "what is an object" prior. Recommended sequence: start from COCO weights → fine-tune on the public datasets for a few dozen epochs → do a final short fine-tuning pass on a smaller set of the team's own domain-matched footage (this last step improves real-world accuracy more than adding more generic underwater images does). Do this training on a free/cheap cloud GPU (Google Colab free tier, Colab Pro at ~$10/month, or Kaggle's free GPU quota) rather than buying dedicated training hardware — the Jetson on the ROV is for *inference*, not training.

---

## 5. Hardware Bill of Materials

Costs are approximate USD as of August 2026; check current pricing before ordering, especially for the Jetson line, which saw a significant price increase in mid-2026, and the Raspberry Pi 5, which is currently affected by a DRAM-driven price spike.

### 5.1 Onboard (ROV / edge compute)

| Item | Approx. cost | Notes |
|---|---|---|
| NVIDIA Jetson Orin Nano Super Developer Kit (8 GB) | $249–$399 | Core recommendation. 67 TOPS INT8, 5–25 W depending on power mode. Community-reported YOLOv8n throughput: ~45 FPS FP16 / 180+ FPS INT8 at 640×640 with TensorRT — far more than the ~10–15 FPS actually needed for diver tracking, leaving real headroom for running dehazing or a second model. |
| Underwater-housed camera module (CSI or USB, Jetson-compatible) | $50–$200 | **Open decision** — no camera was specified in any provided document. A Raspberry Pi HQ Camera or Arducam/IMX-series module in a waterproof housing/dome port is a reasonable starting point; exact choice depends on desired FOV/low-light performance and whatever lens/housing budget the team already has for the main ROV camera system. |
| MicroSD or NVMe storage for Jetson | $20–$40 | For OS, model weights, and local logging (including a local defect-detection backup log, mirroring the "local backup" pattern already used for the float's data packets). |
| DC-DC buck converter (tether-fed bus voltage → Jetson input) | $15–$30 | Sized to the ROV's actual bus voltage once finalized. **Note (validation pass):** MATE Pioneer rule ELEC-020P prohibits onboard batteries on the primary ROV — all power, including the Jetson's, must be stepped down from the tether-supplied 48V(≤56V)/12V(≤14.8V) bus, not a battery. This is a MATE-competition-specific constraint; an untethered NIOF field deployment would not be bound by it. |
| Thermal interface materials (pad/paste + small conductive plate to the housing wall) | $10–$20 | Central to making the "heat dissipates into surrounding water" argument in Section 2.5 actually work — must be validated in water, not assumed. |
| **Subtotal, onboard** | **~$345–$690** | |

### 5.2 Topside (shared with the rest of the ROV system, listed here for completeness)

| Item | Approx. cost | Notes |
|---|---|---|
| Topside laptop or mini-PC for ground control station | $0 (if reusing an existing team laptop) – $700 | Only needs to decode a low-bitrate preview stream and run the GCS/operator UI — does **not** need a discrete GPU under this architecture, since inference happens on the ROV. If the team is buying new, a mid-range laptop is more than sufficient; a discrete-GPU laptop/mini-PC (e.g. RTX 4060 class, ~$1,100–1,400, or a compact RTX 4060-class mini-PC around $940–950) is only needed under the topside-processing alternative described in Section 2.6, not the recommended architecture. |
| Ethernet tether interface / media converter pair (if not already part of the base tether design) | $200–$400/pair | Likely already budgeted as part of the base ROV tether, not vision-AI-specific. |

### 5.3 Total incremental cost for the vision-AI subsystem

**~$450–$650**, assuming the topside laptop and tether hardware are already covered by the base ROV budget as general-purpose infrastructure rather than vision-specific spend. This is a modest addition to a "few thousand dollar" student ROV budget.

---

## 6. Software Stack

**Inference runtime (on the Jetson):** Ultralytics YOLO (PyTorch) for training/export, exported to a **TensorRT engine** for on-device inference (this is the standard, well-documented Jetson deployment path for both YOLO11 and YOLO26, and is what turns the ~45 FPS FP16 numbers above into the faster INT8-quantized numbers). NVIDIA JetPack SDK provides the base OS/CUDA/TensorRT stack. DeepStream is available if the team later wants a multi-camera or multi-model pipeline, but is likely unnecessary complexity for a single-camera, single-to-two-model setup.

**Tracking:** ByteTrack via Ultralytics' built-in `model.track()` — no separate re-identification model needed.

**Communication protocol, ROV ↔ topside, over the ethernet tether:**
- **Detection/telemetry channel (UDP):** A lightweight, loss-tolerant channel carrying bounding boxes, class labels, confidence scores, tracked diver ID + image coordinates, and defect-log entries (timestamp + defect type + ROV position, per the "link point 2" architecture already described in `Software_Tasks.pdf`). Use UDP, not TCP — in a real-time control context, TCP's retransmission-and-stall behavior on a lossy link is worse than simply dropping a stale packet and waiting for the next one. A simple JSON or MessagePack/Protobuf framing is enough; there's no need for anything heavier.
- **Preview video channel:** A separate, lower-priority, reduced-resolution/framerate compressed stream (H.264, ~640×480 @10 fps or similar — enough for operator situational awareness, not full production video) so the operator sees roughly what the ROV sees without spending the tether's bandwidth budget on a stream that isn't feeding any control loop. Adaptive bitrate: reduce this stream's rate first if link quality drops, before touching the telemetry channel.
- **Command channel (down-tether):** Reuse whatever channel already carries joystick/manual control commands. In "diver-follow assist" mode, the pixel-offset-to-motor-command bridge logic (Section 7) runs **on the ROV**, so no new down-tether channel is actually needed for autonomous vision-driven motion — only mode-switch and override commands from the operator need to travel down, which is exactly the existing manual control path.

**Fallback behavior if the link degrades:** Because inference and the diver-follow/collision-avoidance control loops all run onboard, they keep functioning even if the tether degrades or drops entirely — only the operator's preview picture and telemetry updates are affected. Implement a heartbeat/watchdog on the link; on detected degradation, first reduce the preview stream's bitrate/framerate (protect the telemetry channel), and on full link loss, have the ROV fall back to a pre-agreed safe behavior (hold position/depth, cancel any active autonomous diver-follow, await reconnection) — this is the same underlying concept as the "Safety mode" joystick button already flagged as a need in `Software_Tasks.pdf`, just extended to trigger automatically on link loss as well as manually.

---

## 7. Diver Detection: Implementation Notes

**Pipeline:** camera frame → YOLO11n (fine-tuned on VDD-C) running on the Jetson → ByteTrack assigns/maintains a track ID across frames → bridge logic converts the tracked diver's bounding-box center and size into a motion command.

**The control bridge** (this is the exact link point Team Titan's own document already scoped, just with the implementation detail filled in): treat the horizontal and vertical pixel offset of the diver's bounding-box center from the image center as the "error" term in the same PID-controller pattern already planned for station-keeping — same math, different error source (image-space offset instead of DVL/gyroscope offset). Use the bounding box's size, cross-checked against the forward DVL/altitude reading (not visual size alone, which is unreliable as a distance proxy — echoing why the FIFISH reference product pairs its camera with a laser scaler and DVL for real distance measurement rather than relying on the image alone), to hold a target standoff distance from the diver. **Blocking dependency:** this DVL cross-check is not implementable today — Team Titan has no DVL hardware yet (see §2.1 correction above). Until DVL lands, fall back to a size-only proxy (noisier, but workable for a first pass) or defer diver-follow-with-standoff to after Part 2 of the software plan is built.

**Operating mode:** Diver-follow should be an explicit, operator-armed assist mode (mirroring the "Safety mode" joystick button concept already flagged as a need), not a silent fully-autonomous override — consistent with both MATE competition norms and basic safety practice around a human diver in the water.

**Behavior on detection:** (1) visually (and optionally audibly) alert the operator; (2) only engage follow-assist on deliberate operator arm; (3) maintain standoff distance via DVL, not bounding-box size; (4) on lost track (occlusion, diver exits frame), hold current position for a short grace period rather than lunging toward the last known offset, and resume normal operator control if the track isn't recovered within that window.

**Edge cases to test explicitly:** low-visibility/turbid water (this is exactly what the dehazing model — U-Net or FUnIE-GAN, per Team Titan's own plan — is for, though it can be treated as a lower-priority second pass once Vision Lock and Diver Tracking are solid, since modern YOLO detectors are reasonably robust to moderate haze on their own); diver partially out of frame; multiple divers in frame simultaneously (pick highest-confidence/nearest track, flag the ambiguity to the operator rather than silently guessing); diver moving faster than the ROV's maximum speed (the assist should not attempt to "catch up" aggressively — cap the commanded thrust and let the operator take over if the diver outpaces the ROV).

---

## 8. Phased Implementation Workflow (A to Z)

**Phase 0 — Setup.** Finalize the object/defect class taxonomy with input from both the MATE rubric and NIOF (see Section 9). Choose and order the camera module. Order the Jetson Orin Nano Super kit. Set up JetPack on the Jetson and a matching Ultralytics/PyTorch environment on team laptops. Set up an annotation workflow (Roboflow or CVAT).

**Phase 1 — Data collection and preparation.** Download VDD-C, Brackish, and DUO/URPC. Begin collecting the team's own pool footage immediately and continuously (don't wait for the "real" model to be ready — early, imperfect footage is still useful for later fine-tuning). Annotate a first batch of the team's own frames. Merge into a consistent class taxonomy across sources. Apply underwater-relevant augmentation (color-cast shifts, synthetic turbidity/haze, brightness/contrast variation, motion blur).

**Phase 2 — Baseline model training (cloud/laptop, not on the Jetson).** Fine-tune COCO-pretrained YOLO11n on VDD-C for the diver detector, and separately (or jointly, with a merged class list) on Brackish + DUO for general object detection. Train on Colab/Kaggle, not the Jetson. Evaluate mAP, per-class precision/recall, and confusion matrices; iterate on data/augmentation before touching hardware deployment.

**Phase 3 — Edge deployment and optimization.** Export the trained model to ONNX, then to a TensorRT engine on the actual target Jetson. Benchmark real FPS/latency on the hardware itself (in air first, as a sanity check). Quantize to FP16/INT8 as needed to hit the target frame rate with margin to spare. Integrate ByteTrack. Package the inference loop as a service/daemon that runs continuously on boot.

**Phase 4 — Communication and control integration.** Build the UDP telemetry/detection channel and the reduced-rate preview video channel described in Section 6. Wire the diver-tracking bridge logic (Section 7) into the existing PID/motor-command system. Wire the defect-detection-to-localization linking logic (per `Software_Tasks.pdf`'s "link point 2") so each detected defect is logged with the ROV's position at that instant. Build the operator-facing UI: live (reduced) preview, detection overlays, alerts, and mode controls.

**Phase 5 — Waterproofing and thermal validation.** Pot/seal the Jetson and camera in the electronics housing. This is the phase where the "heat dissipates into the surrounding water" argument from Section 2.5 gets tested for real, not assumed — run the Jetson at sustained full load *in water*, not just in air, and measure actual internal housing temperature over a realistic mission-length runtime. Validate power draw against the ROV's actual battery/tether power budget. Check the camera housing/dome port for leaks and fogging.

**Phase 6 — In-water integration testing.** Progressive pool testing: detection accuracy in real pool conditions, tracking stability, end-to-end diver-follow-assist behavior with actual thrusters engaged, collision-avoidance behavior, link-degradation fallback behavior (deliberately degrade/cut the tether during a test run and confirm the ROV behaves safely), and PID gain tuning for the vision-based tracking loop specifically (it will very likely need different gains than the DVL-based station-keeping loop, since image-space error behaves differently than a physical distance error). Log everything for iteration.

**Phase 7 — Field validation for the NIOF use case.** Pool conditions (MATE) and open-water field conditions (NIOF) differ significantly — natural light variability, real marine life instead of competition props, generally worse visibility. Run a dedicated round of fine-tuning/testing on NIOF-relevant footage and classes once available, and validate performance specifically in field/turbid conditions rather than assuming pool-trained performance transfers directly.

**Phase 8 — Competition and mission readiness.** Final calibration pass. Write an operator runbook covering normal operation and every fallback behavior. Produce the automated mission-defect-report feature (timestamped defect log + position, exportable after each run — mirroring what `Software_Tasks.pdf` already specified as the defect-detection module's output). Train all pilots/operators on the assist-mode controls and safety behaviors. Do a final safety review of every autonomous behavior against MATE's competition safety rules before the event.

---

## 9. Open Questions and Decisions Needing Team/Human Judgment

- **Camera hardware.** No camera was specified anywhere in the provided materials. The team needs to choose a Jetson-compatible (CSI or USB) camera module and underwater housing/dome port, sized against whatever FOV and low-light performance the mission actually needs — this report can't make that call without knowing the team's existing camera budget/parts.
- **Team's actual tether specification.** Every tether number in this report (200 m length, 4.6 mm diameter, Fast-Ethernet-class bandwidth) comes from the FIFISH commercial brochure, used only as an industry sanity check — it is **not** confirmed to be Team Titan's own tether design. Confirm the actual tether construction and realistically achievable bandwidth for Team Titan's own build before finalizing the video-preview bitrate/framerate targets in Section 6.
- **Overall ROV weight/power/cost budget.** None of the four uploaded documents contained a hard budget figure for Team Titan's own vehicle, and this remains an open gap — **confirmed still true per validation pass** (see `04-validation-report.md`): `Rov_Model.pdf` is not Team Titan's own spec, and no other source document supplies one. Note, however, that MATE itself imposes **no dollar cost cap** on Pioneer-class vehicles — the Pioneer Manual 2026's "Company Spec Sheet" requirements (p.101) only ask teams to self-report "Total cost" (including approximate value of donated items) as a disclosure line, not a pass/fail limit. So the $450–650 vision-AI addition doesn't need to clear a competition-imposed ceiling; it only needs to be added honestly to whatever total the team reports on their spec sheet, and — separately — checked against the team's own real budget once they supply one.
- **NIOF's specific class/species priorities.** Whether NIOF wants detection of specific fish or invertebrate species (beyond the generic classes in Brackish/DUO) significantly affects dataset scope and annotation effort — needs direct input from NIOF stakeholders.
- **AGPL-3.0 licensing exposure.** Fine for an open student competition project; if NIOF ever wants to operate this system as a closed, non-open-sourced service to third parties, that would require an Ultralytics Enterprise license rather than the default AGPL-3.0 terms — flag for legal/institutional judgment if that scenario becomes real.
- **MATE competition rules on autonomous behavior — RESOLVED (see `04-validation-report.md`).** Checked directly against the Pioneer Manual 2026 (Part 1 Task 1.2, p.32; Part 3 Competition Rules, p.92–98; Part 4 "Notes on the use of AI," p.99). There is no blanket rule requiring the ROV to be manually piloted at all times — in fact Task 1.2 explicitly scores an "(autonomous)" photogrammetry route for coral-garden modeling (up to 40 pts), so AI-assisted/autonomous onboard behavior during a scored run is squarely within the rules. The only real constraints: (1) all AI models, code, and firmware must be built by the students themselves — commercial/library components are fine with justification, but mentors/parents may not write or edit code (Part 3.1, p.93–94); (2) AI use must be disclosed in the technical documentation/presentation and may not be used to draft that documentation itself (Part 4, "Notes on the use of AI," p.99); (3) the ROV/control system may not broadcast video or data outside the product-demonstration station (Part 3.2, p.97-98) — irrelevant to onboard inference, since nothing leaves the station. Diver-follow assist and onboard vision inference are therefore usable during scored competition runs, not just demo/NIOF-mission use, provided the model and integration code are the students' own work and disclosed per the AI-use policy.
- **YOLO11 vs. YOLO26 final call.** This report recommends YOLO11 as the safer production baseline and YOLO26 as the upgrade path, but the final call should be made empirically — benchmark both on the team's actual Jetson with the team's actual fine-tuned weights once Phase 3 is reached, not on generic published benchmarks alone.
