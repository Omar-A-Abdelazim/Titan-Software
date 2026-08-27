# Team Titan ROV — Research & Engineering Reports

This repository contains Team Titan's research and engineering documentation for **"Titamarine,"** the team's ROV (Remotely Operated Vehicle), built for the **MATE ROV Competition — Pioneer Division** and evaluated as a candidate platform for field work with the **National Institute of Oceanography and Fisheries (NIOF), Egypt**.

Team Titan is a rookie team from Delta University for Science & Technology, Egypt, competing in MATE's Pioneer class for first-time college/university teams.

Source reference material (competition manuals, commercial ROV brochures, and the team's own internal planning documents) lives in [`00-reference/`](00-reference/) and is shared across both language sections below.

---

## What's in this repo

| # | Report | What it covers |
|---|---|---|
| 01 | MATE Pioneer Competition Analysis | Full breakdown of the MATE Pioneer division: eligibility rules, scoring system, mission tasks, 2026 World Championship results, deadlines, and everything new for the 2026 season. |
| 02 | Team Titan Status Report | An honest audit of what Team Titan has actually built and documented so far — mechanical, electrical, software, AI, and business deliverables — mapped against MATE's requirements and against a professional survey-ROV benchmark for the NIOF track. |
| 03 | Vision AI Architecture Report | A recommended computer-vision architecture (onboard edge inference on a Jetson Orin Nano, YOLO11/YOLO26, dataset selection, bill of materials, and a phased implementation plan) for diver detection/tracking and object detection. |
| 04 | Validation Report | An independent audit of the Vision AI Architecture Report against the MATE Pioneer manual, the FIFISH commercial ROV reference, and a technical fact-check — with corrections logged. |
| 05 | Vision Lock & Diver Detection Research Report | A step-by-step implementation plan for Vision Lock and diver detection, a Raspberry Pi vs. Jetson Nano hardware comparison (with a Jetson Orin Nano contingency), the full 12-output perception-pipeline schema, an 8-condition robustness plan, required datasets/libraries, and a suggested end-to-end timeline. |

---

## English

- [01 — MATE Pioneer Competition Analysis](english/01-mate-pioneer-competition-analysis.md)
- [02 — Team Titan Status Report](english/02-team-titan-status-report.md)
- [03 — Vision AI Architecture Report](english/03-vision-ai-architecture-report.md)
- [04 — Validation Report](english/04-validation-report.md)
- [05 — Vision Lock & Diver Detection Research Report](english/05-vision-lock-diver-detection-research.md)

---

## العربية

- [01 — تحليل منافسة MATE Pioneer](arabic/01-mate-pioneer-competition-analysis.md)
- [02 — تقرير حالة فريق Titan](arabic/02-team-titan-status-report.md)
- [03 — تقرير معمارية الرؤية بالذكاء الاصطناعي](arabic/03-vision-ai-architecture-report.md)
- [04 — تقرير التحقق والمراجعة](arabic/04-validation-report.md)
- [05 — تقرير بحثي: قفل الرؤية (Vision Lock) وكشف الغطاسين](arabic/05-vision-lock-diver-detection-research.md)

---

## Reference material

[`00-reference/`](00-reference/) contains the shared, language-agnostic source material used across both report sections: the MATE competition manual, commercial ROV reference brochures, the team's internal software task breakdown, and supporting diagrams.
