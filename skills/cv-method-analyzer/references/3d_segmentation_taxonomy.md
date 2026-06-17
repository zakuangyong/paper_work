# 3D Segmentation Taxonomy

Core dimensions:

- Input representation: point cloud, voxel, mesh, RGB-D frames, multi-view images, Gaussian map.
- Task: semantic segmentation, instance segmentation, panoptic segmentation, open-vocabulary segmentation, part segmentation.
- Feature source: PointNet-style, sparse convolution, transformer, multi-view 2D features, CLIP, SAM, DINOv2.
- Fusion: projection, lifting, cross-attention, feature distillation, temporal aggregation.
- Label source: dense labels, pseudo labels, language labels, 2D masks lifted into 3D.
- Metrics: mIoU, mAcc, AP, PQ, coverage, boundary F1, latency, memory.

Common engineering risks:

- Dataset preprocessing is underspecified.
- Coordinate frames and camera intrinsics are fragile.
- Sparse convolution dependencies are version-sensitive.
- Evaluation scripts differ from official benchmark servers.
- Open-vocabulary claims may depend heavily on prompt choices.

