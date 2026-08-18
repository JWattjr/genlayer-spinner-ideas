"""Build portal-harness.html - the four spinners inside a mock Portal page.

This is a TEST HARNESS, not a deliverable. It exists because every judgement so
far has been a spinner centred on a blank swatch, and the brief is "loading
pages and loading states across the Portal". A spinner reads differently at
28px inside a stat card than it does at 148px on grey.

Tokens sampled from portal.genlayer.foundation on 2026-08-18:
  page #F9FAFB   text #1F2937   card border #E5E7EB   muted #656567
  orange #EE8521  purple #7656D8  dark pill #131214  sidebar active #EEEDFB
  font Switzer (the Portal's own, and already embedded here)
  page wash: purple glow top-left, orange glow top-right

It lives outside submission/ on purpose: the submission stays JavaScript-free.
"""
import base64
import json as J
import pathlib
import re

import build_svgs as S
from build_submission import SPINNERS, dissect

D = pathlib.Path(__file__).parent


def font(name):
    return base64.b64encode((D / "fonts" / name).read_bytes()).decode()


CSS = """
@font-face{font-family:Switzer;src:url(data:font/woff2;base64,{{SW4}}) format("woff2");font-weight:400;font-display:block}
@font-face{font-family:Switzer;src:url(data:font/woff2;base64,{{SW5}}) format("woff2");font-weight:500;font-display:block}
@font-face{font-family:Switzer;src:url(data:font/woff2;base64,{{SW7}}) format("woff2");font-weight:700;font-display:block}

*,*::before,*::after{box-sizing:border-box}
:root{
  --page:#F9FAFB; --ink:#1F2937; --muted:#656567; --faint:#A5A5AA;
  --line:#E5E7EB; --card:#FFFFFF; --orange:#EE8521; --purple:#7656D8;
  --dark:#131214; --active:#EEEDFB;
}
body{margin:0;background:var(--page);color:var(--ink);
  font-family:Switzer,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;
  font-size:14px;line-height:1.5;-webkit-font-smoothing:antialiased}
.app{display:grid;grid-template-columns:228px 1fr;min-height:100vh}

/* ---- sidebar ---- */
.side{background:#fff;border-right:1px solid var(--line);padding:18px 12px;display:flex;
  flex-direction:column;gap:2px}
.side .grp{font-size:11px;color:var(--faint);padding:16px 10px 6px;letter-spacing:.01em}
.side a{display:flex;align-items:center;gap:10px;padding:8px 10px;border-radius:8px;
  color:#111;text-decoration:none;font-size:14px}
.side a.on{background:var(--active);font-weight:500}
.side a:hover:not(.on){background:#F4F4F6}
.side .ico{width:15px;height:15px;opacity:.75;flex:0 0 auto}
.side .foot{margin-top:auto;border-top:1px solid var(--line);padding-top:10px}

/* ---- top bar ---- */
.top{display:flex;align-items:center;gap:10px;padding:12px 20px;background:#fff;
  border-bottom:1px solid var(--line);position:sticky;top:0;z-index:5}
.brand{display:flex;align-items:center;gap:8px;font-weight:700;font-size:17px;
  letter-spacing:-.02em;margin-right:8px}
.brand svg{width:19px;height:19px}
.stat{display:flex;align-items:center;gap:5px;font-size:12px;color:var(--muted);
  font-variant-numeric:tabular-nums}
.pill{border:1px solid var(--line);border-radius:999px;padding:7px 13px;font-size:13px;
  background:#fff;color:#111;white-space:nowrap}
.search{flex:1;max-width:210px;border:1px solid var(--line);border-radius:999px;
  padding:7px 13px;font-size:13px;color:var(--faint);background:#fff}
.btn{border:0;border-radius:999px;padding:9px 16px;font-size:13px;font-weight:500;
  font-family:inherit;cursor:pointer;display:inline-flex;align-items:center;gap:8px;
  white-space:nowrap}
.btn.purple{background:var(--purple);color:#fff}
.btn.dark{background:var(--dark);color:#fff}
.btn.orange{background:var(--orange);color:#fff;border-radius:12px;padding:11px 18px;
  font-weight:600}
.btn[aria-busy=true]{opacity:.92;cursor:progress}

/* ---- page ---- */
.page{padding:22px 26px 60px;min-height:520px;
  background:
    linear-gradient(rgba(248,249,252,.72) 0%,#fff 416px),
    radial-gradient(circle at 12% 0,rgba(127,82,225,.08),rgba(0,0,0,0) 416px),
    radial-gradient(circle at 88% 8%,rgba(238,133,33,.055),rgba(0,0,0,0) 384px)}
.back{color:var(--muted);font-size:13px;margin-bottom:14px}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:22px}
.card+.card{margin-top:16px}
.chip{display:inline-block;border-radius:999px;padding:4px 11px;font-size:12px;font-weight:500}
.chip.o{background:#FDF0E3;color:#B4620E}
.chip.g{background:#fff;border:1px solid var(--line);color:#111}
.tile{width:36px;height:36px;border-radius:10px;background:var(--orange);color:#fff;
  display:grid;place-items:center;font-size:15px;font-weight:700}
h1{font-size:34px;letter-spacing:-.03em;margin:16px 0 0;font-weight:700}
h2{font-size:19px;letter-spacing:-.02em;margin:0 0 4px;font-weight:700}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:20px}
.kpi{border:1px solid var(--line);border-radius:12px;padding:15px 16px;min-height:88px;
  display:flex;flex-direction:column;justify-content:space-between}
.kpi .k{font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted)}
.kpi .v{font-size:23px;font-weight:700;letter-spacing:-.02em}
.cols{display:grid;grid-template-columns:1fr 300px;gap:16px;margin-top:16px;align-items:start}
.meta{display:flex;justify-content:space-between;padding:9px 0;border-bottom:1px solid #F1F1F4;
  font-size:13px}
.meta:last-child{border-bottom:0}
.meta .k{color:var(--muted);font-size:11px;letter-spacing:.06em;text-transform:uppercase}
.meta .v{font-weight:500}
p.body{color:#3B3B44;margin:10px 0 0;max-width:66ch}
.empty{border:1px dashed var(--line);border-radius:12px;padding:34px;text-align:center;
  color:var(--muted);margin-top:14px}
.row{display:flex;align-items:center;gap:12px;padding:12px 2px;border-bottom:1px solid #F1F1F4}
.row .av{width:28px;height:28px;border-radius:999px;background:#EFEFF2;flex:0 0 auto}
.row .nm{font-weight:500;font-size:13px}
.row .sb{color:var(--faint);font-size:12px}

/* ---- the harness chrome itself ---- */
.bar{position:fixed;left:0;right:0;bottom:0;z-index:20;background:#131214;color:#fff;
  display:flex;flex-wrap:wrap;align-items:center;gap:8px;padding:10px 16px;
  font-size:12px;box-shadow:0 -6px 24px rgba(0,0,0,.18)}
.bar .lab{color:#8A8A93;letter-spacing:.14em;text-transform:uppercase;font-size:10px;
  margin-right:2px}
.bar button{font:inherit;font-size:11.5px;letter-spacing:.06em;text-transform:uppercase;
  background:transparent;color:#C9C9D2;border:1px solid #35353F;border-radius:6px;
  padding:6px 11px;cursor:pointer}
.bar button[aria-pressed=true]{background:#fff;color:#131214;border-color:#fff;font-weight:600}
.bar .sp{flex:1}
.note{position:fixed;top:0;left:0;right:0;z-index:21;background:#FEF6E7;color:#7A4B08;
  border-bottom:1px solid #F3D9AE;padding:6px 16px;font-size:11.5px;text-align:center}
body{padding-top:27px;padding-bottom:52px}

/* ---- loading states ---- */
.route{min-height:460px;display:grid;place-items:center}
.route .inner{display:flex;flex-direction:column;align-items:center;gap:16px}
.route .cap{color:var(--muted);font-size:13px}
.hide{display:none!important}
.kpi.loading .v{display:none}
.kpi .load{display:none;align-items:center;justify-content:flex-start}
.kpi.loading .load{display:flex}
.inline{display:inline-flex;align-items:center;gap:9px;color:var(--muted);font-size:13px}

.gl-spinner{--speed:1;--cycle:calc(var(--base)*var(--speed));display:grid;place-items:center;
  flex:0 0 auto}
.gl-spinner svg{display:block;width:100%;height:100%;overflow:visible}
.sr-only{position:absolute;width:1px;height:1px;margin:-1px;overflow:hidden;
  clip:rect(0,0,0,0);clip-path:inset(50%);white-space:nowrap}
"""

