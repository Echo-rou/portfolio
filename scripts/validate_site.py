#!/usr/bin/env python3
"""Fast static checks for the public portfolio site.

Checks local links, fragments, static assets, required public links, and
basic metadata without third-party dependencies. Intended for CI and local use.
"""

from __future__ import annotations

import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent

REQUIRED_FILES = [
    "index.html",
    "site.css",
    "site.js",
    "README.md",
    "assets/edc2026-pipeline.svg",
    "assets/review-flow.svg",
    "assets/sync-arch.svg",
    "projects/ballvision.html",
    "projects/lan-review.html",
    "projects/work-experience.html",
    "projects/shuweibei-2026-b.html",
]

REQUIRED_INDEX_IDS = [
    "main",
    "hero",
    "portfolio",
    "achievements",
    "about",
    "skills",
    "contact",
    "project-ballvision",
    "project-lan-review",
    "project-work-experience",
    "project-shuweibei-2026-b",
]

REQUIRED_PUBLIC_LINKS = [
    "https://github.com/Echo-rou/edc2026-h-vision",
    "https://github.com/Echo-rou/edc2026-h-vision#11-fps-与延迟指标",
    "https://github.com/Echo-rou/lan-review-tool",
    "https://github.com/Echo-rou/work-experience-flutter",
    "https://github.com/Echo-rou/shuweibei-2026-b",
]

REQUIRED_TEXT = [
    "约 82",
    "约 31.5",
    "团队一等奖",
    "团队奖项",
]


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: set[str] = set()
        self.duplicate_ids: list[str] = []
        self.refs: list[tuple[str, str, str]] = []
        self.lang: str | None = None
        self.title = ""
        self.canonical: str | None = None
        self.meta_description = ""
        self.meta_viewport = False
        self.main_count = 0
        self.h1_count = 0
        self._in_title = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {name: (value or "") for name, value in attrs}
        if tag == "html":
            self.lang = values.get("lang")
        if tag == "main":
            self.main_count += 1
        if tag == "h1":
            self.h1_count += 1
        if tag == "title":
            self._in_title = True
        if tag == "link":
            rels = values.get("rel", "").split()
            if "canonical" in rels:
                self.canonical = values.get("href")
                return
            if not any(rel in {"stylesheet", "icon", "preload", "manifest"} for rel in rels):
                return
        if tag == "meta":
            name = values.get("name", "").lower()
            prop = values.get("property", "").lower()
            if name == "description":
                self.meta_description = values.get("content", "")
            if name == "viewport":
                self.meta_viewport = True
            if prop == "og:url":
                self.canonical = self.canonical or values.get("content")
        if "id" in values:
            ident = values["id"]
            if ident in self.ids:
                self.duplicate_ids.append(ident)
            self.ids.add(ident)
        if tag == "a" and "name" in values:
            self.ids.add(values["name"])
        for attr in ("href", "src"):
            if attr in values:
                self.refs.append((tag, attr, values[attr]))

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title += data


def parse_page(path: Path, errors: list[str]) -> PageParser:
    parser = PageParser()
    try:
        parser.feed(path.read_text(encoding="utf-8"))
        parser.close()
    except Exception as exc:  # noqa: BLE001 - report parse failures with path
        errors.append(f"{path.relative_to(ROOT)}: cannot parse HTML: {exc}")
    return parser


def check_local_target(
    page: Path,
    value: str,
    page_ids: dict[Path, set[str]],
    errors: list[str],
) -> None:
    raw = value.strip()
    if not raw:
        errors.append(f"{page.relative_to(ROOT)}: empty link or asset reference")
        return
    if raw.startswith("#"):
        fragment = unquote(raw[1:])
        if fragment and fragment not in page_ids[page]:
            errors.append(f"{page.relative_to(ROOT)}: missing local anchor #{fragment}")
        return

    parts = urlsplit(raw)
    if parts.scheme in {"http", "https"}:
        if parts.scheme == "http":
            errors.append(f"{page.relative_to(ROOT)}: external link must use HTTPS: {raw}")
        return
    if parts.scheme:
        if parts.scheme not in {"mailto", "tel"}:
            errors.append(f"{page.relative_to(ROOT)}: unsupported URL scheme in {raw}")
        return
    if raw.startswith("//"):
        errors.append(f"{page.relative_to(ROOT)}: protocol-relative URL is not allowed: {raw}")
        return

    path_part = unquote(parts.path)
    target = page if not path_part else (page.parent / path_part).resolve()
    try:
        target.relative_to(ROOT.resolve())
    except ValueError:
        errors.append(f"{page.relative_to(ROOT)}: local reference escapes repository: {raw}")
        return

    if not target.exists():
        errors.append(f"{page.relative_to(ROOT)}: missing local target {path_part or raw}")
        return
    if target.is_dir():
        target = target / "index.html"
        if not target.exists():
            errors.append(f"{page.relative_to(ROOT)}: directory has no index.html: {path_part}")
            return

    if parts.fragment and target.suffix.lower() in {".html", ".htm"}:
        target_ids = page_ids.get(target)
        if target_ids is None:
            parsed = parse_page(target, errors)
            target_ids = parsed.ids
            page_ids[target] = target_ids
        fragment = unquote(parts.fragment)
        if fragment and fragment not in target_ids:
            errors.append(
                f"{page.relative_to(ROOT)}: missing anchor #{fragment} in {target.relative_to(ROOT)}"
            )


