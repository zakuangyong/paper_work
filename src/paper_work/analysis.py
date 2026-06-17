from __future__ import annotations

from typing import Any

from paper_work.llm import LLMClient


def infer_task_type(text: str) -> str:
    lower = text.lower()
    if "gaussian splatting" in lower or "3dgs" in lower:
        return "3d_gaussian_splatting"
    if "nerf" in lower:
        return "nerf_reconstruction"
    if "point cloud" in lower and "segmentation" in lower:
        return "point_cloud_segmentation"
    if "3d segmentation" in lower or "semantic scene" in lower:
        return "3d_segmentation"
    if "depth" in lower:
        return "depth_estimation"
    if "reconstruction" in lower:
        return "3d_reconstruction"
    if "segmentation" in lower:
        return "image_segmentation"
    return "computer_vision"


def analyze_method(
    paper: dict[str, Any],
    parsed_text: str = "",
    llm: LLMClient | None = None,
) -> dict[str, Any]:
    llm = llm or LLMClient()
    text = f"{paper.get('title', '')}\n\n{paper.get('summary', '')}\n\n{parsed_text[:12000]}"
    task_type = infer_task_type(text)
    fallback = {
        "paper_id": paper["id"],
        "task_type": task_type,
        "input_modalities": _guess_modalities(text),
        "representation": _guess_representation(text),
        "one_sentence_method": paper.get("summary", "")[:500],
        "core_pipeline": _fallback_pipeline(task_type),
        "key_losses": [],
        "training_strategy": "Not extracted by rule-based fallback.",
        "inference_cost": "Unknown.",
        "claimed_contributions": [],
        "actual_novelty": "Requires LLM or manual review to separate claim from mechanism.",
        "datasets": _guess_datasets(text),
        "metrics": _guess_metrics(text),
        "baselines": [],
        "likely_failure_cases": [],
        "engineering_risks": ["PDF text was not fully analyzed by an LLM."],
        "minimal_validation": _minimal_validation(task_type),
    }
    system = (
        "You analyze CV and 3D vision papers. Return only JSON matching the method analysis "
        "schema. Be concrete about pipeline, representation, losses, datasets, metrics, "
        "novelty, risks, and minimal validation."
    )
    user = f"Paper record and extracted text:\n{text}"
    payload = llm.complete_json(system, user, fallback)
    payload.setdefault("paper_id", paper["id"])
    return payload


def plan_experiment(
    paper: dict[str, Any],
    method: dict[str, Any],
    repro: dict[str, Any] | None = None,
    llm: LLMClient | None = None,
) -> dict[str, Any]:
    llm = llm or LLMClient()
    repro = repro or {}
    task_type = method.get("task_type") or infer_task_type(str(method))
    fallback = {
        "paper_id": paper["id"],
        "goal": f"Run a minimal validation for {task_type}.",
        "dataset": _dataset_for_task(str(task_type)),
        "environment": {
            "python": None,
            "pytorch": None,
            "cuda": None,
            "gpu_memory_gb": None,
        },
        "steps": [
            "Clone or download the official implementation if available.",
            "Create the environment from the repository dependency file.",
            "Run one demo or a tiny dataset subset.",
            "Save output artifacts and logs.",
        ],
        "commands": [],
        "expected_artifacts": ["stdout log", "sample output visualization"],
        "metrics": method.get("metrics", []),
        "success_criteria": "The demo or tiny subset completes and produces plausible outputs.",
        "risks": repro.get("risk_signals", method.get("engineering_risks", [])),
    }
    system = "Create minimal CV/3D validation plans. Return only JSON."
    user = f"Paper: {paper}\nMethod: {method}\nRepro audit: {repro}"
    payload = llm.complete_json(system, user, fallback)
    payload.setdefault("paper_id", paper["id"])
    return payload


