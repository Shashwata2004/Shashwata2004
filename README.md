# Shashwata Nandi

**Full-stack developer working on applied AI and evidence review.**

I build computer vision and full-stack tools that let people trace a result back to its source. My projects range from mapping defects on fabric rolls and checking factory reports to turning operator notes into a validated energy schedule.

<picture>
  <source media="(prefers-reduced-motion: no-preference)" srcset="./assets/inspection.svg">
  <img src="./assets/inspection-static.svg" alt="A woven fabric sample connects to a checked evidence record.">
</picture>

## Tech Stack

<p align="center">
  <img src="./assets/stack/python.svg" alt="Python">
  <img src="./assets/stack/typescript.svg" alt="TypeScript">
  <img src="./assets/stack/react.svg" alt="React">
  <img src="./assets/stack/nextjs.svg" alt="Next.js">
  <img src="./assets/stack/java.svg" alt="Java">
  <img src="./assets/stack/spring-boot.svg" alt="Spring Boot">
  <br>
  <img src="./assets/stack/opencv.svg" alt="OpenCV">
  <img src="./assets/stack/yolox.svg" alt="YOLOX">
  <img src="./assets/stack/pytorch.svg" alt="PyTorch">
  <img src="./assets/stack/onnx-runtime.svg" alt="ONNX Runtime">
  <img src="./assets/stack/numpy.svg" alt="NumPy">
  <br>
  <img src="./assets/stack/fastapi.svg" alt="FastAPI">
  <img src="./assets/stack/docker.svg" alt="Docker">
  <img src="./assets/stack/supabase.svg" alt="Supabase">
  <img src="./assets/stack/postgresql.svg" alt="PostgreSQL">
  <img src="./assets/stack/github-actions.svg" alt="GitHub Actions">
</p>

## Selected projects

### [ThreadEye AI](https://github.com/Shashwata2004/threadeye-ai)

Fabric inspection prototype that maps detected defects to positions on a roll. Inspectors can correct detections, review four-point scores, and export photo-backed reports. I worked on fine-tuning YOLOX-S, integrating CPU inference with ONNX Runtime, and building inspector workflows. The training pipeline groups near-duplicate images before splitting the dataset. We evaluated the detector on simulated line-scan footage. [Model evaluation](https://github.com/Shashwata2004/threadeye-ai/blob/main/docs/impact/REPORT.md)

*Python · PyTorch · YOLOX-S · ONNX Runtime · OpenCV · NumPy · FastAPI · Next.js*

### [SafetyProof AI](https://github.com/Shashwata2004/SafetyProof)

Review workspace for garment-factory inspection reports. It reads English and Bangla PDFs, flags findings for review, and links each cited passage to its source page. I worked on document validation, reviewer workflows, and follow-up inspections. [Evaluation harness](https://github.com/Shashwata2004/SafetyProof/tree/main/evaluation)

*Python · FastAPI · Tesseract · Gemini · Next.js · Supabase*

### [GridWise](https://github.com/Shashwata2004/BUP_HT)

Energy scheduling API that extracts constraints from operator notes, solves a 24-hour solar, battery, and grid schedule, and independently checks the plan before returning it.

*Python · FastAPI · Pydantic · Groq · SciPy/HiGHS*

### [Football League Management](https://github.com/Shashwata2004/football-league-management)

DBMS course project that handles registrations, fixture generation, lineup approvals, match simulation, and standings. The web app and API share TypeScript schemas, with relational constraints and tests for league rules.

*TypeScript · Next.js · Express · PostgreSQL · Zod*

[Travel & Tourism](https://github.com/Shashwata2004/Travel-Tourism) pairs a JavaFX booking client with a Spring Boot REST API and PostgreSQL.

Also see [Smart Office Monitor](https://github.com/Shashwata2004/Techathon2026-DU_Synapse), a live WebSocket dashboard and Discord bot for simulated office energy use.

## GitHub activity

**367 contributions across 48 active days** in GitHub’s 2026 calendar through 28 November 2026.

<picture>
  <source media="(prefers-reduced-motion: no-preference)" srcset="./assets/activity-scan.svg">
  <img src="./assets/activity.svg" alt="GitHub contribution heatmap from 31 May to 28 November 2026. Brighter cells indicate days with more contributions.">
</picture>

31 May–28 November 2026 · [Replay the scan](./assets/activity-scan.svg?raw=true) · [View contribution history](https://github.com/Shashwata2004?tab=overview#js-contribution-activity)

<!-- Refresh the heatmap with python3 scripts/render_contributions.py and update the dates and totals above. -->

## Connect

For questions or collaboration around fabric inspection and model evaluation, [start a thread in ThreadEye’s issue tracker](https://github.com/Shashwata2004/threadeye-ai/issues). [Browse all repositories](https://github.com/Shashwata2004?tab=repositories).
