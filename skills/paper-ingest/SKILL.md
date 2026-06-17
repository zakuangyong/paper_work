---
name: paper-ingest
description: Download, parse, and normalize paper artifacts such as PDFs, abstracts, project pages, figures, tables, code links, and supplementary materials. Use when converting a discovered paper into structured text and artifacts ready for method analysis.
---

# Paper Ingest

Use this skill after discovery. The goal is to turn paper artifacts into reliable analysis inputs.

## Workflow

1. Resolve paper URLs: abstract page, PDF, project page, code, supplementary material.
2. Download PDFs with `scripts/download_pdf.py` or `paper-work download-pdf`.
3. Extract PDF text with `scripts/parse_pdf.py`.
4. Extract project, code, and dataset links with `scripts/extract_links.py`.
5. Preserve page markers and section headers when possible.
6. Capture links and artifact hints:
   - GitHub, GitLab, Hugging Face, project homepage.
   - Dataset names and benchmark tables.
   - Training or inference commands.
7. Normalize output to `templates/parsed_paper.schema.json`.

## Parsing Rules

Use `references/pdf_parsing_rules.md` when text is noisy or section reconstruction matters.

Do not discard equations, ablation tables, or implementation sections. These often contain the most important reproducibility information.
