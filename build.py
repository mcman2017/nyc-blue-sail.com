#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build nyc-blue-sail.com into dist/. Python 3.9 standard library only.

    python3 build.py            build
    python3 build.py --draft    build, and only warn about facts no page shows yet
    python3 build.py --serve    build, then serve dist/ on http://127.0.0.1:8378

How it works
  content/*.html         one file per page: a comment block of metadata, then the body
  templates/             base.html and partials/ (shared pieces and inline SVG)
  assets/                CSS, JS and images; each is copied under a content hash
  facts.py               every number the site shows
  data/technologies.py   the Technologies page, as rows

Tokens a page may use
  {{f:name}}             a number from facts.py, wrapped so verify.py can find it
  {{fw:name}}            the same number as a word ("nine"); {{Fw:name}} capitalized
  {{v:name}}             the same number as bare text (titles, attributes);
                         {{vw:name}} and {{Vw:name}} give the bare word
  {{t:name}}             a string from facts.TEXT
  {{d:2026-09-08}}       a date, written out, in a <time> element
  {{ds:2026-09-08}}      day and month       {{dm:2026-07}}  month and year
  {{dy:2024}}            a year
  {{asset:style.css}}    the hashed URL of an asset
  {{>name}}              templates/partials/name.html (or .svg)
  {{tech:sections}}      the technology groups, from data/technologies.py;
                         also {{tech:cards}}, {{tech:glance}} and {{tech:toc}}
  {{#if flag}}..{{/if}}  kept when facts.FLAGS[flag] is true ({{#unless}} is the opposite)

The build stops on an unknown token, flag, fact or asset. It never guesses.
"""
import datetime as dt
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "data"))

import facts  # noqa: E402
import technologies as T  # noqa: E402

DIST = os.path.join(ROOT, "dist")
PORT = 8378
esc = html.escape
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight",
         "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen",
         "sixteen", "seventeen", "eighteen", "nineteen", "twenty"]


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


def write(rel, text):
    path = os.path.join(DIST, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def stop(msg):
    raise SystemExit("build: " + msg)


# ------------------------------------------------------------------- stamps

def git_sha():
    sha = os.environ.get("SITE_COMMIT") or os.environ.get("GITHUB_SHA", "")
    if not sha:
        try:
            sha = subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"], check=True,
                                 capture_output=True, text=True).stdout.strip()
            top = subprocess.run(["git", "-C", ROOT, "rev-parse", "--show-toplevel"], check=True,
                                 capture_output=True, text=True).stdout.strip()
            if os.path.realpath(top) != os.path.realpath(ROOT):
                sha = ""             # a parent folder's repository is not this site's history
        except Exception:
            sha = ""
    return sha if re.fullmatch(r"[0-9a-f]{40}", sha or "") else ""


def long_date(d):
    return "{} {} {}".format(d.day, MONTHS[d.month - 1], d.year)


# ------------------------------------------------------------------- assets

def build_assets():
    """Copy each asset, byte for byte, under a name that contains its hash."""
    out = {}
    src = os.path.join(ROOT, "assets")
    for name in sorted(os.listdir(src)):
        path = os.path.join(src, name)
        if name.startswith(".") or not os.path.isfile(path):
            continue
        with open(path, "rb") as f:
            data = f.read()
        stem, ext = os.path.splitext(name)
        hashed = "{}.{}{}".format(stem, hashlib.sha256(data).hexdigest()[:10], ext)
        dest = os.path.join(DIST, "assets", hashed)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "wb") as f:
            f.write(data)
        out[name] = "/assets/" + hashed
    return out


# ------------------------------------------------------------- technologies
# Each function returns HTML that may still hold tokens; the renderer expands
# them, so a figure in a row is marked and checked like any other.

def study_link(study):
    page, anchor = study
    return ('<a href="{{{{t:portfolio}}}}/{}/{}" rel="noopener">{}<span class="vh"> case study</span></a>'
            .format(page, "#" + anchor if anchor else "", esc(T.STUDY_LABEL[page])))


def tech_sections():
    out = []
    for g in T.GROUPS:
        out.append('<section class="tech-group" aria-labelledby="{0}">\n<h2 id="{0}">{1}</h2>'.format(
            g["id"], esc(g["title"])))
        out.append('<p class="tech-intro">{}</p>'.format(g["intro"]))
        out.append('<ul class="tech">')
        for name, label, where, use, study in g["rows"]:
            sub = '<span class="tech-label">{}</span>'.format(esc(label)) if label else ""
            tag = '<span class="tag {}">{}</span>'.format(where, esc(T.WHERE_LABEL[where])) if where else ""
            out.append('<li data-tech><div class="tech-name"><h3>{}</h3>{}{}</div>'
                       '<p class="tech-use">{}</p><p class="tech-study">{}</p></li>'.format(
                           esc(name), sub, tag, use, study_link(study)))
        out.append('</ul>\n</section>')
    return "\n".join(out)


def tech_cards():
    out = ['<ul class="cards three">']
    for g in T.GROUPS:
        out.append('<li><a class="card" href="/technologies/#{}"><p class="card-kicker">{{{{f:{}}}}} technologies</p>'
                   '<h3>{}</h3><p>{}</p></a></li>'.format(g["id"], g["fact"], esc(g["title"]), esc(g["teaser"])))
    out.append('</ul>')
    return "\n".join(out)


def tech_glance():
    rows = ['<div><dt>{}</dt><dd>{{{{f:{}}}}}</dd></div>'.format(esc(g["title"]), g["fact"]) for g in T.GROUPS]
    rows.append('<div><dt>In all</dt><dd>{{f:tech_total}}</dd></div>')
    return '<dl class="glance">\n{}\n</dl>'.format("\n".join(rows))


def tech_toc():
    return '<ul class="toc">\n{}\n</ul>'.format("\n".join(
        '<li><a href="#{}">{}</a></li>'.format(g["id"], esc(g["title"])) for g in T.GROUPS))


TECH_PARTS = {"sections": tech_sections, "cards": tech_cards, "glance": tech_glance, "toc": tech_toc}


def facts_table():
    """Every number the site shows, with where it comes from."""
    rows = []
    for name in sorted(facts.FACTS):
        value, source = facts.FACTS[name]
        rows.append('<tr><td>{}</td><td class="num">{}</td><td>{}</td></tr>'.format(
            esc(name), esc(value), esc(source)))
    return ('<div class="tbl-wrap"><table class="facts-table" data-source="facts">'
            '<thead><tr><th>Name</th><th class="num">Shown as</th><th>Where it comes from</th></tr></thead>'
            '<tbody>\n{}\n</tbody></table></div>'.format("\n".join(rows)))


# ----------------------------------------------------------------- templates

TOKEN = re.compile(r"\{\{([^{}]+)\}\}")
BLOCK = re.compile(r"\{\{#(if|unless) ([a-z_]+)\}\}((?:(?!\{\{#).)*?)\{\{/\1\}\}", re.S)


def as_word(value, where):
    if not re.fullmatch(r"\d+", value) or int(value) >= len(WORDS):
        stop("{}: '{}' has no word form; use {{{{f:...}}}}".format(where, value))
    return WORDS[int(value)]


class Renderer(object):
    def __init__(self, assets, ctx):
        self.assets = assets
        self.ctx = ctx
        self.facts_used = set()

    def partial(self, name, where):
        for ext in (".html", ".svg"):
            if os.path.exists(os.path.join(ROOT, "templates", "partials", name + ext)):
                return self.render(read("templates", "partials", name + ext), "partial " + name)
        stop("{}: no partial named '{}'".format(where, name))

    def blocks(self, text, where):
        def rep(m):
            kind, flag, body = m.group(1), m.group(2), m.group(3)
            if flag not in facts.FLAGS:
                stop("{}: unknown flag '{}'".format(where, flag))
            keep = facts.FLAGS[flag] if kind == "if" else not facts.FLAGS[flag]
            return body if keep else ""
        prev = None
        while prev != text:          # innermost blocks first, then outwards
            prev = text
            text = BLOCK.sub(rep, text)
        if "{{#" in text or "{{/" in text:
            stop("{}: unbalanced {{{{#if}}}} block".format(where))
        return text

    def fact(self, kind, name, where):
        if name not in facts.FACTS:
            stop("{}: no fact named '{}'".format(where, name))
        self.facts_used.add(name)
        value = facts.FACTS[name][0]
        if kind == "v":
            return esc(value)
        if kind in ("vw", "Vw"):
            word = as_word(value, where)
            return word.capitalize() if kind == "Vw" else word
        if kind in ("fw", "Fw"):
            word = as_word(value, where)
            value = word.capitalize() if kind == "Fw" else word
        return '<span class="fact" data-fact="{}" title="{}">{}</span>'.format(
            name, esc("Source: " + facts.FACTS[name][1]), esc(value))

    def token(self, key, where):
        if key.startswith(">"):
            return self.partial(key[1:].strip(), where)
        kind, _, arg = key.partition(":")
        if kind in ("f", "fw", "Fw", "v", "vw", "Vw") and arg:
            return self.fact(kind, arg, where)
        if kind == "t" and arg:
            if arg not in facts.TEXT:
                stop("{}: no text named '{}'".format(where, arg))
            return esc(facts.TEXT[arg])
        if kind in ("d", "ds") and arg:
            d = dt.date.fromisoformat(arg)
            shown = long_date(d) if kind == "d" else "{} {}".format(d.day, MONTHS[d.month - 1])
            return '<time datetime="{}">{}</time>'.format(arg, shown)
        if kind == "dm" and arg:
            y, m = arg.split("-")
            return '<time datetime="{}">{} {}</time>'.format(arg, MONTHS[int(m) - 1], y)
        if kind == "dy" and arg:
            if not re.fullmatch(r"\d{4}", arg):
                stop("{}: bad year '{}'".format(where, arg))
            return '<time datetime="{0}">{0}</time>'.format(arg)
        if kind == "asset" and arg:
            if arg not in self.assets:
                stop("{}: no asset named '{}'".format(where, arg))
            return self.assets[arg]
        if kind == "tech" and arg:
            if arg not in TECH_PARTS:
                stop("{}: no technology part named '{}'".format(where, arg))
            return self.render(TECH_PARTS[arg](), "data/technologies.py")
        if key in self.ctx:
            return self.ctx[key]
        stop("{}: unknown token {{{{{}}}}}".format(where, key))

    def render(self, text, where):
        text = self.blocks(text, where)
        return TOKEN.sub(lambda m: self.token(m.group(1).strip(), where), text)


META = re.compile(r"\A\s*<!--(.*?)-->\s*", re.S)


def parse_page(name):
    text = read("content", name)
    m = META.match(text)
    if not m:
        stop("content/{}: missing the metadata comment".format(name))
    meta = {}
    for line in m.group(1).strip().splitlines():
        key, sep, value = line.partition(":")
        if not sep:
            stop("content/{}: bad metadata line '{}'".format(name, line))
        meta[key.strip()] = value.strip()
    for need in ("title", "description", "path"):
        if need not in meta:
            stop("content/{}: metadata needs '{}'".format(name, need))
    return meta, text[m.end():]


def out_path(url_path):
    if url_path.endswith("/"):
        return url_path.strip("/") + ("/" if url_path != "/" else "") + "index.html"
    return url_path.lstrip("/")


def nav_html(pages, current):
    items = []
    for meta in pages:
        if not meta.get("nav"):
            continue
        cur = ' aria-current="page"' if meta["path"] == current else ""
        items.append('<a href="{}"{}>{}</a>'.format(esc(meta["path"]), cur, esc(meta["nav"])))
    return "\n".join(items)


def main():
    draft = "--draft" in sys.argv
    if os.path.isdir(DIST):
        shutil.rmtree(DIST)
    os.makedirs(DIST)
    assets = build_assets()

    sha = git_sha()
    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    stamp = {
        "sha": sha or "dev",
        "sha_short": sha[:7] if sha else "dev",
        "built_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "built_at_text": "{} at {} UTC".format(long_date(now.date()), now.strftime("%H:%M")),
    }

    loaded = []
    for name in sorted(os.listdir(os.path.join(ROOT, "content"))):
        if name.endswith(".html"):
            meta, body = parse_page(name)
            meta["file"] = name
            loaded.append((meta, body))
    loaded.sort(key=lambda p: int(p[0].get("order", "99")))
    metas = [m for m, _ in loaded]
    paths = [m["path"] for m in metas]
    if len(set(paths)) != len(paths):
        stop("two pages share a path")

    origin = facts.TEXT["origin"]
    base = read("templates", "base.html")
    used = set()
    for meta, body in loaded:
        where = "content/" + meta["file"]
        hidden = meta.get("index") == "no"
        ctx = dict(stamp)
        r = Renderer(assets, ctx)
        ctx.update({
            "title": r.render(esc(meta["title"]), where),
            "description": r.render(esc(meta["description"]), where),
            "path": esc(meta["path"]),
            "slug": esc(os.path.splitext(meta["file"])[0]),
            "nav": nav_html(metas, meta["path"]),
            "facts_table": facts_table(),
            "head_extra": '<meta name="robots" content="noindex">' if hidden else
                          '<link rel="canonical" href="{}{}">'.format(esc(origin), esc(meta["path"])),
        })
        ctx["body"] = r.render(body, where)
        page = r.render(base, "templates/base.html")
        if "{{" in page or "}}" in page:
            stop("{}: a token was left unrendered".format(where))
        write(out_path(meta["path"]), page)
        used |= r.facts_used

    unused = sorted(set(facts.FACTS) - used)
    if unused:
        msg = "facts.py has entries no page shows: " + ", ".join(unused)
        if not draft:
            stop(msg)
        print("draft: " + msg)

    listed = [m for m in metas if m.get("index") != "no" and m["path"].endswith("/")]
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
          "".join("  <url><loc>{}{}</loc><lastmod>{}</lastmod></url>\n".format(
              origin, m["path"], now.date().isoformat()) for m in listed) + "</urlset>\n")
    write("robots.txt", "User-agent: *\nAllow: /\nSitemap: {}/sitemap.xml\n".format(origin))
    write("build.json", json.dumps({"sha": stamp["sha"], "built_at": stamp["built_at"]}) + "\n")
    if not os.environ.get("CI"):
        # The server writes the real one at deploy time. This lets a local preview work.
        write("deploy.json", json.dumps({"channel": "local", "sha": stamp["sha"],
                                         "deployed_at": stamp["built_at"]}) + "\n")
    print("built {} pages, {} assets, {} of {} facts shown, commit {}".format(
        len(loaded), len(assets), len(used), len(facts.FACTS), stamp["sha_short"]))

    if "--serve" in sys.argv:
        import functools
        import http.server
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=DIST)
        print("serving http://127.0.0.1:{}  (Ctrl-C to stop)".format(PORT))
        http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler).serve_forever()


if __name__ == "__main__":
    main()
