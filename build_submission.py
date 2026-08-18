"""Repackage the four spinners as independent, self-contained bundles.

Each submission/NN-name/ folder stands alone: open the .html in a browser and it
works, with no sibling file, no build step and no network. Nothing in a folder
references anything outside it, so one folder can be submitted on its own.

build_svgs.py owns the animation itself. This script wraps each master SVG in a
real HTML document and prefixes every class, keyframe and id with the spinner's
own name, so all four can also be inlined into one page without colliding.
"""
import json
import pathlib
import re
import shutil

import build_svgs as S

D = pathlib.Path(__file__).parent
OUT = D / "spinners"
MASTERS = D / "masters"

SPINNERS = [
    dict(
        key="fill", n="01", fn=S.fill, title="Fill", size=96,
        blurb="The mark as a vessel. One waterline crosses all three shapes at "
              "once, which is what makes three disconnected polygons read as a "
              "single container. The core stays empty for the whole climb and "
              "locks solid at the top, and the lock is what releases the pour.",
        note="Built for page and route loads. The waterline needs room: the "
             "small-size lift keeps the mark legible down to 24px, but the "
             "level itself stops reading below about 40px, so pair it with "
             "Register or Ring for buttons and inline states.",
    ),
    dict(
        key="flip", n="02", fn=S.flip, title="Flip", size=64,
        blurb="The mark as a struck token, flipping on its vertical axis while "
              "it bounces. The mark is mirror-symmetric, so half a turn reads "
              "as a whole one -- double the revolution for half the motion, and "
              "it lands face-on every time.",
        note="The tapered sliver at the crossover is deliberate: a flat mark at "
             "90 degrees has zero width and would blink out twice a second "
             "without it. This one translates vertically, so it belongs on a "
             "page rather than inside a button.",
    ),
    dict(
        key="ring", n="03", fn=S.ring, title="Ring", size=48,
        blurb="A 24-tick charge meter with the mark held inside. Ticks fill on "
              "an eased curve, hold, then chase out the far end, so the loop "
              "never visibly resets.",
        note="The only one whose silhouette is a circle, so it keeps its shape "
             "in a button at 20px. Its unlit track is also the faintest thing "
             "in the set: at the large-size value it washes out completely on a "
             "white card, which is what the small-size lift exists to fix.",
    ),
    dict(
        key="register", n="04", fn=S.register, title="Register", size=48,
        blurb="Two halves drift out of alignment and wander, quietly "
              "disagreeing, then snap into register and the core lands. "
              "Disagreement resolving into agreement, once per loop.",
        note="Nothing spins, travels or fills and the footprint never changes, "
             "so this is the quietest of the four and the one that works "
             "inline. The wander is intentionally slow and smooth; twitchy "
             "would read as a rendering fault rather than a choice.",
    ),
]

SHELL = """*,*::before,*::after{{box-sizing:border-box}}
html,body{{min-height:100%}}
body{{margin:0;min-height:100vh;display:grid;place-items:center;
  font-family:system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif}}
body.surface-light{{background:#F5F5F5;color:#070707}}
body.surface-dark{{background:#070707;color:#F5F5F5}}
.sr-only{{position:absolute;width:1px;height:1px;margin:-1px;padding:0;border:0;
  overflow:hidden;white-space:nowrap;clip:rect(0,0,0,0);clip-path:inset(50%)}}

/* the spinner inherits `color`, so one file covers light and dark */
.gl-spinner{{--base:{base}s;--speed:1;--cycle:calc(var(--base)*var(--speed));
  display:grid;place-items:center;width:{size}px;height:{size}px;flex:0 0 auto}}
.gl-spinner svg{{display:block;width:100%;height:100%;overflow:visible}}
.gl-spinner.size-20{{width:20px;height:20px}}
.gl-spinner.size-24{{width:24px;height:24px}}
.gl-spinner.size-32{{width:32px;height:32px}}
.gl-spinner.size-48{{width:48px;height:48px}}
.gl-spinner.size-64{{width:64px;height:64px}}
.gl-spinner.size-96{{width:96px;height:96px}}
.gl-spinner.size-148{{width:148px;height:148px}}
.gl-spinner.speed-slow{{--speed:1.6}}
.gl-spinner.speed-normal{{--speed:1}}
.gl-spinner.speed-fast{{--speed:.65}}

/* Faint parts are tuned for large sizes and wash out when the whole mark is
   28px on a white card. Each size class lifts them back to legible. */
{tiers}"""

