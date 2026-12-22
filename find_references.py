"""Search the Open UI index for interaction examples."""

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

SOURCE = "https://raw.githubusercontent.com/21ar/open-ui/main/"
CACHE = Path.home() / ".cache" / "ui-reference"
SECTIONS = ("shots", "motion", "appsites", "snippets", "storyboards")
WEIGHTS = {"title": 5, "tags": 3, "app": 2, "description": 1}
STOPWORDS = frozenset(
    ["a", "an", "and", "for", "in", "my", "of", "on", "the", "to", "with"]
)


def fetch(path: str, *, refresh: bool = False) -> Path:
    """Return a cached copy of a repository file, downloading it if needed."""
    target = (CACHE / path).resolve()
    if not target.is_relative_to(CACHE.resolve()):
        raise ValueError(f"Unsafe path in index: {path}")
    if target.exists() and not refresh:
        return target
    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_name(target.name + ".part")
    with urlopen(SOURCE + quote(path), timeout=60) as response:
        partial.write_bytes(response.read())
    partial.replace(target)
    return target


def load_section(section: str, *, refresh: bool = False) -> list[dict]:
    path = fetch(f"library/index/{section}.json", refresh=refresh)
    return json.loads(path.read_text(encoding="utf-8"))


def tokenize(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower())) - STOPWORDS


def tags_of(record: dict) -> list[str]:
    tags = record.get("Interaction", []) + record.get("motion_tags", [])
    return sorted(set(tags))


def score(record: dict, terms: set[str]) -> int:
    """Add up, for each query term, the weight of the best field it appears in."""
    fields = record.get("fields", {})
    texts = {
        "title": record.get("title", ""),
        "tags": " ".join(tags_of(record)).replace("_", " "),
        "app": record.get("app", ""),
        "description": fields.get("Long Description")
        or fields.get("Short Description")
        or "",
    }
    words = {name: tokenize(text) for name, text in texts.items()}
    return sum(
        max((WEIGHTS[name] for name in words if term in words[name]), default=0)
        for term in terms
    )


def search(records: list[tuple[str, dict]], query: str, *, limit: int = 5) -> list:
    """Return the best (section, record) pairs for a query, best first."""
    terms = tokenize(query)
    scored = [(score(record, terms), section, record) for section, record in records]
    matches = [item for item in scored if item[0] > 0]
    matches.sort(key=lambda item: item[0], reverse=True)
    return [(section, record) for _, section, record in matches[:limit]]


def describe(section: str, record: dict) -> str:
    fields = record.get("fields", {})
    summary = fields.get("Long Description") or fields.get("Short Description") or ""
    return (
        f"{section} {record['id']} | {record['app']} | {record['title']}\n"
        f"  tags: {', '.join(tags_of(record))}\n"
        f"  {summary}"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", help="gesture, component or effect to look for")
    parser.add_argument("--section", choices=SECTIONS, help="search one collection")
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--refresh", action="store_true", help="download again")
    args = parser.parse_args()
    sections = [args.section] if args.section else SECTIONS
    try:
        records = [
            (section, record)
            for section in sections
            for record in load_section(section, refresh=args.refresh)
        ]
    except (OSError, ValueError) as error:
        sys.exit(f"Could not load the Open UI index: {error}")
    results = search(records, args.query, limit=args.limit)
    if not results:
        sys.exit("No matches. Try fewer or more general words.")
    print("\n\n".join(describe(*result) for result in results))


if __name__ == "__main__":
    main()
