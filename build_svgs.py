"""Emit the four standalone spinner SVGs.

Each file is self-contained: no external refs, no script, CSS animation only, so
it works as <img src>, as an inline node, or as a CSS background.

Colour contract - the svg:root trick:
  `svg:root` only matches when the SVG is its own document (i.e. loaded through
  <img> or as a background). Inlined into HTML the <svg> is not the root, the
  rule drops out, and currentColor inherits from whatever it sits in. So one
  file covers both without a variant.

The flip's scaleX table is computed rather than eyeballed: scaleX = |cos(angle)|
is exactly the orthographic projection of a Y-axis rotation, and the mark is
mirror-symmetric so the sign never matters. The angle itself is eased, then
sampled - easing scaleX directly would not be the same curve.
"""
import math, pathlib

D = pathlib.Path(__file__).parent
OUT = D / "masters"  # staging; build_submission.py copies these into the bundles
OUT.mkdir(exist_ok=True)

BL = "M44.26 32.35 27.72 67.12 43.29 74.9 0 91.93 44.26 0Z"
BR = "M53.5 32.35 70.04 67.12 54.47 74.9 97.76 91.93 53.5 0Z"
CO = "M48.64 43.78 58.33 62.94 48.64 67.69 39.47 62.92Z"

HEAD = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" '
        'width="100" height="100" role="img" aria-label="Loading">\n'
        '<title>{title}</title>\n')

# every file gets the same two-line colour contract
# `svg:root` matches ONLY when the file is its own document (<img>, CSS
# background). Inlined, it drops out and currentColor inherits from context.
# Note: inside an <img>, prefers-color-scheme follows the OS theme, NOT the
# element the image sits on - which is why the locked variants below exist.
ROOTCSS = """svg:root{color:#070707}
@media (prefers-color-scheme:dark){svg:root{color:#F5F5F5}}"""
LOCKED = {"on-light": "svg{color:#070707}", "on-dark": "svg{color:#F5F5F5}"}

# Faint elements - Fill's empty vessel, Fill's rim, Ring's unlit track - were
# tuned by eye at ~96px. Rendered at 28px in a Portal stat card they wash out
# almost completely on a white surface, so the spinner reads as a static logo.
# These are the values for the size actually being drawn; TIERS raises them as
# the spinner gets smaller. The defaults baked into each SVG are the largest
# tier, because an <img> cannot receive a custom property at all.
TIERS = [
    (24, dict(F=".34", T=".42", H="2.6", R=".55")),
    (32, dict(F=".30", T=".38", H="2.1", R=".48")),
    (48, dict(F=".26", T=".32", H="1.6", R=".42")),
    (64, dict(F=".23", T=".29", H="1.35", R=".38")),
    (10 ** 6, dict(F=".20", T=".26", H="1.1", R=".34")),
]


def tier(px):
    """Faint-element values for a spinner drawn at `px`."""
    for limit, values in TIERS:
        if px <= limit:
            return values
    return TIERS[-1][1]


BASE = TIERS[-1][1]  # what gets baked into the standalone SVGs
F, T, H, R = BASE["F"], BASE["T"], BASE["H"], BASE["R"]

REDUCED = """@media (prefers-reduced-motion:reduce){
%s{animation:rm 1.8s ease-in-out infinite!important;transform:none!important}
@keyframes rm{0%%,100%%{opacity:.3}50%%{opacity:1}}}"""


# ---------------------------------------------------------------- bezier ----
def bez(p1, p2, x, it=24):
    """y of cubic-bezier(p1x,p1y,p2x,p2y) at time x - Newton on x, then eval y."""
    p1x, p1y = p1
    p2x, p2y = p2
    def cx(t): return 3*(1-t)**2*t*p1x + 3*(1-t)*t*t*p2x + t**3
    def cy(t): return 3*(1-t)**2*t*p1y + 3*(1-t)*t*t*p2y + t**3
    lo, hi = 0.0, 1.0
    for _ in range(it):
        mid = (lo+hi)/2
        if cx(mid) < x: lo = mid
        else: hi = mid
    return cy((lo+hi)/2)


