---
name: report-writer
description: Write concise paper cards, method notes, reproduction notes, comparison tables, and validation reports for CV, 3D reconstruction, 3D segmentation, and related papers. Use after discovery, method analysis, reproducibility audit, or experiment planning to generate readable Markdown reports.
---

# Report Writer

Use this skill to turn structured records into human-readable reports.

## Workflow

1. Use `templates/paper_card.md` for one-paper summaries.
2. Use `templates/validation_report.md` after running or planning a validation.
3. Keep claims traceable to parsed paper fields, code audit fields, or experiment logs.
4. Separate:
   - what the paper claims,
   - what the method actually changes,
   - what has been verified locally,
   - what remains uncertain.

Prefer short reports that help decide whether to read, reproduce, or ignore the paper.

`paper-work run` writes generated paper cards into `reports/` automatically.
