"""Write index.html for the GitHub page from the files in media/ and verification/.

    python scripts/build_page.py        (run from the repository root)
"""
import csv, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

RULES = [
    ("R1", "Order of events: advance, inflate, hold, deflate, withdraw.", "pass", 95),
    ("R2", "The stent stays crimped until inflation, only ever widens, and stays open.", "pass", 79),
    ("R3", "The two end rings open before the middle rings.", "pass", 99),
    ("R4", "Crowns flatten and the stent shortens as it opens. The wire does not stretch.", "pass", 97),
    ("R5a", "Under the stent, the balloon stays inside the struts.", "pass", 85),
    ("R5b", "Nothing is larger than the lumen or pokes through the wall.", "pass", 98),
    ("R5c", "The opened stent sits against the wall with no gap.", "pass", 81),
    ("R6", "The deployed stent does not slide when the catheter is pulled out.", "pass", 99),
    ("R7", "The catheter is withdrawn the way it came.", "pass", 97),
    ("R8", "The deployed stent lies across the side-branch opening.", "pass*", 54),
]

PHASES = [("Advance", 0, 36), ("Wait", 36, 48), ("Inflate", 48, 132), ("Hold", 132, 156), ("Deflate", 156, 180), ("Withdraw", 180, 240)]

CHAPTERS = [("stills", "Stills"), ("gray", "Gray build"), ("materials", "Materials"), ("photoreal", "Photoreal"),
            ("motion", "Motion"), ("checks", "Checks"), ("files", "Files")]

FLY_KEYS = (1, 41, 81, 121, 161, 201, 241, 281, 289)


def phase(frame):
    return next(name for name, a, b in PHASES if frame <= b)


def chapter(i, kicker, thin, heavy, lede):
    slug, _ = CHAPTERS[i]
    return f'''<header class="chead">
<div class="num" aria-hidden="true">{i + 1:02d}</div>
<div>
<p class="kick"><span>{i + 1:02d}</span><i></i>{kicker}</p>
<h2 id="{slug}-h"><span class="ln"><span class="thin">{thin}</span></span><span class="ln"><span>{heavy}</span></span></h2>
<p class="lede rv">{lede}</p>
</div>
</header>'''


def compare(a, b, la, lb, caption, cls=""):
    return f'''<figure class="rv {cls}">
<div class="cmp" style="--x:50%">
<img loading="lazy" src="media/stages/{b}.jpg" alt="{lb}: {caption}">
<img loading="lazy" class="top" src="media/stages/{a}.jpg" alt="{la}: {caption}">
<span class="tl">{la}</span><span class="tr">{lb}</span><span class="bar" aria-hidden="true"></span>
<input type="range" min="0" max="100" value="50" aria-label="Compare {la} and {lb}">
</div>
<figcaption>{caption}</figcaption></figure>'''


def video(name, caption):
    return f'''<figure class="rv"><video controls preload="metadata" playsinline src="media/{name}"></video>
<figcaption>{caption} <a href="media/{name}">{name}</a></figcaption></figure>'''


def strip(folder, label):
    out = []
    for p in sorted((ROOT / "media" / folder).glob("*.png")):
        frame = int(p.stem.split("_")[1])
        out.append(f'<a href="media/{folder}/{p.name}"><img loading="lazy" src="media/thumbs/{p.stem}.jpg" alt="{label} frame {frame}"><span>{frame:03d}</span></a>')
    return '<div class="strip">' + "\n".join(out) + "</div>"


def sheets(folder):
    out = []
    for p in sorted((ROOT / "verification" / folder).glob("*.jpg")):
        out.append(f'<a href="verification/{folder}/{p.name}"><img loading="lazy" src="verification/{folder}/{p.name}" alt="{p.stem}"><span>{p.stem}</span></a>')
    return '<div class="strip wide">' + "\n".join(out) + "</div>"


def files(folder, pattern):
    return ", ".join(f'<a href="{folder}/{p.name}">{p.name}</a>' for p in sorted((ROOT / folder).glob(pattern)))


with open(ROOT / "verification/round2/deploy_check.csv") as f:
    log = {int(r["frame"]): r for r in csv.DictReader(f)}
frames = [{"f": n, "t": float(log[n]["seconds"]), "ph": phase(n), "end": float(log[n]["ring0_outer_diameter_mm"]),
           "mid": float(log[n]["ring3_outer_diameter_mm"]), "len": float(log[n]["stent_length_mm"])} for n in range(0, 241, 12)]

rules = "\n".join(
    f'<tr class="{"star" if "*" in v else ""}"><td class="id">{r}</td><td>{text}</td><td class="v">{v}</td>'
    f'<td class="conf"><span class="meter"><i style="--w:{conf}%"></i></span><b>{conf}%{" fail" if "*" in v else ""}</b></td></tr>'
    for r, text, v, conf in RULES)
timeline = "".join(f'<div style="flex:{b - a}"><b>{name}</b><span>{a}&ndash;{b}</span></div>' for name, a, b in PHASES)
marquee = "".join(f"<span>{name}</span><i></i>" for name, _, _ in PHASES)
rail = "\n".join(f'<a href="#{slug}"><span>{i + 1:02d}</span><b>{name}</b></a>' for i, (slug, name) in enumerate(CHAPTERS))
fly_pairs = "\n".join(
    f'<a href="media/keyframes/key_{k:03d}_00001_.png"><img loading="lazy" src="media/stages/fly_blender_{k:03d}.jpg" alt="Blender keyframe {k}">'
    f'<img loading="lazy" src="media/stages/fly_photoreal_{k:03d}.jpg" alt="Photoreal keyframe {k}"><span>{k:03d}</span></a>' for k in FLY_KEYS)

