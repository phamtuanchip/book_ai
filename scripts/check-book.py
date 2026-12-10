#!/usr/bin/env python3
"""Kiểm tra đường đọc của sách HTML mà không cần mạng hoặc dependency."""
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = []
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


sources = [ROOT / "index.html", *sorted((ROOT / "chapters").glob("*.html")),
           *sorted((ROOT / "templates").glob("*.html"))]
pages = {path.resolve(): Page(path) for path in sources}
errors = []
links = 0
for path, parser in pages.items():
    if not any(tag == "html" and attrs.get("lang") == "vi" for tag, attrs in parser.tags):
        errors.append(f"{path.relative_to(ROOT)}: thiếu lang=vi")
    animated_edges = sum("flow-spark" in attrs.get("class", "").split()
                         for _, attrs in parser.tags)
    has_arrows = any("marker-end" in attrs for _, attrs in parser.tags)
    if has_arrows or animated_edges:
        has_css = any(tag == "link" and urlsplit(attrs.get("href", "")).path.endswith("/flow.css")
                      for tag, attrs in parser.tags)
        has_toggle = any(tag == "input" and attrs.get("type") == "checkbox"
                         for tag, attrs in parser.tags)
        if not (animated_edges and has_css and has_toggle):
            errors.append(f"{path.relative_to(ROOT)}: thiếu nét động, stylesheet hoặc nút tắt")
    ids = [attrs["id"] for _, attrs in parser.tags if "id" in attrs]
    if len(ids) != len(set(ids)):
        errors.append(f"{path.relative_to(ROOT)}: ID bị trùng")
    for tag, attrs in parser.tags:
        raw = attrs.get("href") if tag in {"a", "link"} else attrs.get("src")
        if not raw:
            continue
        link = urlsplit(raw)
        if link.scheme or link.netloc:
            continue
        target = (path.parent / unquote(link.path)).resolve() if link.path else path
        if target.is_dir():
            target = target / "index.html"
        links += 1
        if not target.is_relative_to(ROOT) or not target.exists():
            errors.append(f"{path.relative_to(ROOT)}: đích không tồn tại {raw}")
        elif link.fragment and target.suffix == ".html":
            target_page = pages.get(target) or Page(target)
            if not any(a.get("id") == unquote(link.fragment) for _, a in target_page.tags):
                errors.append(f"{path.relative_to(ROOT)}: thiếu anchor {raw}")

chapter_dir = ROOT / "chapters"
chapter_files = sorted(p for p in chapter_dir.glob("*.html") if re.match(r"^\d\d-", p.name))
chapter_ids = [int(path.name[:2]) for path in chapter_files]
if chapter_ids != list(range(1, 27)):
    errors.append("Chương thiếu/trùng số hoặc chưa cập nhật kiểm tra mục lục")
toc = pages[chapter_dir / "index.html"]
toc_links = {a.get("href") for tag, a in toc.tags if tag == "a"}
for chapter in chapter_files:
    if chapter.name not in toc_links:
        errors.append(f"Trang mục lục không dẫn đến {chapter.name}")

if errors:
    raise SystemExit("\n".join(errors))
print(f"{len(pages)} trang HTML, {len(chapter_files)} chương, {links} liên kết nội bộ đạt.")