# ------------------------------------------------------------- 01  FILL -----
def fill():
    wave = ("M-50 0c6.25-4.4 18.75-4.4 25 0s18.75 4.4 25 0 18.75-4.4 25 0 "
            "18.75 4.4 25 0 18.75-4.4 25 0 18.75 4.4 25 0 18.75-4.4 25 0 "
            "18.75 4.4 25 0 18.75-4.4 25 0 18.75 4.4 25 0 18.75-4.4 25 0 "
            "18.75 4.4 25 0")
    mark = 'transform="translate(14.8 16.9) scale(.72)"'
    css = f"""{ROOTCSS}
svg{{--cycle:2.8s;overflow:visible}}
.shell{{fill:currentColor;opacity:var(--gl-faint,{F})}}
.rim{{fill:none;stroke:currentColor;stroke-width:var(--gl-hair,{H})}}
.liq{{fill:currentColor}}
.lock{{fill:currentColor}}
.ring{{fill:none;stroke:currentColor;stroke-width:2.2;transform-origin:50px 50px}}
.level{{animation:level var(--cycle) infinite}}
.surf{{animation:surf 1.9s linear infinite}}
.slosh{{transform-origin:50px 50px;animation:slosh var(--cycle) ease-in-out infinite}}
.lockg{{opacity:0;transform-origin:50px 56.5px;animation:lock var(--cycle) infinite}}
.flare{{animation:flare var(--cycle) infinite}}
.ring{{animation:ring var(--cycle) infinite}}
@keyframes level{{
0%{{transform:translateY(85px);animation-timing-function:cubic-bezier(.4,0,.7,.5)}}
74%{{transform:translateY(14px);animation-timing-function:linear}}
88%{{transform:translateY(14px);animation-timing-function:cubic-bezier(.88,0,1,.52)}}
96%,100%{{transform:translateY(85px)}}}}
@keyframes surf{{to{{transform:translateX(50px)}}}}
@keyframes slosh{{0%,100%{{transform:rotate(1.4deg)}}30%{{transform:rotate(-1.5deg)}}
62%{{transform:rotate(.6deg)}}82%{{transform:rotate(-.5deg)}}
92%{{transform:rotate(-4.6deg)}}97%{{transform:rotate(1.4deg)}}}}
@keyframes lock{{
0%{{opacity:0;transform:scale(.45);animation-timing-function:linear}}
72%{{opacity:0;transform:scale(.45);animation-timing-function:cubic-bezier(.2,1.5,.4,1)}}
78%{{opacity:1;transform:scale(1.18);animation-timing-function:cubic-bezier(.4,0,.2,1)}}
83%,93%{{opacity:1;transform:scale(1)}}
98%{{opacity:0;transform:scale(1)}}100%{{opacity:0;transform:scale(.45)}}}}
@keyframes flare{{0%,73%{{opacity:var(--gl-rim,{R})}}78%{{opacity:1}}
92%,100%{{opacity:var(--gl-rim,{R})}}}}
@keyframes ring{{0%,76%{{transform:scale(.4);opacity:0}}
80%{{transform:scale(.48);opacity:.9;animation-timing-function:cubic-bezier(.2,.6,.3,1)}}
94%,100%{{transform:scale(1.08);opacity:0}}}}
{REDUCED % '.level,.surf,.slosh,.lockg,.flare,.ring'}"""
    # the meniscus is a hole punched through the liquid, not a painted line, so
    # it reads on any background colour
    men = (f'<mask id="men" maskUnits="userSpaceOnUse" x="0" y="0" width="100" height="100">'
           f'<rect width="100" height="100" fill="#fff"/>'
           f'<g class="slosh"><g class="level"><g class="surf">'
           f'<path d="{wave}" fill="none" stroke="#000" stroke-width="1.6"/>'
           f'</g></g></g></mask>')
    return HEAD.format(title="Fill - GenLayer spinner") + f"""<style>{css}</style>
<defs>
<clipPath id="vessel" clipPathUnits="userSpaceOnUse">
<path {mark} d="{BL}"/><path {mark} d="{BR}"/>
</clipPath>
{men}
</defs>
<g class="shell"><path {mark} d="{BL}"/><path {mark} d="{BR}"/><path {mark} d="{CO}"/></g>
<g clip-path="url(#vessel)" mask="url(#men)"><g class="slosh"><g class="level"><g class="surf">
<path class="liq" d="{wave}V160H-50Z"/>
</g></g></g></g>
<g class="lockg"><path class="lock" {mark} d="{CO}"/></g>
<circle class="ring" cx="50" cy="50" r="44"/>
<g class="flare"><g class="rim"><path {mark} d="{BL}"/><path {mark} d="{BR}"/></g></g>
</svg>
"""


