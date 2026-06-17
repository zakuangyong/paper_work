from paper_work.storage import connect, get_paper, init_db, upsert_paper


def test_storage_roundtrip(tmp_path) -> None:
    db_path = tmp_path / "paper.sqlite3"
    init_db(db_path)
    paper = {
        "id": "x1",
        "title": "Test Paper",
        "authors": ["A"],
        "summary": "A summary",
        "categories": ["cs.CV"],
        "primary_category": "cs.CV",
    }
    with connect(db_path) as conn:
        upsert_paper(conn, paper)
        conn.commit()
        stored = get_paper(conn, "x1")
    assert stored is not None
    assert stored["authors"] == ["A"]
    assert stored["categories"] == ["cs.CV"]