PAGE = r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Stent</title>
<meta name="description" content="How a coronary stent deployment was built: stills, a gray Blender build, materials, a photoreal pass and motion.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Display:wght@200;500;800&family=Instrument+Sans:wght@400;500&family=JetBrains+Mono:wght@400;500&display=swap">
<style>
/* Dark specimen-slide look. Balloon blue is the one accent; red is left to the tissue in the pictures. */
:root {
  --bg: #0a0908; --panel: #12100f; --ink: #efe9e1; --dim: rgba(239,233,225,.64); --faint: rgba(239,233,225,.4);
  --line: rgba(239,233,225,.16); --accent: #8ec5f2; --warn: #f0b46a;
  --display: "Big Shoulders Display", "Arial Narrow", Impact, sans-serif;
  --body: "Instrument Sans", system-ui, sans-serif;
  --mono: "JetBrains Mono", ui-monospace, Menlo, monospace;
  --ease: cubic-bezier(.2,.7,.1,1);
  color-scheme: dark;
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; overflow-x: clip; }
body { margin: 0; background: var(--bg); color: var(--ink); font: 400 17px/1.6 var(--body); overflow-x: clip; -webkit-font-smoothing: antialiased; }
img, video { display: block; max-width: 100%; }
a { color: var(--ink); text-decoration-color: var(--faint); text-underline-offset: 3px; }
a:hover { color: var(--accent); }
:focus-visible { outline: 2px solid var(--accent); outline-offset: 3px; }
p { margin: 0; max-width: 62ch; }
.mono, .kick, .tag, figcaption, .hud, .spec dt, .strip span { font-family: var(--mono); font-size: 11px; letter-spacing: .16em; text-transform: uppercase; }
.wrap { max-width: 1320px; margin: 0 auto; padding-inline: max(16px, 4vw); }

/* top bar */
.bar-top { position: fixed; inset: 0 0 auto; z-index: 20; display: flex; justify-content: space-between; align-items: center; gap: 16px;
  padding: 16px max(16px, 4vw); background: linear-gradient(rgba(10,9,8,.86), rgba(10,9,8,0)); pointer-events: none; }
.bar-top > * { pointer-events: auto; }
.mark { font: 800 22px/1 var(--display); letter-spacing: .14em; text-decoration: none; }
.where { color: var(--dim); text-align: right; }
.where b { color: var(--accent); font-weight: 500; }
.prog { position: fixed; inset: 0 0 auto; z-index: 21; height: 2px; background: var(--accent); transform-origin: 0 50%; transform: scaleX(var(--p, 0)); }

/* hero */
.hero { position: relative; height: 100svh; min-height: 620px; overflow: hidden; background: #000; }
.hero video { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
.hero .breathe { position: absolute; inset: 0; animation: breathe 18s ease-in-out infinite alternate; transform-origin: 30% 50%; }
.hero::after { content: ""; position: absolute; inset: 0; background: linear-gradient(to left, rgba(0,0,0,.78), rgba(0,0,0,.15) 60%), linear-gradient(to top, var(--bg), rgba(0,0,0,0) 34%); }
.hero h1 { position: absolute; z-index: 2; right: max(16px, 4vw); top: 50%; transform: translateY(-54%); margin: 0; text-align: right;
  font: 800 clamp(64px, 12.5vw, 200px)/.86 var(--display); text-transform: uppercase; }
.hero h1 .thin { font-weight: 200; }
.hero h1 .acc { color: var(--accent); }
.ln { display: block; overflow: hidden; padding-bottom: .04em; }
.ln > span { display: block; transform: translateY(105%); }
.hero .ln > span { animation: rise 1.1s var(--ease) both; }
.hero .ln:nth-child(2) > span { animation-delay: .12s; }
.hero .ln:nth-child(3) > span { animation-delay: .24s; }
.corner { position: absolute; z-index: 2; width: 22px; height: 22px; border: 0 solid rgba(239,233,225,.6); pointer-events: none; }
.corner.a { top: 64px; left: 24px; border-top-width: 1px; border-left-width: 1px; }
.corner.b { top: 64px; right: 24px; border-top-width: 1px; border-right-width: 1px; }
.corner.c { bottom: 24px; left: 24px; border-bottom-width: 1px; border-left-width: 1px; }
.corner.d { bottom: 24px; right: 24px; border-bottom-width: 1px; border-right-width: 1px; }
.hero .foot { position: absolute; z-index: 2; left: max(16px, 4vw); right: max(16px, 4vw); bottom: 44px; display: flex; justify-content: space-between; align-items: flex-end; gap: 12px 24px; flex-wrap: wrap; color: rgba(239,233,225,.86); }
.rec { display: inline-block; width: 7px; height: 7px; margin-right: 12px; border-radius: 50%; background: var(--accent); animation: blink 2.4s ease-in-out infinite; }
.cue { position: absolute; z-index: 2; left: max(16px, 4vw); top: 42%; writing-mode: vertical-rl; color: var(--dim); text-decoration: none; }
.cue::after { content: ""; display: inline-block; width: 1px; height: 64px; margin-top: 14px; background: var(--ink); transform-origin: 50% 0; animation: drip 2.2s var(--ease) infinite; }
@media (max-width: 700px) { .cue { display: none; } }

/* intro */
.intro { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 320px), 1fr)); gap: 56px; padding-block: 104px 40px; }
.intro .big { font-size: clamp(21px, 2.2vw, 28px); line-height: 1.4; max-width: 30ch; }
.intro .note { margin-top: 20px; color: var(--dim); font-size: 15px; }
.stats { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 24px; align-self: end; }
.stats b { display: block; font: 500 clamp(56px, 7vw, 96px)/.9 var(--display); }
.stats span { display: block; margin-top: 10px; color: var(--dim); }

/* chapter rail */
.rail { position: fixed; z-index: 15; left: 18px; top: 50%; transform: translateY(-50%); display: none; flex-direction: column; gap: 14px; opacity: 0; transition: opacity .5s; }
.rail.show { opacity: 1; }
.rail a { display: flex; align-items: center; gap: 10px; color: var(--faint); text-decoration: none; font: 400 11px/1 var(--mono); letter-spacing: .16em; text-transform: uppercase; }
.rail a::before { content: ""; width: 14px; height: 1px; background: currentColor; transition: width .5s var(--ease); }
.rail b { font-weight: 400; opacity: 0; transform: translateX(-6px); transition: .4s var(--ease); }
.rail a:hover b { opacity: 1; transform: none; }
.rail a.on { color: var(--accent); }
.rail a.on::before { width: 34px; }
@media (min-width: 1560px) { .rail { display: flex; } }