# ------------------------------------------------------------- 02  FLIP -----
def flip():
    """scaleX = |cos(eased angle)|, sampled every 4% of the loop."""
    steps, sx, eo = 25, [], []
    for i in range(steps + 1):
        t = i / steps
        ang = math.pi * bez((.68, 0), (.32, 1), t)      # 0 -> 180deg, eased
        c = abs(math.cos(ang))
        sx.append((t, max(c, .02)))
        # the edge only exists while the mark is too thin to be a mark
        eo.append((t, round(max(0.0, min(1.0, (.22 - c) / .22)) * .5, 3)))

    def kf(rows, fmt):
        return "".join(f"{t*100:.0f}%{{{fmt(v)}}}" for t, v in rows)

    css = f"""{ROOTCSS}
svg{{--cycle:1.1s;overflow:visible}}
.ink{{fill:currentColor}}
.edge{{fill:currentColor;opacity:0;animation:edge var(--cycle) infinite}}
.ground{{fill:currentColor;opacity:.16;transform-origin:50px 86px;
animation:ground var(--cycle) infinite}}
.hop{{animation:hop var(--cycle) infinite}}
.flip{{animation:flip var(--cycle) linear infinite}}
@keyframes flip{{{kf(sx, lambda v: f"transform:scaleX({v:.3f})")}}}
@keyframes edge{{{kf(eo, lambda v: f"opacity:{v}")}}}
@keyframes hop{{
0%{{transform:translateY(0) scale(1.14,.86);animation-timing-function:cubic-bezier(.12,.8,.4,1)}}
9%{{transform:translateY(-5px) scale(.93,1.09);animation-timing-function:cubic-bezier(.25,.6,.4,1)}}
46%{{transform:translateY(-19px) scale(1,1);animation-timing-function:cubic-bezier(.55,0,.85,.42)}}
91%{{transform:translateY(-4px) scale(.94,1.08);animation-timing-function:cubic-bezier(.5,0,.92,.5)}}
100%{{transform:translateY(0) scale(1.14,.86)}}}}
@keyframes ground{{
0%{{transform:scaleX(1.3);opacity:.46;animation-timing-function:cubic-bezier(.2,.7,.4,1)}}
16%,88%{{transform:scaleX(1);opacity:.14;animation-timing-function:cubic-bezier(.5,0,.9,.5)}}
100%{{transform:scaleX(1.3);opacity:.46}}}}
{REDUCED % '.hop,.flip,.edge,.ground'}"""
    return HEAD.format(title="Flip - GenLayer spinner") + f"""<style>{css}</style>
<rect class="ground" x="30" y="85.4" width="40" height="1.2"/>
<g transform="translate(50 86)"><g class="hop">
<g class="flip"><g transform="scale(.631) translate(-48.88 -91.93)">
<path class="ink" d="{BL}"/><path class="ink" d="{BR}"/><path class="ink" d="{CO}"/>
</g></g>
<path class="edge" d="M-1.2 0-.7-58 .7-58 1.2 0Z"/>
</g></g>
</svg>
"""


# ------------------------------------------------------------- 03  RING -----
def ring():
    C = 257.61  # 2 * pi * 41
    css = f"""{ROOTCSS}
svg{{--cycle:2.2s;overflow:visible}}
.ink{{fill:currentColor}}
.track{{fill:none;stroke:currentColor;stroke-width:9;opacity:var(--gl-track,{T})}}
.arc{{fill:none;stroke:currentColor;stroke-width:9;
stroke-dasharray:{C};stroke-dashoffset:{C};animation:arc var(--cycle) infinite}}
.spin{{transform-origin:50px 50px;animation:spin calc(var(--cycle)*4) linear infinite}}
.mark{{animation:mark var(--cycle) infinite}}
@keyframes arc{{
0%{{stroke-dashoffset:{C};animation-timing-function:cubic-bezier(.42,0,.16,1)}}
50%,60%{{stroke-dashoffset:0;animation-timing-function:cubic-bezier(.42,0,.16,1)}}
100%{{stroke-dashoffset:-{C}}}}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
@keyframes mark{{
0%,44%{{transform:scale(.93);opacity:.45;animation-timing-function:cubic-bezier(.18,1.8,.4,1)}}
54%{{transform:scale(1.1);opacity:1;animation-timing-function:cubic-bezier(.4,0,.2,1)}}
62%,86%{{transform:scale(1);opacity:1}}
100%{{transform:scale(.93);opacity:.45}}}}
{REDUCED % '.arc,.spin,.mark'}"""
    return HEAD.format(title="Ring - GenLayer spinner") + f"""<style>{css}</style>
<defs><mask id="ticks" maskUnits="userSpaceOnUse" x="0" y="0" width="100" height="100">
<circle cx="50" cy="50" r="41" fill="none" stroke="#fff" stroke-width="9"
stroke-dasharray="4.4 6.334"/></mask></defs>
<g class="spin"><g mask="url(#ticks)">
<circle class="track" cx="50" cy="50" r="41"/>
<circle class="arc" cx="50" cy="50" r="41" transform="rotate(-90 50 50)"/>
</g></g>
<g transform="translate(50 50) scale(.33)"><g class="mark">
<g transform="translate(-48.88 -45.965)">
<path class="ink" d="{BL}"/><path class="ink" d="{BR}"/><path class="ink" d="{CO}"/>
</g></g></g>
</svg>
"""


