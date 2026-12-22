import pytest

import find_references
from extract_frames import find_record, frame_times, video_of


def make_record(record_id: str, **overrides: object) -> dict:
    record = {"id": record_id, "app": "Demo", "title": "", "Interaction": []}
    return record | overrides


@pytest.fixture
def records() -> list[tuple[str, dict]]:
    return [
        ("shots", make_record("1", title="Bottom sheet drag")),
        ("shots", make_record("2", Interaction=["Bottom_Sheet"])),
        ("motion", make_record("3", fields={"Long Description": "A sheet."})),
        ("motion", make_record("4", title="Confetti")),
    ]


def test_search_ranks_title_above_tags_above_description(records):
    results = find_references.search(records, "bottom sheet")

    assert [record["id"] for _, record in results] == ["1", "2", "3"]


@pytest.mark.parametrize("query", ["", "the", "carousel"])
def test_search_returns_nothing_without_a_match(records, query):
    assert find_references.search(records, query) == []


def test_search_respects_limit(records):
    assert len(find_references.search(records, "sheet", limit=1)) == 1


def test_fetch_rejects_paths_outside_the_cache(tmp_path, monkeypatch):
    monkeypatch.setattr(find_references, "CACHE", tmp_path)

    with pytest.raises(ValueError, match="Unsafe path"):
        find_references.fetch("../outside.json")


def test_frame_times_samples_the_middle_of_each_slice():
    assert frame_times(0, 8, count=4) == [1.0, 3.0, 5.0, 7.0]


@pytest.mark.parametrize(("start", "end", "count"), [(0, 8, 0), (5, 5, 2), (-1, 3, 2)])
def test_frame_times_rejects_invalid_ranges(start, end, count):
    with pytest.raises(ValueError):
        frame_times(start, end, count=count)


def test_find_record_keeps_leading_zeros():
    assert find_record([make_record("007")], "007")["id"] == "007"


def test_video_of_returns_path_and_duration():
    media = [
        {"file": "a/poster.png"},
        {"file": "a/video.mp4", "quality": {"duration": "2.5"}},
    ]

    assert video_of(make_record("1", media=media)) == ("library/a/video.mp4", 2.5)
