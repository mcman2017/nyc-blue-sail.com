#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check dist/ before it ships. Python 3.9 standard library only.

    python3 verify.py            all checks; exits 1 if any fails
    python3 verify.py --online   also fetch every external link

What is checked
  structure  every page parses, tags balance, one h1, a title, a description
  links      every internal link, asset and #anchor resolves; a link to a case
             study on the founder's portfolio is checked against that site's
             own build when its repository is checked out beside this one
  numbers    every figure shown matches facts.py; a number in prose that is
             not a listed fact fails the build; the technology counts are
             counted again from the built page; and every figure this site
             shares with the portfolio is compared with the portfolio's facts.py
  policy     no inline script or style and nothing loaded from another origin,
             which is what the server's Content-Security-Policy enforces
  privacy    no account numbers, IP addresses, email addresses or 32-character
             ids, and no word from a private deny list kept out of this repository
  weight     each page with its CSS, JS and images stays under the budget
  theme      the two dark blocks in style.css match; text contrast is 4.5 or more
"""
import gzip
import importlib.util
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "data"))

import facts  # noqa: E402
import technologies as T  # noqa: E402

DIST = os.path.join(ROOT, "dist")
# The founder's portfolio, when its repository is checked out beside this one.
PORTFOLIO_DIR = os.environ.get("PORTFOLIO_DIR") or os.path.join(ROOT, "..", "site")
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
QUIET = {"script", "style", "code", "pre", "time", "title", "desc"}   # text here is not prose
WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight",
         "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen",
         "sixteen", "seventeen", "eighteen", "nineteen", "twenty"]

# Technical names that contain digits and are not figures.
TERM_OK = re.compile(
    r"^(SHA-(1|256)|ARM64|S3|EC2|IPv[46]|HTTP/[123]|K8s|t4g\.(nano|micro|small)|us-east-1|"
    r"ML-KEM-768|x86|v[0-9]+|(github\.com/)?mcman2017(/[A-Za-z0-9._-]+)?)$")
# Product names and versions that are two words long. Removed before the digit scan.
TERM_PHRASE_OK = re.compile(r"\b(TLS 1\.[0-3]|Apache-2\.0)(?![\w.])")
# Spelled-out counts that are about the page itself, not claims. Add with care.
PHRASE_OK = set()
NUMBER_WORD = re.compile(
    r"\b(three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|"
    r"seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|"
    r"thousand|million|billion|dozen)\b(?:[\s-]+(\w+))?", re.I)
DIGIT_TOKEN = re.compile(r"[^\s()\[\],;:!?\"\u201c\u201d\u2018\u2019]*\d[^\s()\[\],;:!?\"\u201c\u201d\u2018\u2019]*")

problems = []
notes = []


def fail(area, msg):
    problems.append("{:<10} {}".format(area, msg))


def ok(area, msg):
    notes.append("{:<10} {}".format(area, msg))


# --------------------------------------------------------------- page parser

class Page(HTMLParser):
    def __init__(self, rel):
        HTMLParser.__init__(self, convert_charrefs=True)
        self.rel = rel
        self.stack = []            # (tag, quiet?)
        self.ids = set()
        self.refs = []             # (tag, attribute, value, rel attribute)
        self.h1 = 0
        self.title = ""
        self.description = None
        self.lang = None
        self.has_canonical = False
        self.noindex = False
        self.prose = []            # text that must not hold unlisted numbers
        self.facts = []            # (name, shown text)
        self.tech = {}             # group id -> technology rows on the page
        self._group = None
        self._fact = None
        self._in_title = False
        self.errors = []

    def quiet(self):
        return any(q for _, q in self.stack)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.element(tag, a)
        if tag not in VOID:
            cls = (a.get("class") or "").split()
            q = tag in QUIET or "data-source" in a or "fact" in cls
            self.stack.append((tag, q))
            if "fact" in cls and "data-fact" in a:
                if self._fact is not None:
                    self.errors.append("a fact inside a fact")
                self._fact = [a["data-fact"], "", len(self.stack)]
            if tag == "title" and len(self.stack) == 3:
                self._in_title = True

    def handle_startendtag(self, tag, attrs):
        self.element(tag, dict(attrs))

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack or self.stack[-1][0] != tag:
            self.errors.append("</{}> closes <{}> near line {}".format(
                tag, self.stack[-1][0] if self.stack else "nothing", self.getpos()[0]))
            return
        if self._fact is not None and self._fact[2] == len(self.stack):
            self.facts.append((self._fact[0], self._fact[1].strip()))
            self._fact = None
        self.stack.pop()
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._fact is not None:
            self._fact[1] += data
        if self._in_title:
            self.title += data
        if not self.quiet() and any(t == "body" for t, _ in self.stack):
            self.prose.append(data)

    def element(self, tag, a):
        if "id" in a:
            if a["id"] in self.ids:
                self.errors.append("id '{}' is used twice".format(a["id"]))
            self.ids.add(a["id"])
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "h1":
            self.h1 += 1
        if tag == "meta" and a.get("name") == "description":
            self.description = a.get("content", "")
        if tag == "meta" and a.get("name") == "robots" and "noindex" in a.get("content", ""):
            self.noindex = True
        if tag == "link" and a.get("rel") == "canonical":
            self.has_canonical = True
        if tag == "section" and "tech-group" in (a.get("class") or "").split():
            self._group = a.get("aria-labelledby")
            self.tech[self._group] = 0
        if "data-tech" in a:
            if self._group is None:
                self.errors.append("a technology row outside a group")
            else:
                self.tech[self._group] += 1
        for key in ("href", "src"):
            if key in a:
                self.refs.append((tag, key, a[key], a.get("rel", "")))
        # what the Content-Security-Policy would block, caught here first
        if tag == "style":
            self.errors.append("a <style> element (the policy allows only the stylesheet)")
        if tag == "script" and not a.get("src"):
            self.errors.append("an inline <script>")
        if tag in ("iframe", "object", "embed", "form", "base"):
            self.errors.append("a <{}> element".format(tag))
        for key in a:
            if key == "style":
                self.errors.append("a style attribute on <{}>".format(tag))
            if key.startswith("on"):
                self.errors.append("an {} attribute on <{}>".format(key, tag))
        if tag == "img" and not a.get("alt") and a.get("alt") != "":
            self.errors.append("an <img> without alt text")


def dist_files():
    out = []
    for base, _, names in os.walk(DIST):
        for n in sorted(names):
            out.append(os.path.relpath(os.path.join(base, n), DIST))
    return sorted(out)


def url_to_file(url):
    path = url.split("#")[0].split("?")[0]
    if path.endswith("/"):
        path += "index.html"
    return path.lstrip("/")


# --------------------------------------------------------------- the portfolio

def portfolio_facts():
    """The portfolio's facts.py as a module, or None when it is not alongside."""
    path = os.path.join(PORTFOLIO_DIR, "facts.py")
    if not os.path.isfile(path):
        return None
    spec = importlib.util.spec_from_file_location("portfolio_facts", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check_shared():
    """A figure that both sites show must be the same figure."""
    theirs = portfolio_facts()
    if theirs is None:
        ok("shared", "the portfolio's repository is not alongside; {} shared figures not compared here".format(
            len(facts.SHARED)))
        return
    for name, (value, _) in sorted(facts.SHARED.items()):
        if name not in theirs.FACTS:
            fail("shared", "{}: the portfolio has no figure of that name".format(name))
        elif theirs.FACTS[name][0] != value:
            fail("shared", "{}: this site says {}, the portfolio says {}".format(name, value, theirs.FACTS[name][0]))
    for mine, other in sorted(facts.SHARED_TEXT.items()):
        if theirs.TEXT.get(other) != facts.TEXT[mine]:
            fail("shared", "text '{}' differs from the portfolio's '{}'".format(mine, other))
    ok("shared", "{} figures and {} strings match the portfolio's facts.py".format(
        len(facts.SHARED), len(facts.SHARED_TEXT)))


# ------------------------------------------------------------------- numbers

def check_numbers(pages):
    f = dict((k, v[0]) for k, v in facts.FACTS.items())
    if set(facts.SHARED) & set(facts.LOCAL):
        fail("numbers", "a figure is listed as both shared and local")

    # The technology counts, counted a second time from the page as built.
    counted = {}
    for rel, page in pages:
        for group, n in page.tech.items():
            counted[group] = counted.get(group, 0) + n
    want = dict((g["id"], g["fact"]) for g in T.GROUPS)
    for group, fact in sorted(want.items()):
        if str(counted.get(group, 0)) != f[fact]:
            fail("numbers", "{}: facts.py says {}, the built page has {} rows".format(fact, f[fact], counted.get(group, 0)))
    if set(counted) - set(want):
        fail("numbers", "the built page has a technology group that data/technologies.py does not")
    if str(sum(counted.values())) != f["tech_total"]:
        fail("numbers", "tech_total: facts.py says {}, the built page has {} rows".format(f["tech_total"], sum(counted.values())))
    if str(len(counted)) != f["tech_groups"]:
        fail("numbers", "tech_groups: facts.py says {}, the built page has {} groups".format(f["tech_groups"], len(counted)))

    shown = 0
    for rel, page in pages:
        for name, text_shown in page.facts:
            shown += 1
            if name not in facts.FACTS:
                fail("numbers", "{}: shows unknown fact '{}'".format(rel, name))
                continue
            value = facts.FACTS[name][0]
            forms = {value}
            if value.isdigit() and int(value) < len(WORDS):
                forms.add(WORDS[int(value)])
            if text_shown.lower() not in forms:
                fail("numbers", "{}: {} shows '{}', facts.py says '{}'".format(rel, name, text_shown, value))
        prose = TERM_PHRASE_OK.sub(" ", " ".join(page.prose))
        for token in DIGIT_TOKEN.findall(prose):
            token = token.strip(".\u2013-\u00b7")
            if token and not TERM_OK.match(token):
                fail("numbers", "{}: '{}' is not a listed fact (use a fact token, <code> or <time>)".format(rel, token))
        for m in NUMBER_WORD.finditer(prose):
            phrase = " ".join(p for p in (m.group(1), m.group(2)) if p).lower()
            if phrase not in PHRASE_OK:
                fail("numbers", "{}: '{}' is a spelled-out figure outside a fact".format(rel, phrase))
    ok("numbers", "{} facts, {} technology rows counted again from the page, {} figures shown on pages".format(
        len(facts.FACTS), sum(counted.values()), shown))


# --------------------------------------------------------------------- links

def portfolio_ids(target, cache):
    """The ids on one page of the portfolio's build, or None if the page is not there."""
    if target not in cache:
        path = os.path.join(PORTFOLIO_DIR, "dist", target)
        if not os.path.isfile(path):
            cache[target] = None
        else:
            p = Page(target)
            with open(path, encoding="utf-8") as fh:
                p.feed(fh.read())
            p.close()
            cache[target] = p.ids
    return cache[target]


def check_links(pages, files, online):
    known = set(files)
    ids = dict((rel, page.ids) for rel, page in pages)
    portfolio = facts.TEXT["portfolio"]
    have_portfolio = os.path.isdir(os.path.join(PORTFOLIO_DIR, "dist"))
    cache, cross = {}, 0
    internal, external = 0, set()
    for rel, page in pages:
        for tag, key, value, rel_attr in page.refs:
            if value.startswith(("http://", "https://")):
                if tag in ("script", "img", "source", "video", "audio") or (tag == "link" and rel_attr != "canonical"):
                    fail("policy", "{}: <{}> loads {} from another origin".format(rel, tag, value))
                elif tag == "a":
                    external.add(value)
                    if "noopener" not in rel_attr:
                        fail("links", "{}: external link {} lacks rel=noopener".format(rel, value))
                    if value.startswith("http://"):
                        fail("links", "{}: {} is not https".format(rel, value))
                    if have_portfolio and (value == portfolio or value.startswith(portfolio + "/")):
                        cross += 1
                        there = value[len(portfolio):] or "/"
                        found = portfolio_ids(url_to_file(there), cache)
                        if found is None:
                            fail("links", "{}: the portfolio has no page {}".format(rel, there))
                        elif "#" in there and there.split("#")[1] not in found:
                            fail("links", "{}: the portfolio's {} has no such anchor".format(rel, there))
                continue
            if value.startswith(("mailto:", "tel:", "javascript:", "data:")):
                fail("policy", "{}: a {} link".format(rel, value.split(":")[0]))
                continue
            internal += 1
            if value.startswith("#"):
                if value[1:] not in page.ids:
                    fail("links", "{}: no element with id '{}'".format(rel, value[1:]))
                continue
            if not value.startswith("/"):
                fail("links", "{}: '{}' should be an absolute path".format(rel, value))
                continue
            target = url_to_file(value)
            if target not in known:
                fail("links", "{}: {} does not exist".format(rel, value))
            elif "#" in value and value.split("#")[1] not in ids.get(target, set()):
                fail("links", "{}: {} has no such anchor".format(rel, value))
            if tag == "script" and not value.startswith("/assets/"):
                fail("policy", "{}: script {} is not under /assets/".format(rel, value))
    ok("links", "{} internal references resolve, {} external links; {}".format(
        internal, len(external),
        "{} links into the portfolio checked against its build".format(cross) if have_portfolio
        else "the portfolio's build is not alongside, so links into it were not checked"))
    if online:
        import urllib.request
        for url in sorted(external):
            try:
                req = urllib.request.Request(url, method="GET", headers={"User-Agent": "link-check"})
                with urllib.request.urlopen(req, timeout=20) as r:
                    status = r.status
            except Exception as e:  # noqa: BLE001
                status = getattr(e, "code", None) or str(e)
            line = "{} -> {}".format(url, status)
            # LinkedIn answers automated clients with 999; that is not a broken link.
            if status in (200, 999) or (isinstance(status, int) and 300 <= status < 400):
                ok("online", line)
            else:
                fail("online", line)


# ----------------------------------------------------------------- structure

def check_structure(pages):
    titles, descriptions = {}, {}
    for rel, page in pages:
        for e in page.errors:
            fail("structure" if e.startswith(("</", "id ", "a fact", "a technology")) else "policy", "{}: {}".format(rel, e))
        if page.stack:
            fail("structure", "{}: unclosed <{}>".format(rel, page.stack[-1][0]))
        if page.h1 != 1:
            fail("structure", "{}: {} h1 elements, want 1".format(rel, page.h1))
        if page.lang != "en":
            fail("structure", "{}: <html> needs lang=\"en\"".format(rel))
        title = page.title.strip()
        if not title:
            fail("structure", "{}: empty title".format(rel))
        if title in titles:
            fail("structure", "{}: same title as {}".format(rel, titles[title]))
        titles[title] = rel
        d = page.description
        if not d or not (50 <= len(d) <= 230):
            fail("structure", "{}: description is {} characters, want 50 to 230".format(rel, len(d or "")))
        if d in descriptions:
            fail("structure", "{}: same description as {}".format(rel, descriptions[d]))
        descriptions[d] = rel
        if not (page.has_canonical or page.noindex):
            fail("structure", "{}: needs a canonical link or noindex".format(rel))
    ok("structure", "{} pages parse, each with one h1, a title and a description".format(len(pages)))


# -------------------------------------------------------------------- weight

def check_weight(pages):
    budget = int(facts.FACTS["page_budget_kb"][0]) * 1024
    worst = (0, "")
    for rel, page in pages:
        seen, total, zipped = set(), 0, 0
        parts = [rel] + [url_to_file(v) for t, k, v, r in page.refs
                         if v.startswith("/assets/") and (t in ("script", "img") or (t == "link"))]
        for part in parts:
            path = os.path.join(DIST, part)
            if part in seen or not os.path.isfile(path):
                continue
            seen.add(part)
            with open(path, "rb") as fh:
                data = fh.read()
            total += len(data)
            zipped += len(gzip.compress(data, 9))
        if total > budget:
            fail("weight", "{}: {:.1f} KB with its assets, budget {} KB".format(rel, total / 1024.0, budget // 1024))
        if total > worst[0]:
            worst = (total, "{} at {:.1f} KB ({:.1f} KB gzipped)".format(rel, total / 1024.0, zipped / 1024.0))
    ok("weight", "heaviest page: {}; budget {} KB".format(worst[1], budget // 1024))


# --------------------------------------------------------------------- theme

def luminance(hex_color):
    v = [int(hex_color[i:i + 2], 16) / 255.0 for i in (1, 3, 5)]
    v = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in v]
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]


def contrast(a, b):
    la, lb = sorted([luminance(a), luminance(b)], reverse=True)
    return (la + 0.05) / (lb + 0.05)


# Every pair of text color and background the stylesheet puts together.
TEXT_ON = ["--page", "--surface", "--surface-2"]
PAIRS = ([(fg, bg) for fg in ("--ink", "--text", "--text-2", "--link") for bg in TEXT_ON] +
         [("--live-ink", "--page"), ("--live-ink", "--surface"), ("--on-btn", "--btn"),
          ("--tag-onprem", "--surface"), ("--tag-aws", "--surface"), ("--tag-onprem", "--page"),
          ("--tag-aws", "--page")])


def check_theme():
    with open(os.path.join(ROOT, "assets", "style.css"), encoding="utf-8") as fh:
        css = fh.read()
    blocks = re.findall(r"/\* dark:begin \*/(.*?)/\* dark:end \*/", css, re.S)
    norm = [" ".join(b.split()) for b in blocks]
    if len(norm) != 2 or norm[0] != norm[1]:
        fail("theme", "style.css: want two identical dark blocks, found {}".format(len(norm)))
        return
    light = css.split("@media (prefers-color-scheme:dark)")[0]
    lowest = 99.0
    for label, block in (("light", light), ("dark", norm[0])):
        tok = dict(re.findall(r"(--[a-z0-9-]+):\s*(#[0-9a-fA-F]{6})\b", block))
        for fg, bg in PAIRS:
            if fg not in tok or bg not in tok:
                fail("theme", "{}: token {} or {} is missing".format(label, fg, bg))
                continue
            c = contrast(tok[fg], tok[bg])
            lowest = min(lowest, c)
            if c < 4.5:
                fail("theme", "{}: {} on {} has contrast {:.2f}, want 4.5".format(label, fg, bg, c))
    ok("theme", "dark blocks match; lowest text contrast {:.2f}".format(lowest))


# ------------------------------------------------------------------- privacy

TEXT_EXT = (".html", ".css", ".js", ".json", ".txt", ".xml", ".svg", ".py", ".md", ".yml", ".yaml", ".toml", "")
SKIP_DIRS = {"dist", ".git", "__pycache__", "node_modules"}
ACCOUNT = re.compile(r"(?<![\d.])\d{12}(?![\d.])|(?<!\d)\d{4}[- ]\d{4}[- ]\d{4}(?!\d)")
IPV4 = re.compile(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
HEX32 = re.compile(r"(?<![0-9a-fA-F])[0-9a-f]{32}(?![0-9a-fA-F])")   # the shape of an account or zone id
IP_OK = {"127.0.0.1", "0.0.0.0"}


def deny_list():
    path = os.environ.get("SITE_DENYLIST_FILE") or os.path.join(ROOT, "..", "career", "denylist.txt")
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8") as fh:
        terms = [line.strip() for line in fh if line.strip() and not line.startswith("#")]
    return [(t, re.compile(r"(?<![A-Za-z0-9])" + re.escape(t) + r"(?![A-Za-z0-9])", re.I)) for t in terms]


def scan_tree(base, label, deny):
    count = 0
    for folder, dirs, names in os.walk(base):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS or base == DIST]
        for n in sorted(names):
            if os.path.splitext(n)[1].lower() not in TEXT_EXT or n.startswith(".DS_"):
                continue
            path = os.path.join(folder, n)
            rel = label + os.path.relpath(path, base)
            try:
                with open(path, encoding="utf-8") as fh:
                    text = fh.read()
            except (UnicodeDecodeError, OSError):
                continue
            count += 1
            for m in ACCOUNT.finditer(text):
                fail("privacy", "{}: a 12-digit number".format(rel))
            for m in IPV4.finditer(text):
                if m.group(0) not in IP_OK:
                    fail("privacy", "{}: an IP address".format(rel))
            for m in EMAIL.finditer(text):
                fail("privacy", "{}: an email address".format(rel))
            for m in HEX32.finditer(text):
                fail("privacy", "{}: a 32-character hex id".format(rel))
            for term, rx in deny or []:
                if rx.search(text):
                    # the term itself is not printed: this output can end up in a public log
                    fail("privacy", "{}: a deny-listed term ({} letters, starts '{}')".format(rel, len(term), term[:1]))
    return count


def check_privacy():
    deny = deny_list()
    n = scan_tree(DIST, "dist/", deny) + scan_tree(ROOT, "", deny)
    ok("privacy", "{} files scanned for account numbers, IP addresses and email addresses; deny list: {}".format(
        n, "{} terms".format(len(deny)) if deny is not None else "not present here, pattern checks only"))


# ---------------------------------------------------------------------- main

def main():
    if not os.path.isdir(DIST):
        raise SystemExit("verify: run build.py first")
    files = dist_files()
    pages = []
    for rel in files:
        if rel.endswith(".html"):
            p = Page(rel)
            with open(os.path.join(DIST, rel), encoding="utf-8") as fh:
                p.feed(fh.read())
            p.close()
            pages.append((rel, p))
    check_structure(pages)
    check_links(pages, files, "--online" in sys.argv)
    check_numbers(pages)
    check_shared()
    check_weight(pages)
    check_theme()
    check_privacy()
    for line in notes:
        print("ok    " + line)
    for line in problems:
        print("FAIL  " + line)
    if problems:
        raise SystemExit("verify: {} problem(s)".format(len(problems)))
    print("verify: all checks passed")


if __name__ == "__main__":
    main()
