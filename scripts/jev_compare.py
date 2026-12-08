"""Frame-by-frame fidelity check with Jev: does a restyled video frame show the same state as the reference frame?

  .venv/bin/python jev_compare.py REFERENCE_FRAMES_DIR VIDEO_FRAMES_DIR 30,66,90,... > jev_compare.json

For each listed frame Jev gets the Blender frame (deploy_NNNN.png) and the video frame (deploy_NNNN.jpg)
and answers yes/no probabilities.
The key is read from TYPESAFE_API_KEY, or from ~/.config/typesafe/api_key.
"""
import json, os, sys
from pathlib import Path
from typesafe_sdk import Image, Noul, TypeSafeClient

if "TYPESAFE_API_KEY" not in os.environ:
    os.environ["TYPESAFE_API_KEY"] = (Path.home() / ".config/typesafe/api_key").read_text().strip()

ref_dir, video_dir, wanted = Path(sys.argv[1]), Path(sys.argv[2]), [int(f) for f in sys.argv[3].split(",")]

QUESTIONS = {
    "same_stent": "Is the metal stent in `video` the same size (diameter and length) and in the same place as the stent in `reference`?",
    "same_balloon": "Is the balloon in `video` in the same state as in `reference` (both absent, or both present with about the same width and position)?",
    "same_catheter": "Is the blue catheter in `video` in the same position as in `reference` (or absent in both)?",
    "nothing_added": "Does `video` show only the objects that `reference` shows, with no extra device, bubble, band or duplicated or see-through struts?",
}
out = {}
with TypeSafeClient(model="jev-latest") as client:
    for f in wanted:
        r = client.system_one(
            state={"context": "Two pictures of the same moment of a coronary stent deployment in an artery cut open lengthwise. "
                              "`reference` is a plain 3D render; `video` is a photorealistic restyle of it, so colours, lighting and background differ on purpose.",
                   "reference": Image(ref_dir / ("deploy_%04d.png" % f)), "video": Image(video_dir / ("deploy_%04d.jpg" % f))},
            questions={k: Noul(instructions=q) for k, q in QUESTIONS.items()},
            extra_headers={"TypeSafe-Danger-Zone-Images": "true"},
        )
        out[f] = {k: round(r.nouls[k].noul, 3) for k in QUESTIONS}
json.dump(out, sys.stdout, indent=1)
