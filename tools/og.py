#!/usr/bin/env python3
"""Draw assets/og.png, the card shown when a link to the site is shared.

Run by hand when the words on the card change:  python3 tools/og.py
It needs Google Chrome, which CI does not have, so the PNG is committed.
The words come from facts.py, the same as every page, and the logo is the
partial that the home page uses.
"""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import facts  # noqa: E402

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

HTML = """<!doctype html><meta charset="utf-8">
<style>
*{{box-sizing:border-box}}
html,body{{margin:0;width:1200px;height:630px;background:#ffffff;color:#3f4a5c;overflow:hidden}}
body{{font:30px/1.42 system-ui,-apple-system,"Helvetica Neue",Arial,sans-serif;padding:70px 76px;-webkit-font-smoothing:antialiased}}
.k{{font:600 19px ui-monospace,SFMono-Regular,Menlo,monospace;letter-spacing:.12em;color:#5b6576}}
.w{{margin:26px 0 0;font-size:46px;line-height:1.1;letter-spacing:-.01em;color:#5b6576;font-weight:450}}
.w b{{color:#0e1a33;font-weight:680}}
h1{{font-weight:640;font-size:76px;line-height:1.03;letter-spacing:-.026em;color:#0e1a33;margin:30px 0 0;max-width:720px}}
p{{margin:30px 0 0;max-width:690px}}
.foot{{position:absolute;left:76px;bottom:56px;font:600 24px ui-monospace,SFMono-Regular,Menlo,monospace;color:#5b6576}}
.art{{position:absolute;right:86px;bottom:92px;width:300px}}
.art svg{{display:block;width:260px;height:312px;margin:0 auto}}
.sail-mast{{stroke:#654321}}
.sail-pole{{stroke:#000000}}
.line{{position:relative;height:2px;background:#d5dce6}}
.line i{{position:absolute;left:50%;top:-2px;width:56%;height:6px;border-radius:3px;transform:translateX(-50%);background:linear-gradient(90deg,#2563eb,#06b6d4)}}
</style>
<div class="k">NEW YORK CITY &middot; FOUNDED {founded}</div>
<div class="w"><b>Blue Sail</b> Technologies</div>
<h1>Built from the ground up with AI.</h1>
<p>{tagline}</p>
<div class="foot">{host}</div>
<div class="art">{sail}<div class="line"><i></i></div></div>
"""


def main():
    with open(os.path.join(ROOT, "templates", "partials", "sail-hero.html"), encoding="utf-8") as f:
        sail = f.read()
    html = HTML.format(
        founded=facts.TEXT["founded"].upper(),
        tagline=facts.TEXT["tagline"],
        host=facts.TEXT["origin"].split("//", 1)[1],
        sail=sail,
    )
    out = os.path.join(ROOT, "assets", "og.png")
    with tempfile.TemporaryDirectory() as tmp:
        page = os.path.join(tmp, "og.html")
        with open(page, "w", encoding="utf-8") as f:
            f.write(html)
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                        "--force-device-scale-factor=1", "--window-size=1200,630",
                        "--screenshot=" + out, "file://" + page],
                       check=True, capture_output=True)
    print("wrote {} ({:.1f} KB)".format(out, os.path.getsize(out) / 1024.0))


if __name__ == "__main__":
    main()
