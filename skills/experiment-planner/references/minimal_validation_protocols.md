# Minimal Validation Protocols

Image segmentation:

- Run inference on 5 to 20 images.
- Save masks and overlay visualizations.
- Compute mIoU only if labels are available.

3D reconstruction:

- Run one provided demo scene.
- Save rendered views and geometry artifact.
- Record training or optimization time, GPU memory, and final metric if available.

3D Gaussian Splatting:

- Verify data conversion.
- Run a short optimization budget.
- Render one training view and one held-out view.
- Record FPS, memory, and visual failure modes.

3D segmentation:

- Run inference on one small scene or point cloud.
- Save colored point cloud or mesh output.
- Compute mIoU or AP only when labels and official scripts are easy to run.

Depth estimation:

- Run inference on 10 images.
- Save depth maps and colorized previews.
- Compute AbsRel/RMSE if ground truth exists.

