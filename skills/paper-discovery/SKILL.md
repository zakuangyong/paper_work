---
name: paper-discovery
description: Discover and normalize research papers for CV, image algorithms, 3D reconstruction, 3D segmentation, NeRF, Gaussian Splatting, point clouds, depth estimation, and related arXiv or conference feeds. Use when collecting new candidate papers, filtering by categories or keywords, or producing structured paper metadata for downstream analysis.
---

# Paper Discovery

Use this skill to find candidate papers and normalize them into a stable paper record.

## Workflow

1. Build the search scope from `references/category_rules.md`.
2. Fetch papers with `scripts/fetch_arxiv.py` or the shared CLI.
3. Normalize each paper to `templates/paper_record.schema.json`.
4. Prefer high-signal papers:
   - Recent `cs.CV` papers with code, project pages, or strong task relevance.
   - Cross-listed papers in `cs.LG`, `cs.GR`, `eess.IV`, `cs.RO`, or `stat.ML`.
   - Papers mentioning datasets or benchmarks relevant to the target workflow.
5. Deduplicate by arXiv id, title, and canonical URL.

## Output Expectations

Return JSON records. Do not return only prose summaries. Include `discovery_reason` so later stages can explain why the paper was selected.

## Commands

```powershell
python skills/paper-discovery/scripts/fetch_arxiv.py --query "3D Gaussian Splatting" --category cs.CV --max-results 20
paper-work discover --query "point cloud segmentation" --category cs.CV --category cs.RO
```

