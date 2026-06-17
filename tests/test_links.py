from paper_work.links import classify_links, extract_urls


def test_extract_and_classify_links() -> None:
    text = (
        "Project page: https://example.github.io/paper. "
        "Code: https://github.com/example/repo. "
        "Dataset: https://huggingface.co/datasets/example/data"
    )
    links = classify_links(extract_urls(text))
    assert links.project_url == "https://example.github.io/paper"
    assert links.code_url == "https://github.com/example/repo"
    assert links.dataset_urls == ["https://huggingface.co/datasets/example/data"]

