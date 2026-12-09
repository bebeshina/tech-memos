#!/usr/bin/env python3
"""memo.py : remplit le template d'un mémo et tient l'index à jour.

    python3 memo.py new "Titre" [--tags a,b] [--desc "..."] [--slug s] [--from notes.md] [--force]
    python3 memo.py build     # régénère toutes les pages depuis sources/*.md, puis l'index
    python3 memo.py index     # régénère index.html et memos.json depuis pages/*.html
    python3 memo.py list      # liste les mémos

Les sources (sources/<slug>.md) sont la référence ; pages/*.html est généré.
Markdown reconnu : ## / ### titres, ``` blocs de code, listes, tableaux |, > citations
([!WARN] pour un avertissement), `code`, **gras**, [lien](https://...).
Bibliothèque standard uniquement (Python 3.9+).
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
import unicodedata
from collections import Counter
from datetime import date
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PAGES = ROOT / "pages"
SOURCES = ROOT / "sources"
TEMPLATES = ROOT / "templates"
SLUG_RE = re.compile(r"[a-z0-9][a-z0-9-]*")


# --------------------------------------------------------------------------- utilitaires

def fold(text: str) -> str:
    """Minuscules sans accents, pour trier et chercher."""
    t = unicodedata.normalize("NFKD", text)
    return "".join(c for c in t if not unicodedata.combining(c)).lower()


def slugify(text: str) -> str:
    t = re.sub(r"[^a-z0-9]+", "-", fold(text)).strip("-")
    return t or "memo"


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def die(msg: str, code: int = 1) -> None:
    print(f"memo.py : {msg}", file=sys.stderr)
    sys.exit(code)


def read_template(name: str) -> str:
    path = TEMPLATES / name
    if not path.exists():
        die(f"template introuvable : {path}")
    return path.read_text(encoding="utf-8")


def fill(template: str, values: dict[str, str], last: str = "content") -> str:
    """Remplace {{clé}}. Le contenu passe en dernier : il peut contenir du texte {{...}}."""
    for key, val in values.items():
        if key != last:
            template = template.replace("{{" + key + "}}", val)
    if last in values:
        template = template.replace("{{" + last + "}}", values[last])
    return template


# --------------------------------------------------------------------------- sources

FRONT = re.compile(r"\A---[ \t]*\n(.*?)\n---[ \t]*\n?", re.S)


def parse_source(text: str) -> tuple[dict[str, str], str]:
    meta: dict[str, str] = {}
    m = FRONT.match(text)
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip().lower()] = v.strip()
        text = text[m.end():]
    return meta, text


def dump_source(meta: dict[str, str], body: str) -> str:
    head = "".join(f"{k}: {meta[k]}\n" for k in ("title", "slug", "tags", "desc", "date") if meta.get(k))
    return f"---\n{head}---\n\n{body.strip()}\n"


def first_h1(body: str) -> str:
    m = re.search(r"^#\s+(.+?)\s*$", body, re.M)
    return m.group(1) if m else ""


# --------------------------------------------------------------------------- Markdown -> HTML

SEVERITY = {"🔴": ("s1", "bloquant"), "🟠": ("s2", "fonctionnel"), "🟡": ("s3", "forme")}
COMMENT_LANGS = {"", "bash", "sh", "shell", "toml", "python", "py", "yaml", "yml", "ini", "sudoers"}
TRAILING_COMMENT = re.compile(r"(^|\s)(#(?:\s.*)?)$")


def inline(text: str) -> str:
    # Les segments `code` sont mis de côté, pour que **gras** puisse les englober.
    codes: list[str] = []

    def stash(m: re.Match) -> str:
        codes.append(f"<code>{html.escape(m.group(1), quote=False)}</code>")
        return f"\x00{len(codes) - 1}\x00"

    s = re.sub(r"`([^`]+)`", stash, text)
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![*\w])\*(?!\s)([^*]+?)(?<!\s)\*(?![*\w])", r"<em>\1</em>", s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', s)
    for emoji, (cls, label) in SEVERITY.items():
        s = s.replace(emoji, f'<span class="sev {cls}" role="img" aria-label="{label}"></span>')
    return re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], s)


def split_cells(row: str) -> list[str]:
    row = row.strip()
    if row.startswith("|"):
        row = row[1:]
    if row.endswith("|"):
        row = row[:-1]
    cells, buf, in_code = [], [], False
    for ch in row:
        if ch == "`":
            in_code = not in_code
        if ch == "|" and not in_code:
            cells.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    cells.append("".join(buf).strip())
    return cells


def code_block(code: str, lang: str) -> str:
    rows = []
    for line in code.split("\n"):
        m = TRAILING_COMMENT.search(line) if lang in COMMENT_LANGS else None
        if m:
            head, comment = line[: m.start(2)], line[m.start(2):]
            rows.append(html.escape(head, quote=False) + f'<span class="c">{html.escape(comment, quote=False)}</span>')
        else:
            rows.append(html.escape(line, quote=False))
    body = "\n".join(rows)
    return (
        f'<div class="code" data-lang="{esc(lang)}">'
        f'<button type="button" class="copy" aria-label="Copier le bloc">Copier</button>'
        f"<pre><code>{body}</code></pre></div>"
    )


LIST_ITEM = re.compile(r"^\s*(?:[-*]|\d+\.)\s+(.*)$")
TABLE_SEP = re.compile(r"\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?")


def md_to_html(body: str) -> tuple[str, list[tuple[str, str]]]:
    lines = body.splitlines()
    out: list[str] = []
    toc: list[tuple[str, str]] = []
    used: set[str] = set()
    is_open = False

    def close() -> None:
        nonlocal is_open
        if is_open:
            out.append("</section>")
            is_open = False

    def ensure() -> None:
        nonlocal is_open
        if not is_open:
            out.append("<section>")
            is_open = True

    def starts_block(s: str) -> bool:
        return bool(
            s.startswith(("```", ">", "|", "#")) or LIST_ITEM.match(s) or re.fullmatch(r"-{3,}", s)
        )

    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if not s:
            i += 1
            continue

        m = re.match(r"^```(\S*)\s*$", s)
        if m:
            lang, buf = m.group(1).lower(), []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            ensure()
            out.append(code_block("\n".join(buf), lang))
            continue

        m = re.match(r"^(#{1,3})\s+(.+?)\s*$", s)
        if m:
            level, text = len(m.group(1)), m.group(2)
            i += 1
            if level == 1:
                continue  # le h1 est le titre de la page, fourni par l'en-tête
            if level == 2:
                close()
                base = slugify(text)
                sid, n = base, 2
                while sid in used:
                    sid, n = f"{base}-{n}", n + 1
                used.add(sid)
                toc.append((sid, text))
                out.append(f'<section id="{sid}">')
                is_open = True
                out.append(f"<h2>{inline(text)}</h2>")
            else:
                ensure()
                out.append(f"<h3>{inline(text)}</h3>")
            continue

        if re.fullmatch(r"-{3,}", s):
            i += 1
            continue

        if s.startswith("|") and i + 1 < len(lines) and TABLE_SEP.fullmatch(lines[i + 1].strip()):
            head = split_cells(lines[i])
            i += 2
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(split_cells(lines[i]))
                i += 1
            ensure()
            t = ["<div class=\"tbl\"><table><thead><tr>"]
            t += [f"<th>{inline(c)}</th>" for c in head]
            t.append("</tr></thead><tbody>")
            for r in rows:
                r = (r + [""] * len(head))[: len(head)]
                t.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>")
            t.append("</tbody></table></div>")
            out.append("".join(t))
            continue

        if s.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip()[1:].strip())
                i += 1
            text, kind = " ".join(buf), "note"
            m = re.match(r"^\[!(WARN|NOTE)\]\s*", text)
            if m:
                kind, text = m.group(1).lower(), text[m.end():]
            ensure()
            out.append(f'<aside class="callout {kind}">{inline(text)}</aside>')
            continue

        if LIST_ITEM.match(lines[i]):
            ordered = bool(re.match(r"^\s*\d+\.", lines[i]))
            items: list[str] = []
            while i < len(lines):
                mm = LIST_ITEM.match(lines[i])
                if mm:
                    items.append(mm.group(1))
                elif lines[i].startswith("  ") and lines[i].strip() and items:
                    items[-1] += " " + lines[i].strip()
                else:
                    break
                i += 1
            tag = "ol" if ordered else "ul"
            ensure()
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>")
            continue

        buf = [s]
        i += 1
        while i < len(lines) and lines[i].strip() and not starts_block(lines[i].strip()):
            buf.append(lines[i].strip())
            i += 1
        ensure()
        out.append(f"<p>{inline(' '.join(buf))}</p>")

    close()
    return "\n".join(out), toc


# --------------------------------------------------------------------------- pages

def tag_list(raw: str) -> list[str]:
    return [t.strip() for t in raw.split(",") if t.strip()]


def render_page(meta: dict[str, str], body: str) -> str:
    content, toc = md_to_html(body)
    tags = tag_list(meta.get("tags", ""))
    desc = meta.get("desc", "")
    toc_html = ""
    if len(toc) >= 4:
        links = "".join(f'<a href="#{sid}">{esc(t)}</a>' for sid, t in toc)
        toc_html = f'<nav class="toc" aria-label="Sommaire">{links}</nav>'
    return fill(
        read_template("memo.html"),
        {
            "title": esc(meta["title"]),
            "slug": esc(meta["slug"]),
            "desc": esc(desc),
            "tags": esc(", ".join(tags)),
            "date": esc(meta["date"]),
            "tag_chips": "".join(f'<span class="tag">{esc(t)}</span>' for t in tags),
            "lead": f'<p class="lead">{esc(desc)}</p>' if desc else "",
            "toc": toc_html,
            "content": content,
        },
    )


class _Meta(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.meta: dict[str, str] = {}

    def handle_starttag(self, tag, attrs):
        if tag == "meta":
            a = dict(attrs)
            if a.get("name") and a.get("content") is not None:
                self.meta[a["name"]] = a["content"]


def read_entries() -> list[dict]:
    entries = []
    for path in sorted(PAGES.glob("*.html")):
        if path.name.startswith("_"):
            continue
        p = _Meta()
        p.feed(path.read_text(encoding="utf-8"))
        m = p.meta
        entries.append(
            {
                "slug": path.stem,
                "title": m.get("memo:title", path.stem),
                "desc": m.get("description", ""),
                "tags": tag_list(m.get("memo:tags", "")),
                "date": m.get("memo:date", ""),
                "path": f"pages/{path.name}",
            }
        )
    entries.sort(key=lambda e: fold(e["title"]))
    return entries


def write_index() -> int:
    entries = read_entries()
    items = []
    for e in entries:
        hay = fold(" ".join([e["title"], e["desc"], e["slug"], " ".join(e["tags"])]))
        tags = "".join(f'<span class="tag">{esc(t)}</span>' for t in e["tags"])
        items.append(
            f'<li class="memo" data-tags="{esc(" ".join(fold(t) for t in e["tags"]))}" data-text="{esc(hay)}">'
            f'<a class="memo-link" href="{esc(e["path"])}">'
            f'<span class="memo-title">{esc(e["title"])}</span>'
            f'<span class="memo-desc">{esc(e["desc"])}</span></a>'
            f'<span class="tags">{tags}</span></li>'
        )
    counts = Counter(t for e in entries for t in e["tags"])
    tagbar = "\n".join(
        f'<button type="button" class="chip" data-tag="{esc(fold(t))}" aria-pressed="false">{esc(t)} <span>{n}</span></button>'
        for t, n in sorted(counts.items(), key=lambda kv: (-kv[1], fold(kv[0])))
    )
    page = fill(
        read_template("index.html"),
        {"items": "\n".join(items), "tagbar": tagbar, "count": str(len(entries))},
        last="items",
    )
    (ROOT / "index.html").write_text(page, encoding="utf-8")
    (ROOT / "memos.json").write_text(json.dumps(entries, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return len(entries)


# --------------------------------------------------------------------------- commandes

def build_one(md_path: Path) -> str:
    meta, body = parse_source(md_path.read_text(encoding="utf-8"))
    meta["slug"] = md_path.stem
    meta["title"] = meta.get("title") or first_h1(body) or md_path.stem
    meta["date"] = meta.get("date") or date.today().isoformat()
    PAGES.mkdir(exist_ok=True)
    (PAGES / f"{md_path.stem}.html").write_text(render_page(meta, body), encoding="utf-8")
    return meta["title"]


def cmd_new(args: argparse.Namespace) -> None:
    meta: dict[str, str] = {}
    body = None
    if args.src:
        src = Path(args.src)
        if not src.exists():
            die(f"fichier introuvable : {src}")
        meta, body = parse_source(src.read_text(encoding="utf-8"))
    title = args.title or meta.get("title") or (first_h1(body) if body else "")
    if not title:
        die("titre manquant : memo.py new \"Titre\"")
    slug = args.slug or meta.get("slug") or slugify(title)
    if not SLUG_RE.fullmatch(slug):
        die(f"slug invalide : {slug!r} (minuscules, chiffres, tirets)")
    md_path, page_path = SOURCES / f"{slug}.md", PAGES / f"{slug}.html"
    if (md_path.exists() or page_path.exists()) and not args.force:
        die(f"{slug} existe déjà (--force pour écraser)")
    if body is None:
        body = parse_source(read_template("memo.md"))[1]
    meta.update(
        title=title,
        slug=slug,
        tags=args.tags if args.tags is not None else meta.get("tags", ""),
        desc=args.desc if args.desc is not None else meta.get("desc", ""),
        date=meta.get("date") or date.today().isoformat(),
    )
    SOURCES.mkdir(exist_ok=True)
    md_path.write_text(dump_source(meta, body), encoding="utf-8")
    build_one(md_path)
    n = write_index()
    print(f"créé   sources/{slug}.md  (à éditer, puis : python3 memo.py build)")
    print(f"       pages/{slug}.html")
    print(f"index  {n} mémos")


def cmd_build(_: argparse.Namespace) -> None:
    files = [p for p in sorted(SOURCES.glob("*.md")) if not p.name.startswith("_")]
    if not files:
        die("aucune source dans sources/")
    for p in files:
        print(f"page   {p.stem:<18} {build_one(p)}")
    print(f"index  {write_index()} mémos")


def cmd_index(_: argparse.Namespace) -> None:
    print(f"index  {write_index()} mémos")


def cmd_list(_: argparse.Namespace) -> None:
    for e in read_entries():
        print(f"{e['slug']:<18} {', '.join(e['tags']):<32} {e['title']}")


def main() -> None:
    ap = argparse.ArgumentParser(prog="memo.py", description="Gère les mémos : template, pages, index.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    n = sub.add_parser("new", help="crée un mémo depuis le template")
    n.add_argument("title", nargs="?", help="titre du mémo")
    n.add_argument("--slug", help="nom de fichier (défaut : dérivé du titre)")
    n.add_argument("--tags", help="tags séparés par des virgules")
    n.add_argument("--desc", help="description d'une ligne")
    n.add_argument("--from", dest="src", metavar="FICHIER.md", help="remplir depuis un fichier Markdown")
    n.add_argument("--force", action="store_true", help="écraser un mémo existant")
    n.set_defaults(fn=cmd_new)

    sub.add_parser("build", help="régénère pages et index depuis sources/").set_defaults(fn=cmd_build)
    sub.add_parser("index", help="régénère index.html et memos.json").set_defaults(fn=cmd_index)
    sub.add_parser("list", help="liste les mémos").set_defaults(fn=cmd_list)

    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
