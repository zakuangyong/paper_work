# 3D Reconstruction Taxonomy

Core dimensions:

- Input: posed images, unposed images, monocular video, RGB-D, LiDAR, point cloud, text/image prompt.
- Representation: mesh, voxel, point cloud, implicit field, signed distance field, NeRF, 3D Gaussian Splatting.
- Geometry: depth prior, normal prior, epipolar constraint, multi-view consistency, SLAM pose graph.
- Rendering: volume rendering, rasterization, differentiable splatting, mesh rasterization.
- Optimization: per-scene optimization, feed-forward prediction, hybrid initialization plus refinement.
- Metrics: PSNR, SSIM, LPIPS, Chamfer Distance, F-score, depth error, trajectory error.

3DGS-specific checkpoints:

- Initialization source.
- Densification and pruning policy.
- Opacity, scale, rotation, and color parameterization.
- Regularization for geometry, normals, depth, or appearance.
- Rendering speed and memory footprint.

NeRF-specific checkpoints:

- Sampling strategy.
- Encoding or hash grid.
- Density/color network structure.
- Pose assumptions.
- Scene bounds and background handling.

