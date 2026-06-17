---
name: cv-method-analyzer
description: Analyze computer vision, image algorithm, 3D reconstruction, 3D segmentation, point cloud, NeRF, Gaussian Splatting, depth estimation, and multimodal 3D papers. Use when extracting method structure, novelty, datasets, metrics, losses, pipelines, assumptions, failure modes, and minimal validation ideas from a parsed paper.
---

# CV Method Analyzer

Use this skill to produce structured method understanding for CV and 3D papers.

## Workflow

1. Identify task family: image algorithm, 2D segmentation, depth, 3D reconstruction, 3D segmentation, point cloud, NeRF, 3DGS, SLAM, or multimodal 3D.
2. Read the matching reference:
   - `references/cv_taxonomy.md`
   - `references/3d_reconstruction_taxonomy.md`
   - `references/3d_segmentation_taxonomy.md`
3. Extract method structure into `templates/method_analysis.schema.json`.
4. Separate claimed novelty from actual mechanism.
5. List engineering risks and likely failure cases.
6. Propose one minimal validation experiment.

Use the project LLM layer through `paper-work analyze` when a parsed paper record exists. If no `OPENAI_API_KEY` is configured, the command returns a conservative rule-based fallback and should mark uncertainty explicitly.

## Analysis Rules

Prefer concrete mechanics over high-level adjectives. Explain what changes in the pipeline, representation, loss, data, or optimization.

Flag vague contributions such as "simple yet effective", "unified framework", or "plug-and-play" unless the paper gives a specific mechanism.
