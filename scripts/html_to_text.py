#!/usr/bin/env python3
"""Convert a saved HTML page to plain text for auditing.

Usage:
    python3 -I scripts/html_to_text.py <input.html> <output.txt>

Keeps visible text plus a few things that are invisible in a browser but
matter for an audit: <title>, <meta> descriptions, image alt text, link
targets, and any JSON-LD block (structured data the page publishes about
itself).  Scripts and styles are dropped.

arXiv HTML papers are a special case: arXiv serves the same paper inside
different page furniture (banners, menus) from one download to the next, so
for those pages only the paper itself (<article class="ltx_document">) is
kept.  That makes the line numbers of the extract the same for every download.

This only reads the file given on the command line; it never imports or
executes anything from the downloaded material.
"""
import json
import re
import sys

from bs4 import BeautifulSoup, NavigableString

BLOCK_TAGS = {
    "p", "div", "section", "article", "header", "footer", "main", "nav",
    "h1", "h2", "h3", "h4", "h5", "h6", "li", "ul", "ol", "tr", "table",
    "thead", "tbody", "br", "hr", "blockquote", "pre", "figure",
    "figcaption", "details", "summary", "dl", "dt", "dd", "button",
}


def render(node, out):
    """Walk the tree, emitting text with line breaks at block boundaries."""
    for child in node.children:
        if isinstance(child, NavigableString):
            text = str(child)
            if text.strip():
                out.append(re.sub(r"\s+", " ", text))
            continue
        name = child.name
        if name in ("script", "style", "noscript", "template", "svg"):
            # SVG charts are handled separately (see extract_svg_text).
            if name == "svg":
                labels = [t.get_text(" ", strip=True) for t in child.find_all(["text", "title", "desc"])]
                labels = [l for l in labels if l]
                if labels:
                    out.append("\n[svg text: " + " | ".join(labels) + "]\n")
            continue
        if name in ("td", "th"):
            cell = []
            render(child, cell)
            out.append(" " + "".join(cell).strip() + " |")
            continue
        if name == "img":
            alt = child.get("alt") or ""
            src = child.get("src") or ""
            out.append(f"[image alt={alt!r} src={src!r}]")
            continue
        is_block = name in BLOCK_TAGS
        if is_block:
            out.append("\n")
        if name and re.fullmatch(r"h[1-6]", name):
            out.append("#" * int(name[1]) + " ")
        if name == "li":
            out.append("- ")
        render(child, out)
        if name == "a" and child.get("href"):
            out.append(f" <{child.get('href')}>")
        if is_block:
            out.append("\n")


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src, dst = sys.argv[1], sys.argv[2]
    with open(src, "r", encoding="utf-8", errors="replace") as fh:
        soup = BeautifulSoup(fh.read(), "lxml")

    lines = []
    if soup.title:
        lines.append("TITLE: " + soup.title.get_text(strip=True))
    paper = soup.find("article", class_=re.compile(r"\bltx_document\b"))
    if paper is not None:
        # arXiv HTML paper: keep the paper only (see the module docstring).
        out = []
        render(paper, out)
        text = "\n".join(line.strip() for line in "".join(out).splitlines())
        text = re.sub(r"\n{3,}", "\n\n", text).strip()
        lines += ["", "=" * 30 + " PAPER TEXT (arXiv page furniture left out) " + "=" * 30, text]
        with open(dst, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
        print(f"wrote {dst}: {len(text)} chars of paper text")
        return
    for meta in soup.find_all("meta"):
        key = meta.get("name") or meta.get("property")
        if key and meta.get("content"):
            lines.append(f"META {key}: {meta.get('content')}")
    for tag in soup.find_all("link"):
        if tag.get("rel") and "canonical" in tag.get("rel"):
            lines.append("CANONICAL: " + (tag.get("href") or ""))
    for block in soup.find_all("script", type="application/ld+json"):
        raw = block.string or block.get_text()
        try:
            lines.append("JSON-LD: " + json.dumps(json.loads(raw), indent=2))
        except Exception:
            lines.append("JSON-LD (unparsed): " + raw.strip())
    lines.append("")
    lines.append("=" * 30 + " BODY TEXT " + "=" * 30)

    body = soup.body or soup
    out = []
    render(body, out)
    text = "".join(out)
    # Tidy whitespace: collapse runs of blank lines and trailing spaces.
    text = "\n".join(line.strip() for line in text.splitlines())
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    lines.append(text)

    with open(dst, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"wrote {dst}: {len(text)} chars of body text")


if __name__ == "__main__":
    main()