def check_css_assets(errors: list[str]) -> None:
    css_path = ROOT / "site.css"
    if not css_path.exists():
        return
    css = css_path.read_text(encoding="utf-8")
    for match in re.finditer(r"url\(\s*['\"]?([^'\")]+)", css):
        raw = match.group(1).strip()
        if raw.startswith(("data:", "#")):
            continue
        if raw.startswith(("http://", "https://", "//")):
            errors.append(f"site.css: external CSS asset is not allowed: {raw}")
            continue
        target = (css_path.parent / raw.split("#", 1)[0]).resolve()
        if not target.exists():
            errors.append(f"site.css: missing asset {raw}")


def main() -> int:
    errors: list[str] = []

    for relative in REQUIRED_FILES:
        if not (ROOT / relative).exists():
            errors.append(f"missing required file: {relative}")

    html_files = sorted(
        path for path in ROOT.rglob("*.html")
        if ".git" not in path.parts and "node_modules" not in path.parts
    )
    if not html_files:
        errors.append("no HTML files found")
        return 1

    pages: dict[Path, PageParser] = {}
    for path in html_files:
        pages[path.resolve()] = parse_page(path, errors)

    page_ids = {path: parser.ids for path, parser in pages.items()}
    checked_files = 0

    for path, parser in pages.items():
        relative = path.relative_to(ROOT.resolve())
        checked_files += 1
        if parser.lang != "zh-CN":
            errors.append(f"{relative}: html lang must be zh-CN")
        if not parser.title.strip():
            errors.append(f"{relative}: missing <title>")
        if not parser.meta_description.strip():
            errors.append(f"{relative}: missing meta description")
        if not parser.meta_viewport:
            errors.append(f"{relative}: missing viewport meta")
        if not parser.canonical:
            errors.append(f"{relative}: missing canonical or og:url")
        if parser.main_count != 1:
            errors.append(f"{relative}: expected exactly one <main>, found {parser.main_count}")
        if parser.h1_count != 1:
            errors.append(f"{relative}: expected exactly one <h1>, found {parser.h1_count}")
        for duplicate in parser.duplicate_ids:
            errors.append(f"{relative}: duplicate id {duplicate}")

        for tag, attr, value in parser.refs:
            is_asset = tag in {"img", "script", "link"}
            if is_asset and value.strip().startswith(("http://", "https://", "//")):
                errors.append(f"{relative}: external {tag} {attr} is not allowed: {value}")
            check_local_target(path, value, page_ids, errors)

    index_path = (ROOT / "index.html").resolve()
    index = pages.get(index_path)
    if index:
        for required_id in REQUIRED_INDEX_IDS:
            if required_id not in index.ids:
                errors.append(f"index.html: missing required anchor #{required_id}")
        raw_index = index_path.read_text(encoding="utf-8")
        for url in REQUIRED_PUBLIC_LINKS:
            if url not in raw_index:
                errors.append(f"index.html: missing public project link {url}")
        for text in REQUIRED_TEXT:
            if text not in raw_index:
                errors.append(f"index.html: missing required public claim text {text}")

    detail_anchors = {
        "projects/ballvision.html": ["decisions", "pipeline", "verification", "limits", "source"],
        "projects/lan-review.html": ["decisions", "flow", "verification", "limits", "source"],
        "projects/work-experience.html": ["decisions", "sync", "verification", "limits", "source"],
        "projects/shuweibei-2026-b.html": ["decisions", "pipeline", "verification", "limits", "source"],
    }
    for relative, anchors in detail_anchors.items():
        path = (ROOT / relative).resolve()
        parser = pages.get(path)
        if parser:
            for anchor in anchors:
                if anchor not in parser.ids:
                    errors.append(f"{relative}: missing detail anchor #{anchor}")

    check_css_assets(errors)

    if errors:
        print(f"FAIL: {len(errors)} issue(s) found across {checked_files} HTML file(s):", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 1

    print(f"OK: {checked_files} HTML files checked; local links, anchors, assets, metadata and public links passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
