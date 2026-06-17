---
name: experiment-planner
description: Create minimal validation plans for CV, image algorithm, 3D reconstruction, 3D segmentation, point cloud, NeRF, Gaussian Splatting, and depth papers. Use when turning method analysis and reproducibility audit results into smoke tests, subset benchmarks, datasets, commands, metrics, and expected outputs.
---

# Experiment Planner

Use this skill to produce a small validation plan, not a full paper reproduction.

## Workflow

1. Read `references/dataset_catalog.md` for candidate datasets.
2. Read `references/minimal_validation_protocols.md` for task-specific checks.
3. Choose the smallest experiment that can falsify or support the paper's key claim.
4. Define:
   - dataset subset,
   - environment,
   - commands,
   - expected artifacts,
   - metrics,
   - runtime and GPU assumptions,
   - stop conditions.
5. Output `templates/experiment_plan.schema.json`.

Prefer a 10-minute smoke test over a multi-day benchmark unless the user explicitly asks for full reproduction.