TIER_RULE = (".gl-spinner.size-{n}{{--gl-faint:{F};--gl-track:{T};"
             "--gl-hair:{H};--gl-rim:{R}}}")

AUTO_SURFACE = """body.surface-light,body.surface-auto{background:#F5F5F5;color:#070707}
@media (prefers-color-scheme:dark){body.surface-auto{background:#070707;color:#F5F5F5}}"""

DOC = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="Self-contained CSS-animated {title} GenLayer loading spinner.">
<title>{title} - GenLayer spinner</title>
<style>
{shell}

{css}
</style>
</head>
<body class="{surface}">
<main>
<h1 class="sr-only">{title} - GenLayer loading spinner</h1>
<div class="gl-spinner size-{size} speed-normal" role="status" aria-label="Loading">
{svg}<span class="sr-only">Loading</span>
</div>
</main>
</body>
</html>
"""


def dissect(master, key):
    """Split a master SVG into (base_seconds, css, inline_svg), names prefixed."""
    css = re.search(r"<style>(.*?)</style>", master, re.S).group(1)
    body = master.split("</style>", 1)[1].rsplit("</svg>", 1)[0].strip()

    css = css.replace(S.ROOTCSS, "").strip()  # the page owns the colour now
    rule = re.search(r"svg\{--cycle:([\d.]+)s;overflow:visible\}", css)
    base = rule.group(1)
    css = css.replace(rule.group(0), "").strip()

    names = set(re.findall(r"@keyframes\s+([\w-]+)", css))
    names |= {c for v in re.findall(r'class="([^"]+)"', body) for c in v.split()}
    names |= set(re.findall(r"\.([A-Za-z][\w-]*)", css))
    for name in sorted(names, key=len, reverse=True):
        new = "{}-{}".format(key, name)
        css = re.sub(r"(?<![\w-])\.{}(?![\w-])".format(name), "." + new, css)
        css = re.sub(r"(?<=@keyframes ){}(?![\w-])".format(name), new, css)
        css = re.sub(r"(?<=animation:){}(?![\w-])".format(name), new, css)
        body = re.sub(
            r'class="([^"]*?)(?<![\w-]){}(?![\w-])([^"]*?)"'.format(name),
            lambda m: 'class="{}{}{}"'.format(m.group(1), new, m.group(2)),
            body,
        )
    for ident in set(re.findall(r'id="([^"]+)"', body)):
        body = body.replace('id="{}"'.format(ident), 'id="{}-{}"'.format(key, ident))
        body = body.replace("url(#{})".format(ident), "url(#{}-{})".format(key, ident))

    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" '
           'aria-hidden="true" focusable="false">\n{}\n</svg>'.format(body))
    return base, css, svg


FORBIDDEN = [
    (r"<script\b", "contains a script"),
    (r"<link\b", "depends on an external stylesheet"),
    (r'(?:src|href)\s*=\s*["\'](?:https?:)?//', "loads a remote asset"),
    (r"@import", "imports CSS"),
    (r"requestAnimationFrame|setInterval|setTimeout", "animates with JavaScript"),
    (r"javascript:", "contains a javascript: URL"),
]
REQUIRED = [
    (r"<!doctype html>", "is not a complete document"),
    (r"@keyframes", "embeds no animation"),
    (r'role="status"', "exposes no loading status"),
    (r'<span class="sr-only">Loading</span>', "has no accessible fallback text"),
    (r'aria-hidden="true"', "does not hide the decorative SVG"),
    (r"prefers-reduced-motion", "has no reduced-motion fallback"),
]


def check(html, where):
    """Enforce every promise the READMEs make about these files."""
    for pattern, why in FORBIDDEN:
        assert not re.search(pattern, html, re.I), "{} {}".format(where, why)
    for pattern, why in REQUIRED:
        assert re.search(pattern, html, re.I), "{} {}".format(where, why)


def readme(spec, base):
    key, size, title = spec["key"], spec["size"], spec["title"]
    bar = "=" * (len(title) + 28)
    return """{title} - GENLAYER LOADING SPINNER
{bar}

{blurb}