# --------------------------------------------------------- 04  REGISTER -----
def register():
    css = f"""{ROOTCSS}
svg{{--cycle:1.7s;overflow:visible}}
.ink{{fill:currentColor}}
.l{{animation:l var(--cycle) infinite}}
.r{{animation:r var(--cycle) infinite}}
.core{{animation:core var(--cycle) infinite}}
@keyframes l{{
0%{{transform:translate(0,0) rotate(0deg);animation-timing-function:cubic-bezier(.32,0,.5,1)}}
28%{{transform:translate(-3.4px,-4.2px) rotate(-2.6deg);animation-timing-function:ease-in-out}}
42%{{transform:translate(-2.4px,-5.1px) rotate(-1.7deg);animation-timing-function:ease-in-out}}
56%{{transform:translate(-4.1px,-3.6px) rotate(-3deg);animation-timing-function:ease-in-out}}
66%{{transform:translate(-3.2px,-4.6px) rotate(-2.2deg);animation-timing-function:cubic-bezier(.85,0,.08,1)}}
76%{{transform:translate(.8px,.9px) rotate(.6deg);animation-timing-function:cubic-bezier(.3,1.5,.5,1)}}
84%,100%{{transform:translate(0,0) rotate(0deg)}}}}
@keyframes r{{
0%{{transform:translate(0,0) rotate(0deg);animation-timing-function:cubic-bezier(.32,0,.5,1)}}
28%{{transform:translate(3.4px,4.2px) rotate(2.6deg);animation-timing-function:ease-in-out}}
42%{{transform:translate(2.4px,5.1px) rotate(1.7deg);animation-timing-function:ease-in-out}}
56%{{transform:translate(4.1px,3.6px) rotate(3deg);animation-timing-function:ease-in-out}}
66%{{transform:translate(3.2px,4.6px) rotate(2.2deg);animation-timing-function:cubic-bezier(.85,0,.08,1)}}
76%{{transform:translate(-.8px,-.9px) rotate(-.6deg);animation-timing-function:cubic-bezier(.3,1.5,.5,1)}}
84%,100%{{transform:translate(0,0) rotate(0deg)}}}}
@keyframes core{{
0%{{opacity:1;transform:scale(1);animation-timing-function:cubic-bezier(.5,0,.9,.4)}}
14%,70%{{opacity:0;transform:scale(.35);animation-timing-function:cubic-bezier(.18,1.8,.4,1)}}
79%{{opacity:1;transform:scale(1.22);animation-timing-function:cubic-bezier(.4,0,.2,1)}}
86%,100%{{opacity:1;transform:scale(1)}}}}
{REDUCED % '.l,.r,.core'}"""
    return HEAD.format(title="Register - GenLayer spinner") + f"""<style>{css}</style>
<g transform="translate(50 50) scale(.78)">
<g class="l"><path class="ink" transform="translate(-48.88 -45.965)" d="{BL}"/></g>
<g class="r"><path class="ink" transform="translate(-48.88 -45.965)" d="{BR}"/></g>
<g transform="translate(0 9.4)"><g class="core">
<path class="ink" transform="translate(-48.88 -55.365)" d="{CO}"/>
</g></g>
</g>
</svg>
"""


for stem, fn in [("01-fill", fill), ("02-flip", flip),
                 ("03-ring", ring), ("04-register", register)]:
    master = fn()
    for suffix, css in [("", ROOTCSS)] + list(LOCKED.items()):
        name = f"{stem}.svg" if not suffix else f"{stem}-{suffix}.svg"
        out = master.replace(ROOTCSS, css)
        assert css in out, name
        (OUT / name).write_text(out, encoding="utf-8")
        print(f"{name:24} {len(out):>6} bytes")
