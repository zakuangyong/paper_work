---
name: reproducibility-auditor
description: Audit whether a paper can be reproduced or quickly validated by inspecting code repositories, model weights, datasets, dependency files, CUDA extensions, documentation, scripts, issues, and releases. Use for CV, 3D reconstruction, 3D segmentation, NeRF, Gaussian Splatting, and point cloud papers after code or project links are found.
---

# Reproducibility Auditor

Use this skill after paper ingest or method analysis identifies code or artifact links.

## Workflow

1. Inspect repository metadata with `scripts/inspect_github_repo.py`.
2. Check for reproducibility signals:
   - README with setup and inference commands.
   - Environment files.
   - Pretrained weights.
   - Dataset preparation instructions.
   - Demo or evaluation scripts.
   - Recent commits, issues, releases, and license.
3. Check for risk signals:
   - Custom CUDA extensions.
   - Hard-coded local paths.
   - Missing dataset preprocessing.
   - Unpinned dependency versions.
   - Very old framework versions.
4. Produce `templates/repro_score.schema.json`.

## Scoring

- `A`: code, weights, data instructions, and demo or eval command are present.
- `B`: code is present, but one important artifact is missing or fragile.
- `C`: code is partial, unofficial, or requires significant reconstruction.
- `D`: no usable code path.

Always include a short `next_action` field that says what to try first.

