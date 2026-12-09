"""Render the deployment with one gray material on every object (the gray build).

  blender53 -b --disable-autoexec Coronary-Stent-Lab.blend --python clay.py -- OUT_DIR [frame,frame,...]

Same arguments as deploy.py, which it runs after setting the material override.
"""
import bpy, runpy
from pathlib import Path

clay = bpy.data.materials.new("Clay")
clay.use_nodes = True
bsdf = clay.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.22, 0.22, 0.23, 1)
bsdf.inputs["Roughness"].default_value = 0.6
for layer in bpy.data.scenes["Side branch coverage experiment"].view_layers:
    layer.material_override = clay
runpy.run_path(str(Path(__file__).with_name("deploy.py")), run_name="__main__")
