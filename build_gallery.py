"""Emit submission/gallery.html and submission/README.md.

The gallery inlines all four spinners in one document, which is only safe
because build_submission.py prefixes every class, keyframe and id with the
spinner's own name.
"""
import pathlib
import re

import build_svgs as S
from build_submission import (FORBIDDEN, OUT, SPINNERS, build, dissect)

D = pathlib.Path(__file__).parent

GALLERY_CSS = """*,*::before,*::after{box-sizing:border-box}
body{margin:0;background:#FFF;color:#070707;font:400 16px/1.55 system-ui,-apple-system,
  "Segoe UI",Roboto,Arial,sans-serif}
.wrap{max-width:980px;margin:0 auto;padding:56px 24px 80px}
h1{font-size:34px;letter-spacing:-.03em;margin:0 0 10px}
.lede{color:#55555f;max-width:64ch;margin:0 0 8px}
h2{font-size:20px;letter-spacing:-.02em;margin:0 0 6px}
.eyebrow{font:500 11px/1 ui-monospace,SFMono-Regular,Menlo,monospace;letter-spacing:.16em;
  text-transform:uppercase;color:#8B8B97;margin-bottom:20px}
section{margin-top:48px;border-top:1px solid #E3E3E9;padding-top:26px}
.blurb{color:#55555f;max-width:66ch;margin:0 0 18px;font-size:15px}
.pair{display:grid;grid-template-columns:1fr 1fr;border:1px solid #E3E3E9}
.surface-light{background:#F5F5F5;color:#070707}
.surface-dark{background:#070707;color:#F5F5F5}
.pair>div{padding:26px 18px 16px;display:flex;flex-wrap:wrap;align-items:flex-end;
  justify-content:center;gap:22px}
.cell{display:flex;flex-direction:column;align-items:center;gap:7px}
.cell b{font:400 9.5px/1 ui-monospace,SFMono-Regular,Menlo,monospace;opacity:.45}
.files{font:400 12.5px/1.7 ui-monospace,SFMono-Regular,Menlo,monospace;color:#8B8B97;
  margin-top:12px}
.files a{color:#4B4B55;text-decoration:none;border-bottom:1px solid #D8D8E0}
.files a:hover{color:#070707;border-bottom-color:#070707}
@media (prefers-color-scheme:dark){.files a{color:#B6B6C0;border-bottom-color:#3A3A45}
  .files a:hover{color:#fff;border-bottom-color:#fff}}
.sr-only{position:absolute;width:1px;height:1px;margin:-1px;padding:0;border:0;
  overflow:hidden;white-space:nowrap;clip:rect(0,0,0,0);clip-path:inset(50%)}
.gl-spinner{--speed:1;--cycle:calc(var(--base)*var(--speed));display:grid;
  place-items:center;flex:0 0 auto}
.gl-spinner svg{display:block;width:100%;height:100%;overflow:visible}
@media (prefers-color-scheme:dark){body{background:#0B0B0F;color:#F2F2F4}
  .lede,.blurb{color:#A6A6B1}section{border-top-color:#26262F}.pair{border-color:#26262F}}
@media (max-width:640px){.pair{grid-template-columns:1fr}}"""

SIZES = [96, 64, 48, 32, 24, 20]

# cells carry explicit pixel sizes rather than the bundles' size classes, so the
# faint-element tier has to be written onto each one
CELL = ('<div class="cell"><div class="gl-spinner" role="status" aria-label="Loading" '
        'style="--base:{base}s;width:{n}px;height:{n}px;'
        '--gl-faint:{F};--gl-track:{T};--gl-hair:{H};--gl-rim:{R}">{svg}'
        '<span class="sr-only">Loading</span></div><b>{n}</b></div>')

SECTION = """<section>
<h2>{n} &mdash; {title}</h2>
<p class="blurb">{blurb}</p>
<div class="pair"><div class="surface-light">{light}</div><div class="surface-dark">{dark}</div></div>
<p class="files"><a href="spinners/{folder}/{key}.html">{key}.html</a> &nbsp;&middot;&nbsp;
<a href="spinners/{folder}/{key}.svg">{key}.svg</a> &nbsp;&middot;&nbsp;
<a href="spinners/{folder}/README.txt">README</a></p>
</section>"""

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="Four self-contained CSS-animated GenLayer Portal loading spinners.">
<title>GenLayer Portal spinners</title>
<style>
{css}

{spinners}
</style>
</head>
<body>
<svg width="0" height="0" aria-hidden="true" style="position:absolute">{defs}</svg>
<div class="wrap">
<p class="eyebrow">GenLayer Portal &middot; loading states</p>
<h1>Four spinners</h1>
<p class="lede">Every one is a self-contained folder: open its HTML and it works, with no
build step, no JavaScript, no webfont and no network request. Each takes its colour from
CSS <code>color</code>, so a single file covers Ceramic Node and Carbon Void.</p>
<p class="lede">Shown at 96, 64, 48, 32, 24 and 20px on both surfaces.</p>
{sections}
</div>
</body>
</html>
"""

INDEX = """# GenLayer Portal spinners

