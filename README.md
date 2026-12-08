# stent

Images, videos and verification records of a coronary stent deployment. The geometry is modelled in Blender, photoreal versions are generated with ComfyUI (Flux.2 klein, LTX 2.5), and the deployment is checked against ten physical rules by Claude Haiku and TypeSafe Jev.

The page is `index.html`, served by GitHub Pages.

- `media/` — videos, stills and keyframes (`thumbs/` holds page thumbnails)
- `verification/` — contact sheets, judge outputs and the per-frame measurement log
- `scripts/` — Blender deployment script, ComfyUI job scripts, Jev checks, and `build_page.py`, which writes `index.html`

This is an illustration of an idealized model, not clinical material. The source Blender scene and simulation dataset are not included.