MARK = ('<svg viewBox="0 0 97.76 91.93" aria-hidden="true"><g fill="currentColor">'
        '<path d="M44.26 32.35 27.72 67.12 43.29 74.9 0 91.93 44.26 0Z"/>'
        '<path d="M53.5 32.35 70.04 67.12 54.47 74.9 97.76 91.93 53.5 0Z"/>'
        '<path d="M48.64 43.78 58.33 62.94 48.64 67.69 39.47 62.92Z"/></g></svg>')

NAV = [("Overview", True), ("__Contribute", False), ("Builders", False),
       ("Validators", False), ("Community", False), ("Stewards", False),
       ("__Discover", False), ("Genesis", False), ("Ecosystem", False),
       ("Gen TV", False), ("GenNews", False)]


def spinner(size, base=None, cls=""):
    """A slot the JS swaps the active spinner into.

    Slots here use arbitrary pixel sizes rather than the bundles' size classes,
    so the faint-element tier is written straight onto each slot.
    """
    t = S.tier(size)
    return ('<div class="gl-spinner {cls}" data-slot data-size="{n}" role="status" '
            'aria-label="Loading" style="width:{n}px;height:{n}px;'
            '--gl-faint:{F};--gl-track:{T};--gl-hair:{H};--gl-rim:{R}">'
            '<span class="sr-only">Loading</span></div>'
            ).format(n=size, cls=cls, **t)