/* chapters */
section.ch { position: relative; padding-block: 120px 40px; }
.chead { display: grid; grid-template-columns: auto minmax(0, 1fr); gap: clamp(20px, 4vw, 64px); align-items: end; margin-bottom: 56px; }
.num { font: 800 clamp(110px, 19vw, 300px)/.74 var(--display); color: transparent; -webkit-text-stroke: 1px var(--accent); transform: translateY(calc(var(--s, 0) * -46px)); user-select: none; }
.kick { display: flex; align-items: center; gap: 14px; color: var(--dim); margin-bottom: 18px; }
.kick span { color: var(--accent); }
.kick i { width: 32px; height: 1px; background: var(--ink); }
h2 { margin: 0; font: 800 clamp(48px, 8.4vw, 132px)/.88 var(--display); text-transform: uppercase; }
h2 .thin { font-weight: 200; }
.in .ln > span { transform: none; transition: transform 1s var(--ease); }
.in .ln:nth-child(2) > span { transition-delay: .1s; }
.lede { margin-top: 26px; font-size: clamp(17px, 1.5vw, 20px); max-width: 56ch; }
@media (max-width: 700px) { .chead { grid-template-columns: minmax(0, 1fr); } .num { font-size: 120px; } }
h3 { margin: 72px 0 18px; font: 500 clamp(28px, 3.2vw, 44px)/1 var(--display); text-transform: uppercase; letter-spacing: .02em; }
.rv { opacity: 0; transform: translateY(22px); transition: opacity .8s ease, transform .9s var(--ease); }
.rv.in { opacity: 1; transform: none; }
.dim { color: var(--dim); }
.grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 320px), 1fr)); gap: 28px; }
.grid.two { grid-template-columns: repeat(auto-fit, minmax(min(100%, 440px), 1fr)); }
.split { display: grid; grid-template-columns: minmax(0, 1.55fr) minmax(0, 1fr); gap: clamp(28px, 4vw, 64px); align-items: start; }
@media (max-width: 900px) { .split { grid-template-columns: minmax(0, 1fr); } }
figure { margin: 0; min-width: 0; }
figure img, figure video, .cmp { width: 100%; background: #000; }
figure video { aspect-ratio: 1280 / 704; }
figcaption { margin-top: 12px; color: var(--dim); line-height: 1.7; letter-spacing: .1em; }
.tag { margin-bottom: 10px; color: var(--accent); }
.tag.warn { color: var(--warn); }
.wide { margin-block: 40px; }

/* compare slider */
.cmp { position: relative; aspect-ratio: 16 / 9; overflow: hidden; }
.cmp img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
.cmp .top { clip-path: inset(0 calc(100% - var(--x)) 0 0); }
.cmp .bar { position: absolute; top: 0; bottom: 0; left: var(--x); width: 1px; background: var(--ink); }
.cmp .bar::after { content: "\2194"; position: absolute; top: 50%; left: 50%; width: 38px; height: 38px; margin: -19px; border: 1px solid var(--ink); border-radius: 50%; background: rgba(10,9,8,.7); display: grid; place-items: center; font: 15px var(--mono); }
.cmp .tl, .cmp .tr { position: absolute; top: 14px; font: 500 10px var(--mono); letter-spacing: .18em; text-transform: uppercase; padding: 5px 8px; background: rgba(10,9,8,.72); }
.cmp .tl { left: 14px; } .cmp .tr { right: 14px; color: var(--accent); }
.cmp input { position: absolute; inset: 0; width: 100%; height: 100%; margin: 0; opacity: 0; cursor: ew-resize; }
.cmp:focus-within { outline: 2px solid var(--accent); outline-offset: 3px; }

/* spec list, model rules, material swatches */
.spec { margin: 0; display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); column-gap: 20px; border-top: 1px solid var(--line); }
.spec div { padding: 14px 0; border-bottom: 1px solid var(--line); }
.spec dt { color: var(--dim); }
.spec dd { margin: 4px 0 0; font: 500 34px/1 var(--display); }
.spec dd small { font: 400 12px var(--mono); color: var(--dim); margin-left: 4px; }
.law { list-style: none; margin: 28px 0 0; padding: 0; counter-reset: law; }
.law li { counter-increment: law; display: grid; grid-template-columns: 34px minmax(0, 1fr); padding: 13px 0; border-top: 1px solid var(--line); font-size: 15.5px; }
.law li::before { content: counter(law, decimal-leading-zero); font: 11px/2 var(--mono); color: var(--accent); }
.sw { list-style: none; margin: 0; padding: 0; border-top: 1px solid var(--line); }
.sw li { display: grid; grid-template-columns: 44px minmax(0, 1fr); gap: 16px; align-items: center; padding: 12px 0; border-bottom: 1px solid var(--line); }
.sw i { width: 44px; height: 44px; border-radius: 50%; background: var(--c); box-shadow: inset -8px -10px 16px rgba(0,0,0,.45), inset 5px 6px 10px rgba(255,255,255,.28); }
.sw b { display: block; font: 500 24px/1.05 var(--display); text-transform: uppercase; letter-spacing: .02em; }
.sw span { color: var(--dim); font-size: 14px; }

/* marquee of the six phases */
.mq { overflow: hidden; border-block: 1px solid var(--line); margin-top: 88px; padding-block: 18px; }
.mq div { display: flex; align-items: center; width: max-content; animation: slide 38s linear infinite; }
.mq span { font: 800 clamp(56px, 9vw, 128px)/1 var(--display); text-transform: uppercase; color: transparent; -webkit-text-stroke: 1px var(--faint); padding-inline: .22em; }
.mq i { width: clamp(40px, 6vw, 90px); height: 1px; background: var(--accent); }

