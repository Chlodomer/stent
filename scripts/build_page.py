"""Write index.html for the GitHub page from the files in media/ and verification/.

    python scripts/build_page.py        (run from the repository root)
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

RULES = [
    ("R1", "Order of events: advance, inflate, hold, deflate, withdraw.", "pass", "95%"),
    ("R2", "The stent stays crimped until inflation, only ever widens, and stays open.", "pass", "79%"),
    ("R3", "The two end rings open before the middle rings.", "pass", "99%"),
    ("R4", "Crowns flatten and the stent shortens as it opens. The wire does not stretch.", "pass", "97%"),
    ("R5a", "Under the stent, the balloon stays inside the struts.", "pass", "85%"),
    ("R5b", "Nothing is larger than the lumen or pokes through the wall.", "pass", "98%"),
    ("R5c", "The opened stent sits against the wall with no gap.", "pass", "81%"),
    ("R6", "The deployed stent does not slide when the catheter is pulled out.", "pass", "99%"),
    ("R7", "The catheter is withdrawn the way it came.", "pass", "97%"),
    ("R8", "The deployed stent lies across the side-branch opening.", "pass*", "54% fail"),
]

PHASES = [("Advance", 0, 36), ("Wait", 36, 48), ("Inflate", 48, 132), ("Hold", 132, 156), ("Deflate", 156, 180), ("Withdraw", 180, 240)]


def video(name, caption, sound=True):
    note = "" if sound else " No sound."
    return f'''<figure><video controls preload="metadata" playsinline src="media/{name}"></video>
<figcaption>{caption}{note} <a href="media/{name}">{name}</a></figcaption></figure>'''


def still(name, caption):
    stem = Path(name).stem
    return f'''<figure><a href="media/{name}"><img loading="lazy" src="media/thumbs/{stem}.jpg" alt="{caption}"></a>
<figcaption>{caption}</figcaption></figure>'''


def strip(folder, label):
    out = []
    for p in sorted((ROOT / "media" / folder).glob("*.png")):
        frame = int(p.stem.split("_")[1])
        out.append(f'<a href="media/{folder}/{p.name}"><img loading="lazy" src="media/thumbs/{p.stem}.jpg" alt="{label} frame {frame}"><span>{frame}</span></a>')
    return '<div class="strip">' + "\n".join(out) + "</div>"


def sheets(folder):
    out = []
    for p in sorted((ROOT / "verification" / folder).glob("*.jpg")):
        out.append(f'<a href="verification/{folder}/{p.name}"><img loading="lazy" src="verification/{folder}/{p.name}" alt="{p.stem}"><span>{p.stem}</span></a>')
    return '<div class="strip wide">' + "\n".join(out) + "</div>"


def files(folder, pattern):
    return ", ".join(f'<a href="{folder}/{p.name}">{p.name}</a>' for p in sorted((ROOT / folder).glob(pattern)))


rules = "\n".join(
    f'<tr><td class="id">{r}</td><td>{text}</td><td class="v {"star" if "*" in v else ""}">{v}</td><td class="num">{conf}</td></tr>'
    for r, text, v, conf in RULES)
timeline = "".join(
    f'<div class="ph" style="flex:{b - a}"><b>{name}</b><span>{a}&ndash;{b}</span></div>' for name, a, b in PHASES)

html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Stent</title>
<meta name="description" content="Images, videos and verification records of a coronary stent deployment, modelled in Blender and restyled with ComfyUI.">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Sans+Condensed:wght@600&display=swap">
<style>
/* Layout: one reading column of notes, media breaking out to a wider grid; lab-notebook feel, steel and arterial red. */
:root {{
  --bg: #f3f5f7; --panel: #ffffff; --fg: #17202a; --muted: #5b6875; --line: #d3dae1;
  --steel: #2f5d7c; --blood: #a8323e; --ok: #1f7a4d;
  --sans: "IBM Plex Sans", system-ui, -apple-system, "Segoe UI", sans-serif;
  --cond: "IBM Plex Sans Condensed", "IBM Plex Sans", system-ui, sans-serif;
  --mono: "IBM Plex Mono", ui-monospace, Menlo, Consolas, monospace;
}}
@media (prefers-color-scheme: dark) {{
  :root {{ --bg: #10161c; --panel: #18212a; --fg: #e4eaf0; --muted: #94a3b1; --line: #2c3945;
    --steel: #8fbcd9; --blood: #e58089; --ok: #6ccf9c; color-scheme: dark; }}
}}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: var(--bg); color: var(--fg); font: 16px/1.6 var(--sans); }}
.wrap {{ max-width: 1120px; margin: 0 auto; padding: 0 max(16px, env(safe-area-inset-right, 0px)) 0 max(16px, env(safe-area-inset-left, 0px)); }}
header {{ border-bottom: 1px solid var(--line); padding-block: 56px 36px; }}
h1 {{ font: 600 clamp(2.2rem, 6vw, 3.6rem)/1.05 var(--cond); margin: 0 0 14px; letter-spacing: -0.01em; }}
h1 em {{ font-style: normal; color: var(--blood); }}
h2 {{ font: 600 1.6rem/1.2 var(--cond); margin: 0 0 10px; text-wrap: balance; }}
h3 {{ font: 600 1rem/1.3 var(--sans); margin: 28px 0 8px; }}
p, li {{ max-width: 68ch; }}
p {{ margin: 0 0 12px; }}
.lede {{ font-size: 1.12rem; color: var(--muted); }}
a {{ color: var(--steel); }}
a:focus-visible {{ outline: 2px solid var(--steel); outline-offset: 2px; }}
section {{ padding-block: 44px; border-bottom: 1px solid var(--line); }}
.grid {{ display: grid; gap: 20px; grid-template-columns: repeat(auto-fit, minmax(min(100%, 320px), 1fr)); margin-top: 18px; }}
.grid.two {{ grid-template-columns: repeat(auto-fit, minmax(min(100%, 440px), 1fr)); }}
figure {{ margin: 0; min-width: 0; }}
video, figure img {{ display: block; width: 100%; height: auto; background: #000; border-radius: 4px; }}
figcaption {{ font-size: 0.88rem; color: var(--muted); margin-top: 8px; }}
figcaption a {{ font-family: var(--mono); font-size: 0.8rem; overflow-wrap: anywhere; }}
.tag {{ font: 500 0.72rem var(--mono); text-transform: uppercase; letter-spacing: 0.08em; color: var(--ok); }}
.tag.warn {{ color: var(--blood); }}
.timeline {{ display: flex; flex-wrap: wrap; gap: 2px; margin: 18px 0 6px; font-size: 0.8rem; }}
.ph {{ flex-basis: 76px !important; background: var(--panel); border-top: 3px solid var(--steel); padding: 6px 6px 8px; min-width: 0; overflow: hidden; }}
.ph:nth-child(3) {{ border-top-color: var(--blood); }}
.ph b {{ display: block; font-weight: 600; white-space: nowrap; }}
.ph span {{ font-family: var(--mono); color: var(--muted); white-space: nowrap; }}
.scroll {{ overflow-x: auto; }}
table {{ border-collapse: collapse; width: 100%; font-size: 0.93rem; margin-top: 14px; }}
th, td {{ text-align: left; padding: 8px 10px; border-bottom: 1px solid var(--line); vertical-align: top; }}
th {{ font: 500 0.72rem var(--mono); text-transform: uppercase; letter-spacing: 0.08em; color: var(--muted); }}
td.id, td.num {{ font-family: var(--mono); font-variant-numeric: tabular-nums; white-space: nowrap; }}
td.v {{ color: var(--ok); font-weight: 600; white-space: nowrap; }}
td.v.star {{ color: var(--blood); }}
.strip {{ display: grid; gap: 8px; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); margin-top: 12px; }}
.strip.wide {{ grid-template-columns: repeat(auto-fill, minmax(min(100%, 300px), 1fr)); }}
.strip a {{ display: block; text-decoration: none; min-width: 0; }}
.strip img {{ display: block; width: 100%; height: auto; border-radius: 3px; background: #000; }}
.strip span {{ font: 0.75rem var(--mono); color: var(--muted); overflow-wrap: anywhere; }}
details {{ margin-top: 18px; }}
summary {{ cursor: pointer; font-weight: 500; color: var(--steel); }}
.files {{ font: 0.82rem/1.9 var(--mono); max-width: none; overflow-wrap: anywhere; }}
footer {{ padding-block: 32px 56px; color: var(--muted); font-size: 0.9rem; }}
</style>
</head>
<body>
<header><div class="wrap">
<h1>Coronary <em>stent</em></h1>
<p class="lede">Images, videos and verification records built around one idea: a seven-ring stent deployed across a side branch in a 3.3 mm coronary artery. The geometry is modelled in Blender, the photoreal versions are generated with ComfyUI, and the deployment is checked against ten physical rules by two AI judges.</p>
<p>This is an illustration of an idealized model. It is not clinical material and makes no claim about any real device.</p>
</div></header>

<main>
<section><div class="wrap">
<h2>Deployment</h2>
<p>A balloon catheter carries the crimped stent into place, inflates it against the wall, deflates and is withdrawn. Each ring is a wire of fixed length, so its crowns flatten from 0.60 to 0.50 mm as it opens and the stent shortens from 10.88 to 9.52 mm. The end rings pass half-open at frame 83, the middle ring at frame 98. Outer diameter goes from 1.11 to 3.30 mm.</p>
<div class="timeline" aria-label="Timeline in frames at 24 frames per second">{timeline}</div>
<p class="tag" style="color:var(--muted)">frames at 24 fps, 10 s in total</p>
<div class="grid two">
<div><p class="tag">Verified physical model</p>{video("deploy_blender_reference.mp4", "Blender render of the model. Every frame is backed by logged measurements.", sound=False)}</div>
<div><p class="tag warn">Illustration, partly confirmed</p>{video("deploy_comfy_v2_00001_.mp4", "ComfyUI restyle of the same animation, guided by a keyframe every 12 frames. The judges could only partly confirm it matches the model. Sound is generated and unreviewed.")}</div>
</div>
<p style="margin-top:18px">Not modelled: elastic recoil, vessel stretch, plaque, balloon pleats. The 12% shortening follows from the idealized ring shape and is high for a real stent. The animation opens with the stent partly outside the picture.</p>
</div></section>

<section><div class="wrap">
<h2>Physical rules and verdicts</h2>
<p>Two judges checked the model: Claude Haiku looked at contact sheets of the frames, and TypeSafe Jev judged each rule from measurements computed in code. Disagreements went back for another round. The first render failed R5a, because the balloon shoulders cut through the end struts by about 0.1 mm. That was fixed and the render repeated; the table shows the final round.</p>
<div class="scroll"><table>
<thead><tr><th>Rule</th><th>Statement</th><th>Verdict</th><th>Jev confidence</th></tr></thead>
<tbody>{rules}</tbody>
</table></div>
<p style="margin-top:12px">* Jev leaned 54% towards fail on R8. Haiku's second look and the measured geometry both show the branch opening lying fully inside the stent, so the rule is recorded as passed.</p>
<h3>Contact sheets the judges saw</h3>
{sheets("round2")}
<details><summary>First render, before the balloon fix</summary>{sheets("round1")}</details>
<h3>ComfyUI version against the model</h3>
<p>Haiku passed six of ten rules and could not tell on four. Jev compared frame pairs and scored &ldquo;same stent&rdquo; at 43&ndash;63%, where identical frames scored 86&ndash;92% and deliberately mismatched frames 26&ndash;39%.</p>
{sheets("comfy")}
<h3>Records</h3>
<p class="files">{files("verification/round2", "*.json")}, {files("verification/round2", "*.csv")}, {files("verification/comfy", "*.json")}, {files("verification/round1", "*.csv")}</p>
</div></section>

<section><div class="wrap">
<h2>Stills</h2>
<p>Photoreal images generated with Flux.2 klein from renders of the Blender scene, so the stent geometry comes from the model and the surface look from the image model.</p>
<div class="grid">
{still("open_artery_hero.png", "Opened artery with the stent across the side branch.")}
{still("stent_photoreal_00001_.png", "View along the lumen with the stent in place.")}
{still("bare_photoreal_00001_.png", "The same view of the bare artery, before stenting.")}
</div>
</div></section>

<section><div class="wrap">
<h2>Fly-throughs</h2>
<p>Videos generated with LTX 2.5. The two short clips animate the stills above. The long one follows the camera path of the Blender scene, pinned to nine restyled keyframes.</p>
<div class="grid">
{video("stent_fly_00001_.mp4", "Stented artery, 8 s.")}
{video("bare_fly_00001_.mp4", "Bare artery, 8 s.")}
{video("main_fly_00001_.mp4", "Main artery on the real camera path, 12 s. Keyframes are 40 frames apart, so the picture cross-dissolves between them in places.")}
</div>
<h3>Keyframes of the long fly-through</h3>
{strip("keyframes", "Fly-through")}
<div class="grid" style="max-width:420px">{still("ghosting_example_frame230.png", "Frame 230 of the long fly-through, showing the cross-dissolve.")}</div>
</div></section>

<section><div class="wrap">
<h2>Deployment keyframes</h2>
<p>The 21 restyled frames that guide the ComfyUI deployment video, labelled by frame number.</p>
{strip("deploy_keyframes_v2", "Deployment")}
<details><summary>Superseded first pass</summary>
<p style="margin-top:12px">Made before the balloon fix. The video's last frame is wrong: the balloon reappears inside the stent.</p>
<div class="grid" style="max-width:520px">{video("deploy_comfy_00001_.mp4", "First-pass ComfyUI deployment.")}</div>
{strip("deploy_keyframes", "First-pass deployment")}
<div class="grid">
{still("deploytest_0048_00001_.png", "Restyle test, frame 48.")}
{still("deploytest_0095_00001_.png", "Restyle test, frame 95.")}
{still("deploytest_0215_00001_.png", "Restyle test, frame 215.")}
</div>
</details>
</div></section>

<section><div class="wrap">
<h2>Scripts</h2>
<p><a href="scripts/deploy.py">deploy.py</a> builds and renders the deployment in Blender and logs the measurements. <a href="scripts/jev_verify.py">jev_verify.py</a> and <a href="scripts/jev_compare.py">jev_compare.py</a> run the Jev checks against <a href="scripts/rules.json">rules.json</a>. <a href="scripts/edit.py">edit.py</a>, <a href="scripts/animate.py">animate.py</a> and <a href="scripts/flythrough.py">flythrough.py</a> queue the ComfyUI jobs.</p>
<p>The source Blender scene and simulation dataset the model starts from are not part of this repository.</p>
</div></section>
</main>

<footer><div class="wrap">Generated with Blender 5.3, ComfyUI (Flux.2 klein, LTX 2.5), Claude and TypeSafe Jev. Click any image for the full-size file.</div></footer>
</body>
</html>
'''
(ROOT / "index.html").write_text(html)
