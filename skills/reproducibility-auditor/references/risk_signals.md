# Reproducibility Risk Signals

High-risk signals:

- Custom CUDA or C++ extensions without prebuilt wheels.
- Dataset preprocessing hidden in shell scripts or notebooks.
- Missing pretrained weights for large models.
- No expected metric or sample output.
- No commit hash in project page or paper.
- Dependencies pinned to obsolete CUDA, PyTorch, or MinkowskiEngine versions.

Positive signals:

- Dockerfile or environment file.
- Small demo input included.
- Download script for weights.
- Evaluation command matching paper tables.
- Active issue responses.
- Clear license.

3D-specific risks:

- Camera coordinate conventions are undocumented.
- Intrinsics and extrinsics are assumed in a specific dataset format.
- Sparse convolution libraries are version-sensitive.
- Large scene assets are not mirrored.
- Rendering kernels require exact CUDA and compiler versions.