/* pass scrubber */
.scrub { border: 1px solid var(--line); background: var(--panel); }
.stage { position: relative; aspect-ratio: 1280 / 704; overflow: hidden; background: #000; }
.stage img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; opacity: 0; transition: opacity .45s ease; }
.stage img.on { opacity: 1; }
.hud { position: absolute; z-index: 2; padding: 6px 9px; background: rgba(10,9,8,.72); line-height: 1.5; }
.hud.f { top: 14px; left: 14px; } .hud.f b { color: var(--accent); font-weight: 500; }
.hud.p { top: 10px; right: 14px; font: 800 clamp(22px, 4vw, 52px)/1 var(--display); letter-spacing: .04em; background: none; text-shadow: 0 2px 18px #000; }
.ctl { display: flex; flex-wrap: wrap; align-items: center; gap: 14px 22px; padding: 16px 18px 6px; }
.seg { display: inline-flex; border: 1px solid var(--line); }
.seg button, .btn { appearance: none; border: 0; background: none; color: var(--dim); cursor: pointer; font: 500 11px/1 var(--mono); letter-spacing: .16em; text-transform: uppercase; padding: 12px 15px; }
.seg button + button { border-left: 1px solid var(--line); }
.seg button[aria-pressed="true"] { background: var(--ink); color: var(--bg); }
.btn { border: 1px solid var(--line); min-width: 96px; color: var(--ink); }
.btn:hover, .seg button:hover { color: var(--accent); }
.seg button[aria-pressed="true"]:hover { color: var(--bg); }
.read { margin-left: auto; color: var(--dim); display: flex; flex-wrap: wrap; gap: 6px 22px; }
.read b { color: var(--ink); font-weight: 500; }
.track { padding: 8px 18px 18px; }
input.t { width: 100%; margin: 0; accent-color: var(--accent); cursor: pointer; }
.phases { display: flex; gap: 2px; margin-top: 8px; }
.phases div { min-width: 0; padding: 8px 6px 2px; border-top: 2px solid var(--line); overflow: hidden; white-space: nowrap; transition: border-color .3s, color .3s; color: var(--faint); }
.phases b { display: block; font: 500 15px/1.1 var(--display); letter-spacing: .06em; text-transform: uppercase; }
.phases span { font: 10px var(--mono); }
.phases .on { border-top-color: var(--accent); color: var(--ink); }
@media (max-width: 640px) { .phases span { display: none; } .phases b { font-size: 10px; letter-spacing: 0; } .phases div { padding-inline: 1px; } .read { margin-left: 0; } }

/* three videos in step */
.tri { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 300px), 1fr)); gap: 1px; background: var(--line); border: 1px solid var(--line); }
.tri figure { background: var(--bg); padding: 14px; }
.tri video { width: 100%; aspect-ratio: 1280 / 704; background: #000; }

/* strips */
.strip { display: flex; gap: 10px; overflow-x: auto; padding-bottom: 12px; scroll-snap-type: x proximity; scrollbar-width: thin; scrollbar-color: var(--faint) transparent; }
.strip a { flex: 0 0 auto; width: 220px; scroll-snap-align: start; text-decoration: none; }
.strip.wide a { width: min(380px, 80vw); }
.strip.pair a { width: 260px; display: grid; gap: 2px; }
.strip img { width: 100%; aspect-ratio: 1280 / 704; object-fit: cover; }
.strip.wide img { aspect-ratio: auto; }
.strip span { display: block; margin-top: 8px; color: var(--dim); }
.strip a:hover span { color: var(--accent); }

/* verdict table */
.scroll { overflow-x: auto; }
table { width: 100%; min-width: 620px; border-collapse: collapse; }
th { text-align: left; font: 400 11px var(--mono); letter-spacing: .16em; text-transform: uppercase; color: var(--dim); padding: 0 12px 12px 0; }
td { padding: 15px 12px 15px 0; border-top: 1px solid var(--line); vertical-align: middle; }
td.id { font: 500 30px/1 var(--display); color: var(--accent); width: 80px; }
td.v { font: 500 11px var(--mono); letter-spacing: .16em; text-transform: uppercase; color: var(--accent); white-space: nowrap; }
td.conf { width: 30%; white-space: nowrap; }
.meter { display: inline-block; vertical-align: middle; width: calc(100% - 84px); height: 2px; background: var(--line); margin-right: 12px; }
.meter i { display: block; height: 100%; width: var(--w); background: var(--accent); transform: scaleX(0); transform-origin: 0 50%; transition: transform 1.2s var(--ease); }
.in .meter i { transform: none; }
td.conf b { font: 500 12px var(--mono); }
tr.star td.v, tr.star td.conf b { color: var(--warn); }
tr.star .meter i { background: var(--warn); }
tr.star td.id { color: var(--warn); }
details { margin-top: 40px; border-top: 1px solid var(--line); padding-top: 18px; }
summary { cursor: pointer; font: 500 22px/1.2 var(--display); text-transform: uppercase; letter-spacing: .04em; }
summary:hover { color: var(--accent); }
.files { font: 13px/2 var(--mono); max-width: none; overflow-wrap: anywhere; color: var(--dim); }
.flist { list-style: none; margin: 0; padding: 0; border-top: 1px solid var(--line); }
.flist li { display: grid; grid-template-columns: minmax(0, 15rem) minmax(0, 1fr); gap: 8px 24px; align-items: baseline; padding: 14px 0; border-bottom: 1px solid var(--line); }
.flist li > a { font: 500 15px/1.6 var(--mono); text-decoration: none; }
.flist li > a::before { content: "\2192\00a0"; color: var(--accent); }
.flist span { color: var(--dim); font-size: 15px; }
@media (max-width: 620px) { .flist li { grid-template-columns: minmax(0, 1fr); } }
footer { margin-top: 120px; border-top: 1px solid var(--line); padding-block: 36px 64px; color: var(--dim); display: flex; flex-wrap: wrap; justify-content: space-between; gap: 16px; }

@keyframes breathe { to { transform: scale(1.06); } }
@keyframes rise { to { transform: none; } }
@keyframes blink { 50% { opacity: .25; } }
@keyframes drip { 0% { transform: scaleY(0); } 60% { transform: scaleY(1); opacity: 1; } 100% { transform: scaleY(1); opacity: 0; } }
@keyframes slide { to { transform: translateX(-50%); } }
@media (prefers-reduced-motion: reduce) {
  html { scroll-behavior: auto; }
  .hero .breathe, .rec, .cue::after, .mq div { animation: none; }
  .ln > span, .rv { transform: none !important; opacity: 1 !important; animation: none !important; transition: none !important; }
  .meter i { transform: none; transition: none; }
  .num { transform: none; }
}
</style>
</head>
<body>
<div class="prog" aria-hidden="true"></div>
<div class="bar-top">
<a class="mark" href="#top">STENT</a>
<span class="mono where" id="where">Coronary bifurcation &middot; <b>build record</b></span>
</div>
<nav class="rail" aria-label="Chapters">
@@RAIL@@
</nav>

<header class="hero" id="top">
<div class="breathe"><video muted loop playsinline preload="metadata" poster="media/stages/stent_photoreal.jpg" src="media/main_fly_00001_.mp4" aria-hidden="true"></video></div>
<span class="corner a"></span><span class="corner b"></span><span class="corner c"></span><span class="corner d"></span>
<h1 aria-label="From gray geometry to motion"><span class="ln"><span class="thin">From gray</span></span><span class="ln"><span>geometry</span></span><span class="ln"><span class="acc">to motion.</span></span></h1>
<a class="cue mono" href="#intro">Scroll</a>
<div class="foot mono">
<div><span class="rec"></span>Specimen: coronary bifurcation &middot; lumen &Oslash; 3.30 mm &middot; stent 7 rings &times; 8 crowns</div>
<div>Blender 5.3 &middot; Flux.2 klein &middot; LTX 2.5 &middot; Haiku + Jev</div>
</div>
</header>

<main>
<div class="wrap intro" id="intro">
<div class="rv">
<p class="big">Every image and clip here comes from one Blender scene: a seven-ring stent laid across a side branch in a 3.3&nbsp;mm coronary artery. The page follows the order of the work, from the first stills to a moving, checked deployment.</p>
<p class="note">This is an illustration of an idealized model. It is not clinical material and makes no claim about any real device.</p>
</div>
<div class="stats rv">
<div><b>241</b><span class="mono">frames of deployment</span></div>
<div><b>21</b><span class="mono">keyframes repainted</span></div>
<div><b>10</b><span class="mono">physical rules checked</span></div>
</div>
</div>

<section class="ch" id="stills" aria-labelledby="stills-h"><div class="wrap">
@@CH0@@
<div class="grid two">
@@CMP_BARE@@
@@CMP_STENT@@
</div>
@@CMP_CUT@@
<p class="dim rv">Full-size files: <a href="media/bare_photoreal_00001_.png">bare artery</a>, <a href="media/stent_photoreal_00001_.png">stented artery</a>, <a href="media/open_artery_hero.png">cutaway</a>.</p>
</div></section>

<section class="ch" id="gray" aria-labelledby="gray-h"><div class="wrap">
@@CH1@@
<div class="split">
<figure class="rv"><video data-auto muted loop playsinline controls preload="metadata" poster="media/passes/gray_0096.jpg" src="media/deploy_gray.mp4"></video>
<figcaption>The deployment with a single gray material on every object, so only the shapes show. 241 frames, 10 s, no sound. <a href="media/deploy_gray.mp4">deploy_gray.mp4</a></figcaption></figure>
<div class="rv">
<dl class="spec">
<div><dt>Rings &times; crowns</dt><dd>7 &times; 8</dd></div>
<div><dt>Strut wire</dt><dd>&Oslash; 0.11<small>mm</small></dd></div>
<div><dt>Crimped</dt><dd>&Oslash; 1.11<small>mm</small></dd></div>
<div><dt>Deployed</dt><dd>&Oslash; 3.30<small>mm</small></dd></div>
<div><dt>Length</dt><dd>10.88 &rarr; 9.52<small>mm</small></dd></div>
<div><dt>Crown height</dt><dd>0.60 &rarr; 0.50<small>mm</small></dd></div>
</dl>
<ol class="law">
<li>The wire does not stretch. Each ring keeps its length, so a tighter ring has taller crowns and the stent shortens as it opens.</li>
<li>Links are rigid bars of fixed length between facing crowns.</li>
<li>The balloon overhangs both ends, so the end rings open first: half-open at frame 83, the middle ring at frame 98.</li>
<li>The stent stops at the vessel wall and stays open when the balloon deflates.</li>
</ol>
</div>
</div>
<p class="dim rv" style="margin-top:28px">Not modelled: elastic recoil, vessel stretch, plaque, balloon pleats. The 12% shortening follows from the idealized ring shape and is high for a real stent.</p>
</div></section>

<section class="ch" id="materials" aria-labelledby="materials-h"><div class="wrap">
@@CH2@@
<div class="split">
<figure class="rv"><p class="tag">Verified physical model</p><video data-auto muted loop playsinline controls preload="metadata" poster="media/passes/tex_0096.jpg" src="media/deploy_blender_reference.mp4"></video>
<figcaption>The same 241 frames with materials. Every frame is backed by logged measurements. No sound. <a href="media/deploy_blender_reference.mp4">deploy_blender_reference.mp4</a></figcaption></figure>
<ul class="sw rv">
<li><i style="--c:#c9ccd2"></i><div><b>Stent</b><span>Polished alloy, from the source scene</span></div></li>
<li><i style="--c:#e7f3ff"></i><div><b>Balloon</b><span>Clear nylon, 85% transmission</span></div></li>
<li><i style="--c:#5990c3"></i><div><b>Catheter shaft</b><span>Blue polymer</span></div></li>
<li><i style="--c:#e1e2e5"></i><div><b>Guidewire</b><span>Steel</span></div></li>
<li><i style="--c:#f9dd89"></i><div><b>Marker bands</b><span>Gold, one at each end of the stent</span></div></li>
<li><i style="--c:#b5524e"></i><div><b>Vessel wall</b><span>Tissue, from the source scene</span></div></li>
</ul>
</div>
<p class="dim rv" style="margin-top:28px">The animation opens with the stent partly outside the picture.</p>
</div>
<div class="mq" aria-hidden="true"><div>@@MARQUEE@@@@MARQUEE@@</div></div>
</section>

<section class="ch" id="photoreal" aria-labelledby="photoreal-h"><div class="wrap">
@@CH3@@
<div class="scrub rv" id="scrub">
<div class="stage">
<img data-pass="gray" alt="Gray build">
<img data-pass="tex" alt="Textured build">
<img data-pass="real" class="on" alt="Photoreal keyframe" src="media/passes/real_0096.jpg">
<span class="hud f mono">Frame <b id="sf">096</b> / 240</span>
<span class="hud p" id="sp">Inflate</span>
</div>
<div class="ctl">
<div class="seg" role="group" aria-label="Pass">
<button type="button" data-pass="gray" aria-pressed="false">Gray</button><button type="button" data-pass="tex" aria-pressed="false">Textured</button><button type="button" data-pass="real" aria-pressed="true">Photoreal</button>
</div>
<button type="button" class="btn" id="splay">Play</button>
<div class="read mono"><span>T <b id="st"></b></span><span>End ring &Oslash; <b id="se"></b></span><span>Middle ring &Oslash; <b id="sm"></b></span><span>Length <b id="sl"></b></span></div>
</div>
<div class="track">
<input class="t" type="range" id="srange" min="0" max="20" value="8" step="1" aria-label="Keyframe">
<div class="phases" id="sphases">@@TIMELINE@@</div>
</div>
</div>
<p class="dim rv" style="margin-top:18px">Diameters and length are read from the measurement log of the Blender model, not from the pictures. With a control focused, 1, 2 and 3 switch pass.</p>
<h3 class="rv">All 21 photoreal keyframes</h3>
@@STRIP_V2@@
</div></section>

<section class="ch" id="motion" aria-labelledby="motion-h"><div class="wrap">
@@CH4@@
<div class="tri rv" id="tri">
<figure><p class="tag">Gray build</p><video muted playsinline preload="metadata" poster="media/passes/gray_0000.jpg" src="media/deploy_gray.mp4"></video><figcaption>Geometry only.</figcaption></figure>
<figure><p class="tag">Verified physical model</p><video muted playsinline preload="metadata" poster="media/passes/tex_0000.jpg" src="media/deploy_blender_reference.mp4"></video><figcaption>Blender render with materials.</figcaption></figure>
<figure><p class="tag warn">Illustration, partly confirmed</p><video muted playsinline preload="metadata" poster="media/passes/real_0000.jpg" src="media/deploy_comfy_v2_00001_.mp4"></video><figcaption>LTX 2.5, a keyframe every 12 frames. <a href="media/deploy_comfy_v2_00001_.mp4">File</a></figcaption></figure>
</div>
<div class="ctl" style="padding-inline:0">
<button type="button" class="btn" id="tplay">Play all</button>
<button type="button" class="btn" id="tsound" aria-pressed="false">Sound off</button>
<input class="t" type="range" id="trange" min="0" max="1000" value="0" aria-label="Position in the three videos" style="flex:1;min-width:180px">
<span class="mono dim" id="ttime">0.0 / 10.0 s</span>
</div>
<p class="dim rv" style="margin-top:14px">The judges could only partly confirm that the photoreal video matches the model. Its sound is generated and unreviewed.</p>

<h3 class="rv">Fly-throughs</h3>
<p class="rv">The first clips made were fly-throughs down the lumen. The two short ones animate the stills from chapter 01. The long one follows the camera path of the Blender scene, pinned to nine repainted keyframes. Their sound is generated and unreviewed.</p>
<div class="grid wide">
@@V_MAIN@@
@@V_STENT@@
@@V_BARE@@
</div>
<p class="mono dim rv" style="margin-bottom:12px">Nine keyframes of the long fly-through: Blender above, photoreal below</p>
<div class="strip pair">
@@FLY_PAIRS@@
</div>
<div class="split wide" style="align-items:center">
<figure class="rv"><a href="media/ghosting_example_frame230.png"><img loading="lazy" src="media/thumbs/ghosting_example_frame230.jpg" alt="Frame 230 of the long fly-through, showing two stent positions blended together"></a>
<figcaption>Frame 230 of the long fly-through.</figcaption></figure>
<p class="rv">Keyframes in the long fly-through are 40 frames apart. Between them the picture cross-dissolves in places instead of moving, as in this frame. The deployment video uses a keyframe every 12 frames for that reason.</p>
</div>

<details><summary>Superseded first pass</summary>
<p style="margin-block:14px 20px">Made before the balloon fix. The video's last frame is wrong: the balloon reappears inside the stent.</p>
<div class="grid" style="max-width:560px">@@V_FIRST@@</div>
<div style="margin-top:24px">@@STRIP_V1@@</div>
</details>
</div></section>

<section class="ch" id="checks" aria-labelledby="checks-h"><div class="wrap">
@@CH5@@
<div class="scroll rv"><table>
<thead><tr><th>Rule</th><th>Statement</th><th>Verdict</th><th>Jev confidence</th></tr></thead>
<tbody>
@@RULES@@
</tbody></table></div>
<p class="dim rv" style="margin-top:16px">* Jev leaned 54% towards fail on R8. Haiku's second look and the measured geometry both show the branch opening lying fully inside the stent, so the rule is recorded as passed.</p>

<h3 class="rv">The photoreal video against the model</h3>
<p class="rv">Haiku passed six of ten rules and could not tell on four. Jev compared frame pairs and scored &ldquo;same stent&rdquo; at 43&ndash;63%, where identical frames scored 86&ndash;92% and deliberately mismatched frames 26&ndash;39%.</p>
<div style="margin-top:24px">@@SHEETS_COMFY@@</div>

<h3 class="rv">Contact sheets the judges saw</h3>
@@SHEETS_R2@@
<details><summary>First render, before the balloon fix</summary><div style="margin-top:18px">@@SHEETS_R1@@</div></details>

<h3 class="rv">Records</h3>
<p class="files">@@RECORDS@@</p>
</div></section>

<section class="ch" id="files" aria-labelledby="files-h"><div class="wrap">
@@CH6@@
<ul class="flist rv">
<li><a href="scripts/deploy.py">deploy.py</a><span>Builds and renders the deployment in Blender and logs the measurements.</span></li>
<li><a href="scripts/clay.py">clay.py</a><span>Runs deploy.py with one gray material on every object, for the gray build.</span></li>
<li><a href="scripts/edit.py">edit.py</a><span>Queues the Flux.2 klein repaint of a render.</span></li>
<li><a href="scripts/animate.py">animate.py</a><span>Queues an LTX 2.5 clip from a still, with sound.</span></li>
<li><a href="scripts/flythrough.py">flythrough.py</a><span>Queues the long fly-through, pinned to keyframes on the Blender camera path.</span></li>
<li><a href="scripts/jev_verify.py">jev_verify.py</a><span>Runs the Jev checks against <a href="scripts/rules.json">rules.json</a>.</span></li>
<li><a href="scripts/jev_compare.py">jev_compare.py</a><span>Scores frame pairs from the photoreal video against the model.</span></li>
<li><a href="scripts/comfy.py">comfy.py</a><span>Small client for the local ComfyUI server, used by the three scripts above.</span></li>
<li><a href="scripts/build_page.py">build_page.py</a><span>Writes this page.</span></li>
</ul>
<p class="dim rv" style="margin-top:24px">The source Blender scene and simulation dataset the model starts from are not part of the repository.</p>
<footer>
<span class="mono">Stent &middot; <a href="https://github.com/Chlodomer/stent">github.com/Chlodomer/stent</a></span>
<span class="mono">Blender 5.3 &middot; ComfyUI &middot; Claude &middot; TypeSafe Jev</span>
</footer>
</div></section>
</main>

<script>
(function () {
var RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
var $ = function (s, r) { return (r || document).querySelector(s); };
var $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };

/* reveals */
var io = new IntersectionObserver(function (es) {
  es.forEach(function (e) {
    if (!e.isIntersecting) return;
    e.target.classList.add('in'); io.unobserve(e.target);
    var c = $('.cmp', e.target); if (c && !RM) sweep(c);
  });
}, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
$$('.rv, .chead').forEach(function (el) { io.observe(el); });

/* videos that play only while visible */
var vio = new IntersectionObserver(function (es) {
  es.forEach(function (e) { if (e.isIntersecting && !RM) e.target.play().catch(function () {}); else e.target.pause(); });
}, { threshold: 0.35 });
$$('video[data-auto], .hero video').forEach(function (v) { vio.observe(v); });

/* progress bar, chapter rail, numeral drift */
var chapters = $$('section.ch'), links = $$('.rail a'), names = @@NAMES@@;
var title = $('.hero h1'), where = $('#where'), rail = $('.rail'), prog = $('.prog'), idle = where.innerHTML, ticking = false, shown = -2;
function onScroll() {
  ticking = false;
  var h = document.documentElement, vh = innerHeight, cur = -1;
  prog.style.setProperty('--p', h.scrollTop / Math.max(1, h.scrollHeight - vh));
  if (!RM && h.scrollTop < vh) {
    title.style.transform = 'translateY(calc(-54% + ' + (h.scrollTop * 0.28).toFixed(1) + 'px))';
    title.style.opacity = Math.max(0, 1 - h.scrollTop / (vh * 0.7)).toFixed(3);
  }
  chapters.forEach(function (c, i) {
    var r = c.getBoundingClientRect();
    if (r.top < vh * 0.5) cur = i;
    if (!RM && r.top < vh && r.bottom > 0) c.style.setProperty('--s', Math.max(-1, Math.min(1, (vh * 0.5 - r.top) / vh)).toFixed(3));
  });
  if (cur === shown) return;
  shown = cur;
  links.forEach(function (a, i) { a.classList.toggle('on', i === cur); });
  rail.classList.toggle('show', cur >= 0);
  where.innerHTML = cur < 0 ? idle : 'Chapter <b>0' + (cur + 1) + ' / 0' + chapters.length + '</b> &middot; ' + names[cur];
}
addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
onScroll();

/* compare sliders: the handle glides in from the right the first time, until the reader takes it */
function sweep(c) {
  var r = $('input', c), t0 = 0;
  requestAnimationFrame(function step(t) {
    t0 = t0 || t;
    var k = Math.min(1, (t - t0) / 1300), x = 94 - 44 * (1 - Math.pow(1 - k, 3));
    if (r.dataset.held) return;
    r.value = x; c.style.setProperty('--x', x + '%');
    if (k < 1) requestAnimationFrame(step);
  });
}
$$('.cmp').forEach(function (c) {
  var r = $('input', c);
  r.addEventListener('input', function () { r.dataset.held = 1; c.style.setProperty('--x', r.value + '%'); });
});

/* pass scrubber */
var F = @@FRAMES@@;
var sc = $('#scrub'), range = $('#srange'), pass = 'real', timer = null, loaded = false, imgs = {};
$$('.stage img', sc).forEach(function (im) { imgs[im.dataset.pass] = im; });
function pad(n, w) { return ('000' + n).slice(-w); }
function src(p, i) { return 'media/passes/' + p + '_' + pad(F[i].f, 4) + '.jpg'; }
function show() {
  var i = +range.value, d = F[i];
  Object.keys(imgs).forEach(function (p) { if (p === pass || loaded) imgs[p].src = src(p, i); imgs[p].classList.toggle('on', p === pass); });
  $('#sf').textContent = pad(d.f, 3); $('#sp').textContent = d.ph; $('#st').textContent = d.t.toFixed(2) + ' s';
  $('#se').textContent = d.end.toFixed(2) + ' mm'; $('#sm').textContent = d.mid.toFixed(2) + ' mm'; $('#sl').textContent = d.len.toFixed(2) + ' mm';
  $$('#sphases div').forEach(function (p) { p.classList.toggle('on', d.ph === p.firstChild.textContent); });
}
function setPass(p) { pass = p; $$('.seg button', sc).forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.pass === p); }); show(); }
function stop() { clearInterval(timer); timer = null; $('#splay').textContent = 'Play'; }
$$('.seg button', sc).forEach(function (b) { b.addEventListener('click', function () { setPass(b.dataset.pass); }); });
range.addEventListener('input', function () { stop(); show(); });
$('#splay').addEventListener('click', function () {
  if (timer) return stop();
  this.textContent = 'Pause';
  timer = setInterval(function () { range.value = (+range.value + 1) % F.length; show(); }, 520);
});
sc.addEventListener('keydown', function (e) { var p = { '1': 'gray', '2': 'tex', '3': 'real' }[e.key]; if (p) setPass(p); });
new IntersectionObserver(function (es, o) {
  if (!es[0].isIntersecting) return;
  o.disconnect(); loaded = true;
  F.forEach(function (d, i) { ['gray', 'tex', 'real'].forEach(function (p) { new Image().src = src(p, i); }); });
  show();
}, { rootMargin: '600px' }).observe(sc);
show();

