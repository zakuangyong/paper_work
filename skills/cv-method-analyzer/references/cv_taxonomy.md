# CV Taxonomy

Common image algorithm dimensions:

- Task: classification, detection, semantic segmentation, instance segmentation, panoptic segmentation, depth, optical flow, restoration, matching.
- Input: single image, video, multi-view images, RGB-D, events, thermal, language-conditioned image.
- Backbone: CNN, ViT, Swin, ConvNeXt, diffusion U-Net, DINOv2, SAM encoder, CLIP.
- Head: decoder, mask head, detection head, depth head, matching head.
- Supervision: fully supervised, weakly supervised, self-supervised, synthetic-to-real, distillation.
- Loss: cross entropy, Dice, focal, contrastive, photometric, perceptual, regularization.
- Evaluation: mIoU, AP, F1, RMSE, AbsRel, PSNR, SSIM, LPIPS, runtime, memory.

Method novelty usually appears in:

- Representation change.
- Architecture block.
- Training data or synthetic pipeline.
- Loss or regularization.
- Inference procedure.
- Foundation model adaptation.

