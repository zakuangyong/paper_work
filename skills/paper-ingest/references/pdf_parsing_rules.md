# PDF Parsing Rules

Keep page markers in extracted text:

```text
[page 1]
...
```

Prioritize these sections when present:

- Abstract
- Introduction
- Method
- Approach
- Experiments
- Implementation Details
- Appendix
- Supplementary Material

Link extraction targets:

- GitHub or GitLab URLs.
- Project pages.
- Hugging Face models or datasets.
- Dataset homepages.
- Demo pages.

For CV and 3D papers, preserve table captions and metric names because they are needed for experiment planning.