def write_paper_card(
    paper: dict[str, Any],
    method: dict[str, Any],
    repro: dict[str, Any],
    plan: dict[str, Any],
) -> str:
    return "\n".join(
        [
            f"# {paper.get('title', 'Untitled')}",
            "",
            f"- Paper: {paper.get('abs_url')}",
            f"- PDF: {paper.get('pdf_url')}",
            f"- Code: {paper.get('code_url') or repro.get('url') or 'not found'}",
            f"- Area: {method.get('task_type', 'unknown')}",
            f"- Repro score: {repro.get('reproducibility_score', repro.get('score', 'unknown'))}",
            "",
            "## One Sentence",
            "",
            str(method.get("one_sentence_method", "")),
            "",
            "## Method",
            "",
            "\n".join(f"- {step}" for step in method.get("core_pipeline", [])),
            "",
            "## What Is Actually New",
            "",
            str(method.get("actual_novelty", "")),
            "",
            "## Datasets And Metrics",
            "",
            f"- Datasets: {', '.join(method.get('datasets', [])) or 'unknown'}",
            f"- Metrics: {', '.join(method.get('metrics', [])) or 'unknown'}",
            "",
            "## Minimal Validation",
            "",
            str(plan.get("goal", "")),
            "",
            "## Risks",
            "",
            "\n".join(f"- {risk}" for risk in plan.get("risks", [])),
        ]
    )


def _guess_modalities(text: str) -> list[str]:
    lower = text.lower()
    modalities = []
    for name in ["rgb", "rgb-d", "lidar", "point cloud", "multi-view", "monocular", "video"]:
        if name in lower:
            modalities.append(name)
    return modalities


def _guess_representation(text: str) -> str | None:
    lower = text.lower()
    if "gaussian splatting" in lower:
        return "3D Gaussian Splatting"
    if "nerf" in lower:
        return "NeRF"
    if "mesh" in lower:
        return "mesh"
    if "point cloud" in lower:
        return "point cloud"
    if "voxel" in lower:
        return "voxel"
    return None


def _guess_datasets(text: str) -> list[str]:
    names = ["ScanNet", "S3DIS", "SemanticKITTI", "KITTI", "NYU", "DTU", "LLFF", "COCO", "ADE20K"]
    lower = text.lower()
    return [name for name in names if name.lower() in lower]


def _guess_metrics(text: str) -> list[str]:
    names = ["mIoU", "AP", "PSNR", "SSIM", "LPIPS", "RMSE", "AbsRel", "Chamfer", "F-score"]
    lower = text.lower()
    return [name for name in names if name.lower() in lower]


def _fallback_pipeline(task_type: str) -> list[str]:
    if "segmentation" in task_type:
        return ["load input", "extract features", "predict masks or labels", "evaluate segmentation"]
    if "reconstruction" in task_type or "nerf" in task_type or "splatting" in task_type:
        return ["load scene inputs", "estimate or use geometry representation", "optimize/render", "evaluate views or geometry"]
    return ["load input", "run model", "evaluate outputs"]


def _minimal_validation(task_type: str) -> str:
    if "segmentation" in task_type:
        return "Run inference on one small labeled scene or 10 images and inspect masks plus mIoU if labels exist."
    if "reconstruction" in task_type or "nerf" in task_type or "splatting" in task_type:
        return "Run one tiny scene or short optimization budget and render held-out previews."
    return "Run the official demo on a tiny input set and save logs and outputs."


def _dataset_for_task(task_type: str) -> dict[str, str | None]:
    if "segmentation" in task_type and "3d" in task_type:
        return {"name": "ScanNet", "subset": "one small scene", "download_url": None}
    if "point_cloud" in task_type:
        return {"name": "ShapeNet part", "subset": "small category subset", "download_url": None}
    if "reconstruction" in task_type or "nerf" in task_type or "splatting" in task_type:
        return {"name": "DTU or LLFF", "subset": "one sample scene", "download_url": None}
    if "depth" in task_type:
        return {"name": "NYU Depth V2", "subset": "10 images", "download_url": None}
    return {"name": "COCO or local sample", "subset": "10 images", "download_url": None}