/* three videos in step */
var vs = $$('#tri video'), lead = vs[1], tr = $('#trange'), tp = $('#tplay'), ts = $('#tsound');
function label() { tp.textContent = lead.paused ? 'Play all' : 'Pause'; }
tp.addEventListener('click', function () {
  if (lead.paused) vs.forEach(function (v) { v.currentTime = lead.currentTime; v.play().catch(function () {}); });
  else vs.forEach(function (v) { v.pause(); });
});
lead.addEventListener('play', label); lead.addEventListener('pause', label);
lead.addEventListener('ended', function () { vs.forEach(function (v) { v.pause(); v.currentTime = 0; }); });
lead.addEventListener('timeupdate', function () {
  var d = lead.duration || 10;
  tr.value = Math.round(lead.currentTime / d * 1000);
  $('#ttime').textContent = lead.currentTime.toFixed(1) + ' / ' + d.toFixed(1) + ' s';
  vs.forEach(function (v) { if (v !== lead && Math.abs(v.currentTime - lead.currentTime) > 0.12) v.currentTime = lead.currentTime; });
});
tr.addEventListener('input', function () { var t = tr.value / 1000 * (lead.duration || 10); vs.forEach(function (v) { v.currentTime = t; }); });
ts.addEventListener('click', function () {
  var on = vs[2].muted; vs[2].muted = !on;
  ts.textContent = on ? 'Sound on' : 'Sound off'; ts.setAttribute('aria-pressed', on);
});
})();
</script>
</body>
</html>
'''

parts = {
    "RAIL": rail,
    "CH0": chapter(0, "Stills", "The look", "comes first.",
                   "The work began with Blender renders of the scene: two looking down the lumen, bare and stented, and one cutaway. "
                   "Flux.2 klein repainted each one, so the geometry comes from the model and the surface from the image model. Drag across a picture to compare."),
    "CMP_BARE": compare("bare_blender", "bare_photoreal", "Blender", "Flux.2 klein", "The bare artery, looking towards the side branch."),
    "CMP_STENT": compare("stent_blender", "stent_photoreal", "Blender", "Flux.2 klein", "The same view with the stent in place."),
    "CMP_CUT": compare("cutaway_blender", "cutaway_photoreal", "Blender", "Flux.2 klein", "Opened artery with the stent across the side branch.", "wide"),
    "CH1": chapter(1, "Blender build, gray", "Geometry,", "in gray.",
                   "Stills show a finished stent. To show one being placed, the mechanism had to be built: a balloon catheter carries the crimped stent in, "
                   "inflates it against the wall, deflates and leaves. <a href=\"scripts/deploy.py\">deploy.py</a> rebuilds stent, balloon and catheter on every frame from four rules."),
    "CH2": chapter(2, "Blender build, textured", "Then", "materials.",
                   "The same frames again, now with a material on each part. This is the version the two judges checked, and the reference for everything after it."),
    "CH3": chapter(3, "Photoreal pass", "One frame,", "three passes.",
                   "Every twelfth frame of the textured render was repainted by Flux.2 klein, giving 21 photoreal keyframes. "
                   "Step through the deployment and switch pass to see what each stage added."),
    "CH4": chapter(4, "Animations", "Then it", "moves.",
                   "LTX 2.5 turned the photoreal keyframes into video, with one keyframe pinned every 12 frames. The three versions of the deployment play in step below."),
    "CH5": chapter(5, "Verification", "Checked against", "ten rules.",
                   "Two judges checked the model. Claude Haiku looked at contact sheets of the frames, and TypeSafe Jev judged each rule from measurements computed in code. "
                   "Disagreements went back for another round. The first render failed R5a, because the balloon shoulders cut through the end struts by about 0.1 mm. "
                   "That was fixed and the render repeated; the table shows the final round."),
    "CH6": chapter(6, "Files", "Scripts", "and records.", "Everything on this page is in the repository, with the scripts that made it."),
    "MARQUEE": marquee,
    "TIMELINE": timeline,
    "STRIP_V2": strip("deploy_keyframes_v2", "Photoreal deployment"),
    "STRIP_V1": strip("deploy_keyframes", "First-pass deployment"),
    "V_MAIN": video("main_fly_00001_.mp4", "Main artery on the Blender camera path, 12 s."),
    "V_STENT": video("stent_fly_00001_.mp4", "Stented artery, 8 s."),
    "V_BARE": video("bare_fly_00001_.mp4", "Bare artery, 8 s."),
    "V_FIRST": video("deploy_comfy_00001_.mp4", "First-pass photoreal deployment."),
    "FLY_PAIRS": fly_pairs,
    "RULES": rules,
    "SHEETS_COMFY": sheets("comfy"),
    "SHEETS_R2": sheets("round2"),
    "SHEETS_R1": sheets("round1"),
    "RECORDS": ", ".join(files(f, pat) for f, pat in [("verification/round2", "*.json"), ("verification/round2", "*.csv"), ("verification/comfy", "*.json"), ("verification/round1", "*.csv")]),
    "NAMES": json.dumps([name for _, name in CHAPTERS]),
    "FRAMES": json.dumps(frames),
}
for key, value in parts.items():
    PAGE = PAGE.replace("@@%s@@" % key, value)

(ROOT / "index.html").write_text(PAGE)
print("wrote index.html, %d bytes" % len(PAGE))