def build():
    blocks, svgs, defs = [], {}, []
    for spec in SPINNERS:
        base, css, svg = dissect(spec["fn"](), spec["key"])
        blocks.append(css)
        for block in re.findall(r"<defs>.*?</defs>", svg, re.S):
            defs.append(re.sub(r"</?defs>", "", block).strip())
            svg = svg.replace(block, "")
        svgs[spec["key"]] = dict(svg=svg, base=base, title=spec["title"])

    nav = []
    for label, on in NAV:
        if label.startswith("__"):
            nav.append('<div class="grp">%s</div>' % label[2:])
        else:
            nav.append('<a href="#" class="%s"%s><span class="ico"></span>%s</a>'
                       % ("on" if on else "", ' aria-current="page"' if on else "", label))

    kpis = []
    for k, v in [("Unique users", "0"), ("Contributions", "0"),
                 ("Points earned", "0"), ("Capacity", "Unlimited")]:
        kpis.append('<div class="kpi loading"><div class="k">%s</div>'
                    '<div class="v">%s</div><div class="load">%s</div></div>'
                    % (k, v, spinner(28)))

    rows = "".join(
        '<div class="row"><div class="av"></div><div><div class="nm">%s</div>'
        '<div class="sb">%s</div></div></div>' % (n, s)
        # placeholder handles - never real people's names in a mock
        for n, s in [("participant_01", "Submitted 2 hours ago"),
                     ("participant_02", "Submitted 5 hours ago"),
                     ("participant_03", "Submitted yesterday")])

    doc = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Spinner harness - mock Portal</title>
<style>%(css)s

%(spinners)s
</style>
</head>
<body>
<div class="note">Mock GenLayer Portal &mdash; a local test harness for judging spinner
placement. Not affiliated with or served by GenLayer.</div>
<svg width="0" height="0" aria-hidden="true" style="position:absolute">%(defs)s</svg>