Four loading spinners built on the GenLayer mark. Each one is a **self-contained
folder** -- open its `.html` in a browser and it runs. No build step, no
JavaScript, no webfont, no network request; CSS keyframes only.

Open [`index.html`](../index.html) at the repo root to see all four at six sizes
on both surfaces.

| | Spinner | Standalone | Idea | Best at |
| --- | --- | --- | --- | --- |
{rows}

## Using one

Any folder can be taken on its own. Inside each, the animation ships as a
complete HTML page and as a bare SVG, in three colour treatments:

- `NAME.html` -- follows the viewer's light/dark setting
- `NAME-on-light.html` / `NAME-on-dark.html` -- locked surface
- `NAME.svg` -- inline it, or use it as `<img>` or a CSS background
- `NAME-on-light.svg` / `NAME-on-dark.svg` -- locked colour, for `<img>`

Inlined, the spinner inherits CSS `color`, so one file covers both surfaces.
Through `<img>` the colour has to be baked in, which is what the locked variants
are for: inside an `<img>`, `prefers-color-scheme` follows the operating system
rather than the page the image sits on.

## Size, speed, surface

On the `.gl-spinner` element swap `size-48` for `size-20`, `size-24`, `size-32`,
`size-64`, `size-96` or `size-148`, and `speed-normal` for `speed-slow` or
`speed-fast`. Or set `--cycle` directly. Put `surface-light` or `surface-dark`
on any ancestor.

## Accessibility

Every file exposes `role="status"` with an accessible label, visually hidden
"Loading" text, and hides the decorative SVG from assistive technology. Under
`prefers-reduced-motion` the mark stops moving but keeps breathing -- a spinner
still has to say "alive".

## Colour

Carbon Void `#070707` and Ceramic Node `#F5F5F5`, and nothing else. The
animations are monochrome by choice: the brand guidance asks for a "stark,
high-contrast primary core, stripped of all visual noise", and a loading state
seen hundreds of times a day is where that argument is strongest. Because each
spinner inherits `color`, putting Kinetic Cobalt `#110FFF` back in is a one-line
change at the point of use.

## Rebuilding

```bash
python build_svgs.py        # the four master SVGs
python build_submission.py  # wrap them into standalone bundles
python build_gallery.py     # root index.html + this file
```

`build_submission.py` refuses to write a file that contains a script tag, an
external stylesheet, a remote URL, a CSS import or a JavaScript timer, or that
is missing its status role, fallback text or reduced-motion rule.
"""

BEST = {"fill": "Page and route loads", "flip": "Page loads",
        "ring": "Buttons, cards, 20px", "register": "Inline, small sizes"}


def main():
    manifest = build()

    css_blocks, sections, defs = [], [], []
    for spec in SPINNERS:
        base, css, svg = dissect(spec["fn"](), spec["key"])
        css_blocks.append(css)
        # every instance of a spinner repeats its markup, so the shared <defs>
        # are hoisted into one document-level block: duplicate ids would make
        # all twelve copies resolve to the first one anyway.
        for block in re.findall(r"<defs>.*?</defs>", svg, re.S):
            defs.append(re.sub(r"</?defs>", "", block).strip())
            svg = svg.replace(block, "")
        panes = {}
        for surface in ("light", "dark"):
            panes[surface] = "".join(
                CELL.format(base=base, n=n, svg=svg, **S.tier(n)) for n in SIZES)
        sections.append(SECTION.format(
            n=spec["n"], title=spec["title"], blurb=spec["blurb"],
            light=panes["light"], dark=panes["dark"],
            folder="{}-{}".format(spec["n"], spec["key"]), key=spec["key"]))

    page = PAGE.format(css=GALLERY_CSS, spinners="\n\n".join(css_blocks),
                       defs="".join(defs), sections="\n".join(sections))
    ids = re.findall(r'id="([^"]+)"', page)
    assert len(ids) == len(set(ids)), "gallery.html has duplicate ids"
    for pattern, why in FORBIDDEN:
        assert not re.search(pattern, page, re.I), "gallery.html {}".format(why)
    (D / "index.html").write_text(page, encoding="utf-8")

    rows = "\n".join(
        "| `{:02d}` | **{}** | [`{}/{}`]({}/{}) | {}. | {} |".format(
            item["order"], item["label"], item["folder"], item["html"],
            item["folder"], item["html"],
            item["description"].split(".")[0], BEST[item["id"]])
        for item in manifest)
    (OUT / "README.md").write_text(INDEX.format(rows=rows), encoding="utf-8")

    for name in ("README.md",):
        print("{:<44} {:>7} bytes".format("spinners/" + name,
                                          (OUT / name).stat().st_size))


if __name__ == "__main__":
    main()
