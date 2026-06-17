from paper_work.discovery import _build_search_query


def test_build_search_query_defaults_to_categories() -> None:
    assert _build_search_query("", ["cs.CV"]) == "(cat:cs.CV)"


def test_build_search_query_combines_text_and_categories() -> None:
    query = _build_search_query("3D segmentation", ["cs.CV", "cs.LG"])
    assert 'all:"3D segmentation"' in query
    assert "cat:cs.CV OR cat:cs.LG" in query

