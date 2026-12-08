"""Second judge for the deployment rules: Jev answers each rule as a typed verdict.

  .venv/bin/python jev_verify.py deploy_check.csv [observations.json] [frames_dir] > jev_verdicts.json

Code reduces the per-frame log to plain measurements; Jev sees those, the first judge's observation per rule if given (its verdicts
are dropped), and the frames in frames_dir if given (wide_NNN.jpg, zoom_NNN.jpg; NNN is the frame number).
It answers pass / fail / cannot_tell per rule with probabilities.
The key is read from TYPESAFE_API_KEY, or from ~/.config/typesafe/api_key.
"""
import csv, json, os, sys
from pathlib import Path
from typesafe_sdk import Choice, Image, TypeSafeClient

if "TYPESAFE_API_KEY" not in os.environ:
    os.environ["TYPESAFE_API_KEY"] = (Path.home() / ".config/typesafe/api_key").read_text().strip()

here = Path(__file__).parent
rules = json.loads((here / "rules.json").read_text())
rows = list(csv.DictReader(open(sys.argv[1])))
observations = {k: v["observation"] for k, v in json.loads(Path(sys.argv[2]).read_text()).items() if k in rules or k == "R5"} if len(sys.argv) > 2 else {}
frames = {f.stem: Image(f) for f in sorted(Path(sys.argv[3]).glob("*.jpg"))} if len(sys.argv) > 3 else {}

col = lambda k: [float(r[k]) for r in rows]
ring = [col("ring%d_outer_diameter_mm" % j) for j in range(7)]
first = lambda xs, test: next((i for i, x in enumerate(xs) if test(x)), None)
sx, cx, press, length = col("stent_centre_x_mm"), col("catheter_centre_x_mm"), col("balloon_pressurised"), col("stent_length_mm")
open_frame = first(col("stent_expansion_progress"), lambda x: x >= 1)
measurements = {
    "frames": len(rows),
    "frame_catheter_stops_advancing": first(sx, lambda x: abs(x) < 1e-6),
    "frame_stent_starts_to_open": first(col("stent_expansion_progress"), lambda x: x > 0),
    "frame_stent_fully_open": open_frame,
    "frame_balloon_starts_to_deflate": first(press[open_frame:], lambda x: x < 1) + open_frame,
    "frame_balloon_fully_deflated": first(press[open_frame:], lambda x: x == 0) + open_frame,
    "frame_catheter_starts_to_withdraw": first(cx[open_frame:], lambda x: x < -1e-6) + open_frame,
    "catheter_x_at_last_frame_mm": cx[-1],
    "ring_outer_diameter_before_opening_mm": [r[0] for r in ring],
    "ring_outer_diameter_at_last_frame_mm": [r[-1] for r in ring],
    "any_ring_diameter_ever_decreases": any(b < a - 1e-9 for r in ring for a, b in zip(r, r[1:])),
    "frame_each_ring_passes_half_open_ring0_to_ring6": [first(r, lambda x: x >= (r[0] + r[-1]) / 2) for r in ring],
    "frame_each_ring_reaches_full_diameter_ring0_to_ring6": [first(r, lambda x: x >= r[-1] - 1e-3) for r in ring],
    "crown_amplitude_crimped_mm": col("ring3_crown_amplitude_mm")[0],
    "crown_amplitude_open_mm": col("ring3_crown_amplitude_mm")[-1],
    "stent_length_crimped_mm": length[0],
    "stent_length_open_mm": length[-1],
    "wire_length_ratio_min_max_over_all_rings_and_frames": [min(min(col("ring%d_wire_length_ratio" % j)) for j in range(7)), max(max(col("ring%d_wire_length_ratio" % j)) for j in range(7))],
    "largest_value_of_balloon_radius_minus_strut_inner_radius_under_the_stent_mm": max(col("balloon_minus_strut_inner_under_stent_mm")),
    "largest_balloon_radius_anywhere_mm": max(col("balloon_max_radius_mm")),
    "largest_stent_outer_radius_mm": max(max(r) for r in ring) / 2,
    "vessel_lumen_radius_mm": 1.65,
    "gap_between_stent_and_wall_at_last_frame_mm": abs(col("wall_clearance_mm")[-1]),
    "stent_centre_x_range_after_fully_open_mm": [min(sx[open_frame:]), max(sx[open_frame:])],
    "stent_x_span_at_last_frame_mm": [sx[-1] - length[-1] / 2, sx[-1] + length[-1] / 2],
    "side_branch_opening_x_span_mm": [-2.5, 2.5],
}
measurements["balloon_ever_crosses_the_struts_under_the_stent"] = measurements["largest_value_of_balloon_radius_minus_strut_inner_radius_under_the_stent_mm"] > 0
measurements["stent_or_balloon_ever_larger_than_the_lumen"] = max(measurements["largest_balloon_radius_anywhere_mm"], measurements["largest_stent_outer_radius_mm"]) > 1.65 + 1e-9
measurements["side_branch_opening_lies_entirely_within_the_stent_span"] = sx[-1] - length[-1] / 2 <= -2.5 and sx[-1] + length[-1] / 2 >= 2.5
state = {
    "scene": "A balloon-expandable coronary stent is deployed in an artery whose lumen is 3.30 mm in diameter (radius 1.65 mm). "
             "The stent has 7 rings, ring0 and ring6 at the ends and ring3 in the middle. 24 frames per second. "
             "The catheter enters from negative x. Strut wire is 0.11 mm thick. Radii are measured from the vessel axis. "
             "A negative balloon-minus-strut value means the balloon is inside the struts.",
    "measurements": measurements,
    "observations": observations,
    "frames": frames,
}
questions = {
    k: Choice(
        instructions="Judge this rule about the stent deployment using the `measurements` computed from the animation's per-frame log, "
                     "the visual notes in `observations` if present (keyed by rule; R5 covers R5a, R5b and R5c), and the pictures in `frames` if present "
                     "(wide_NNN is the whole view and zoom_NNN a close-up of the stent at frame NNN). Rule: %s" % text,
        criteria={"pass": "The evidence shows the rule holds throughout.",
                  "fail": "The evidence shows the rule is broken at some point.",
                  "cannot_tell": "The evidence given is not enough to decide this rule."},
    )
    for k, text in rules.items()
}
with TypeSafeClient(model="jev-latest") as client:
    r = client.system_one(state=state, questions=questions, extra_headers={"TypeSafe-Danger-Zone-Images": "true"} if frames else None)
out = {k: {"verdict": r.choices[k].choice, "confidence": round(r.choices[k].confidence, 3),
           "probabilities": {c: round(p, 3) for c, p in r.choices[k].probabilities.items()}} for k in rules}
json.dump({"model": r.model, "input_tokens": r.usage.input_tokens, "measurements": measurements, "verdicts": out}, sys.stdout, indent=1)