<div class="app">
  <aside class="side">%(nav)s
    <div class="foot"><a href="#"><span class="ico"></span>My Submissions</a></div>
  </aside>
  <div>
    <header class="top">
      <span class="brand">%(mark)s GenLayer Portal</span>
      <span class="stat">84.5K</span><span class="stat">94.2K</span>
      <span class="stat">13.3K</span><span class="stat">15.6K</span>
      <span class="pill">What's New</span>
      <span class="search">Search Participants</span>
      <span style="flex:1"></span>
      <button class="btn purple">Submit a contribution +</button>
      <button class="btn dark">Account</button>
    </header>

    <div class="page">
      <div id="route" class="route hide">
        <div class="inner">%(route)s<div class="cap">Loading mission</div></div>
      </div>

      <div id="content">
        <div class="back">&lsaquo; Back</div>
        <div class="card">
          <div style="display:flex;align-items:center;gap:10px">
            <span class="tile">&gt;_</span>
            <span class="chip o">Mission</span><span class="chip g">Projects</span>
            <span style="flex:1"></span>
            <button class="btn orange" id="submitBtn">Submit to mission &rarr;</button>
          </div>
          <h1>Design the GenLayer Spinner</h1>
          <div class="stats">%(kpis)s</div>
        </div>

        <div class="cols">
          <div class="card">
            <h2>Details</h2>
            <p class="body">The Portal needs a loading spinner, and we want it to come
            from the community. Think of it as the small piece of motion everyone will
            see hundreds of times: it has to be clean, smooth, and unmistakably GenLayer.</p>
            <div id="rowsWrap">
              <div id="rowsLoading" style="padding:26px 0"><span class="inline">%(inline)s
                Loading contributions</span></div>
              <div id="rows" class="hide">%(rows)s</div>
            </div>
          </div>
          <div class="card">
            <h2>Mission Info</h2>
            <div class="meta"><span class="k">Status</span><span class="v">Active</span></div>
            <div class="meta"><span class="k">Start</span><span class="v">Aug 14, 2026</span></div>
            <div class="meta"><span class="k">End</span><span class="v">Aug 21, 2026</span></div>
            <div class="meta"><span class="k">Submissions</span><span class="v">151</span></div>
          </div>
        </div>

        <div class="card">
          <h2>Mission Contributions</h2>
          <div class="empty" id="panel">%(panel)s
            <div style="margin-top:12px">Loading accepted contributions</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</div>

<div class="bar">
  <span class="lab">Spinner</span>
  <span id="pick"></span>
  <span class="lab" style="margin-left:10px">Size in situ</span>
  <span style="color:#8A8A93">route 64 &middot; panel 40 &middot; card 28 &middot; button 18 &middot; inline 16</span>
  <span class="sp"></span>
  <button id="replay">Replay route load</button>
  <button id="busy">Toggle button busy</button>
</div>

<script>
var SPINNERS = %(json)s;
var active = "fill";

function paint(){
  var d = SPINNERS[active];
  document.querySelectorAll("[data-slot]").forEach(function(slot){
    slot.style.setProperty("--base", d.base + "s");
    slot.innerHTML = d.svg + '<span class="sr-only">Loading</span>';
  });
}
var pick = document.getElementById("pick");
Object.keys(SPINNERS).forEach(function(key){
  var b = document.createElement("button");
  b.textContent = SPINNERS[key].title;
  b.setAttribute("aria-pressed", key === active);
  b.onclick = function(){
    active = key;
    pick.querySelectorAll("button").forEach(function(o){
      o.setAttribute("aria-pressed", o === b); });
    paint();
  };
  pick.appendChild(b);
});

var route = document.getElementById("route"), content = document.getElementById("content");
function replay(){
  route.classList.remove("hide"); content.classList.add("hide");
  document.getElementById("rows").classList.add("hide");
  document.getElementById("rowsLoading").classList.remove("hide");
  document.querySelectorAll(".kpi").forEach(function(k){ k.classList.add("loading"); });
  setTimeout(function(){
    route.classList.add("hide"); content.classList.remove("hide");
  }, 2200);
  setTimeout(function(){
    document.querySelectorAll(".kpi").forEach(function(k){ k.classList.remove("loading"); });
  }, 4200);
  setTimeout(function(){
    document.getElementById("rowsLoading").classList.add("hide");
    document.getElementById("rows").classList.remove("hide");
  }, 5400);
}
document.getElementById("replay").onclick = replay;

var btn = document.getElementById("submitBtn"), busy = false;
var label = btn.innerHTML;
document.getElementById("busy").onclick = function(){
  busy = !busy;
  btn.setAttribute("aria-busy", busy);
  btn.innerHTML = busy
    ? '<span class="gl-spinner" data-slot style="width:18px;height:18px"></span> Submitting'
    : label;
  paint();
};

paint();
replay();
</script>
</body>
</html>
"""
    return doc % dict(
        css=(CSS.replace("{{SW4}}", font("switzer-400.woff2"))
                .replace("{{SW5}}", font("switzer-500.woff2"))
                .replace("{{SW7}}", font("switzer-700.woff2"))),
        spinners="\n\n".join(blocks), defs="".join(defs), nav="".join(nav),
        mark=MARK, kpis="".join(kpis), rows=rows,
        route=spinner(64), inline=spinner(16), panel=spinner(40),
        json=J.dumps(svgs))


if __name__ == "__main__":
    out = D / "portal-harness.html"
    out.write_text(build(), encoding="utf-8")
    print("%s  %d bytes" % (out.name, out.stat().st_size))
