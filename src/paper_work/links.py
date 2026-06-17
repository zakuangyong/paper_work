from __future__ import annotations

import html
import re
import urllib.request
from dataclasses import dataclass


URL_RE = re.compile(r"https?://[^\s)<>\"]+")
HREF_RE = re.compile(r"href=[\"']([^\"']+)[\"']", re.IGNORECASE)

DATASET_HINTS = (
    "dataset",
    "huggingface.co/datasets",
    "kaggle.com",
    "scannet",
    "semantic-kitti",
    "semantic-kitti.org",
    "modelnet",
    "shapenet",
)


@dataclass(frozen=True)
class LinkSet:
    project_url: str | None
    code_url: str | None
    dataset_urls: list[str]
    other_urls: list[str]

    def as_dict(self) -> dict[str, object]:
        return {
            "project_url": self.project_url,
            "code_url": self.code_url,
            "dataset_urls": self.dataset_urls,
            "other_urls": self.other_urls,
        }


def fetch_html(url: str) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": "paper_work/0.1"})
    with urllib.request.urlopen(request, timeout=30) as response:
        raw = response.read(2_000_000)
    return raw.decode("utf-8", errors="ignore")


def extract_urls(text: str) -> list[str]:
    urls = set()
    for value in URL_RE.findall(text):
        urls.add(value.rstrip(".,;:"))
    for value in HREF_RE.findall(text):
        if value.startswith("http"):
            urls.add(html.unescape(value).rstrip(".,;:"))
    return sorted(urls)


def classify_links(urls: list[str]) -> LinkSet:
    project_url = None
    code_url = None
    dataset_urls: list[str] = []
    other_urls: list[str] = []

    for url in urls:
        lower = url.lower()
        if "github.com" in lower or "gitlab.com" in lower:
            code_url = code_url or url
        elif any(hint in lower for hint in DATASET_HINTS):
            dataset_urls.append(url)
        elif (
            "github.io" in lower
            or "project" in lower
            or "demo" in lower
            or "huggingface.co/spaces" in lower
        ):
            project_url = project_url or url
        else:
            other_urls.append(url)

    return LinkSet(
        project_url=project_url,
        code_url=code_url,
        dataset_urls=sorted(set(dataset_urls)),
        other_urls=sorted(set(other_urls)),
    )


def extract_paper_links(
    paper: dict[str, object],
    parsed_text: str = "",
    include_abs_page: bool = True,
) -> LinkSet:
    text_parts = [
        str(paper.get("summary") or ""),
        parsed_text,
    ]
    if include_abs_page and paper.get("abs_url"):
        try:
            text_parts.append(fetch_html(str(paper["abs_url"])))
        except Exception:
            pass
    return classify_links(extract_urls("\n".join(text_parts)))

