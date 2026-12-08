"""Edit or restyle an image with Flux.2 klein 9B, guided by one or more reference images.

  python edit.py "prompt" --ref coronary/a.jpg [more refs] --name stent_photoreal [--seed 1]

References are paths inside ComfyUI/input. Output lands in ComfyUI/output/coronary/.
"""
import argparse
from comfy import run

ap = argparse.ArgumentParser()
ap.add_argument("prompt")
ap.add_argument("--name", default="edit")
ap.add_argument("--ref", nargs="*", default=[])
ap.add_argument("--seed", type=int, default=1)
ap.add_argument("--width", type=int, default=1920)
ap.add_argument("--height", type=int, default=1088)
ap.add_argument("--steps", type=int, default=4)
a = ap.parse_args()

g = {
    "unet": {"class_type": "UNETLoader", "inputs": {"unet_name": "flux-2-klein-9b-fp8.safetensors", "weight_dtype": "default"}},
    "clip": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_8b_fp8mixed.safetensors", "type": "flux2", "device": "default"}},
    "vae": {"class_type": "VAELoader", "inputs": {"vae_name": "flux2-vae.safetensors"}},
    "pos": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["clip", 0], "text": a.prompt}},
    "neg": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["pos", 0]}},
    "sampler": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler"}},
    "sigmas": {"class_type": "Flux2Scheduler", "inputs": {"steps": a.steps, "width": a.width, "height": a.height}},
    "latent": {"class_type": "EmptyFlux2LatentImage", "inputs": {"width": a.width, "height": a.height, "batch_size": 1}},
    "noise": {"class_type": "RandomNoise", "inputs": {"noise_seed": a.seed}},
}
pos, neg = ["pos", 0], ["neg", 0]
for i, ref in enumerate(a.ref):
    g["img%d" % i] = {"class_type": "LoadImage", "inputs": {"image": ref}}
    g["scale%d" % i] = {"class_type": "ImageScaleToTotalPixels", "inputs": {"image": ["img%d" % i, 0], "upscale_method": "lanczos", "megapixels": 2, "resolution_steps": 1}}
    g["enc%d" % i] = {"class_type": "VAEEncode", "inputs": {"pixels": ["scale%d" % i, 0], "vae": ["vae", 0]}}
    g["rp%d" % i] = {"class_type": "ReferenceLatent", "inputs": {"conditioning": pos, "latent": ["enc%d" % i, 0]}}
    g["rn%d" % i] = {"class_type": "ReferenceLatent", "inputs": {"conditioning": neg, "latent": ["enc%d" % i, 0]}}
    pos, neg = ["rp%d" % i, 0], ["rn%d" % i, 0]
g["guider"] = {"class_type": "CFGGuider", "inputs": {"model": ["unet", 0], "positive": pos, "negative": neg, "cfg": 1}}
g["sample"] = {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["noise", 0], "guider": ["guider", 0], "sampler": ["sampler", 0], "sigmas": ["sigmas", 0], "latent_image": ["latent", 0]}}
g["decode"] = {"class_type": "VAEDecode", "inputs": {"samples": ["sample", 0], "vae": ["vae", 0]}}
g["save"] = {"class_type": "SaveImage", "inputs": {"images": ["decode", 0], "filename_prefix": "coronary/" + a.name}}
run(g)