FILES
-----
  {key}.html            open in a browser; follows the viewer's light/dark setting
  {key}-on-light.html   locked to Ceramic Node #F5F5F5
  {key}-on-dark.html    locked to Carbon Void #070707
  {key}.svg             the animation alone, for inline use or <img>
  {key}-on-light.svg    locked colour, for <img> on a light surface
  {key}-on-dark.svg     locked colour, for <img> on a dark surface

USE
---
1. Open the .html directly, or copy its <style> block and the .gl-spinner
   element into your own page.
2. Or drop in the SVG:
   <img src="{key}.svg" width="{size}" height="{size}" alt="Loading">
3. Inlined, the spinner takes its colour from CSS `color`, so one file covers
   both surfaces. Through <img> the colour has to be baked in, which is what
   the -on-light and -on-dark files are for.

SIZE AND SPEED
--------------
On the .gl-spinner element, replace size-{size} with size-20, size-24, size-32,
size-48, size-64, size-96 or size-148, and speed-normal with speed-slow or
speed-fast. Or set --cycle directly. One cycle is {base}s at normal speed.

SURFACE
-------
Put surface-light or surface-dark on the body or any ancestor.

ACCESSIBILITY
-------------
role="status", an accessible label, visually hidden "Loading" text, the
decorative SVG hidden from assistive technology, and a reduced-motion fallback
that keeps the mark breathing rather than freezing it -- a spinner still has to
say "alive".

NO DEPENDENCIES
---------------
No JavaScript, no webfont, no network request, no build step; CSS keyframes
only. Every class, keyframe and id is prefixed "{key}-", so several of these
spinners can be inlined into one document without colliding.

NOTE
----
{note}
""".format(title=title.upper(), bar=bar, blurb=spec["blurb"], key=key,
           size=size, base=base, note=spec["note"])


def build():
    written, manifest = [], []
    for spec in SPINNERS:
        key = spec["key"]
        folder = OUT / "{}-{}".format(spec["n"], key)
        folder.mkdir(parents=True, exist_ok=True)

        base, css, svg = dissect(spec["fn"](), key)
        tiers = "\n".join(TIER_RULE.format(n=n, **S.tier(n))
                          for n in (20, 24, 32, 48, 64, 96, 148))
        shell = SHELL.format(base=base, size=spec["size"], tiers=tiers)

        for suffix, surface in [("", "surface-auto"),
                                ("-on-light", "surface-light"),
                                ("-on-dark", "surface-dark")]:
            body_css = shell
            if surface == "surface-auto":
                body_css = shell.replace(
                    "body.surface-light{background:#F5F5F5;color:#070707}",
                    AUTO_SURFACE)
            html = DOC.format(title=spec["title"], shell=body_css, css=css,
                              surface=surface, size=spec["size"], svg=svg)
            name = "{}{}.html".format(key, suffix)
            check(html, name)
            (folder / name).write_text(html, encoding="utf-8")
            written.append(folder / name)

            src = MASTERS / "{}-{}{}.svg".format(spec["n"], key, suffix)
            dst = folder / "{}{}.svg".format(key, suffix)
            shutil.copyfile(src, dst)
            written.append(dst)

        (folder / "README.txt").write_text(readme(spec, base), encoding="utf-8")
        written.append(folder / "README.txt")

        manifest.append(dict(
            id=key, order=int(spec["n"]), label=spec["title"], folder=folder.name,
            html="{}.html".format(key), svg="{}.svg".format(key),
            defaultSize=spec["size"], cycleSeconds=float(base),
            format="HTML + CSS/SVG", javascript=False, standalone=True,
            description=spec["blurb"]))

    (OUT / "manifest.json").write_text(json.dumps(dict(
        name="GenLayer Portal spinners", version=1, javascript=False,
        palette=dict(carbonVoid="#070707", ceramicNode="#F5F5F5"),
        sizes=[20, 24, 32, 48, 64, 96, 148],
        speeds=dict(slow=1.6, normal=1.0, fast=0.65),
        spinners=manifest), indent=2) + "\n", encoding="utf-8")
    written.append(OUT / "manifest.json")

    for path in written:
        print("{:<44} {:>7} bytes".format(str(path.relative_to(D)),
                                          path.stat().st_size))
    return manifest


if __name__ == "__main__":
    build()
