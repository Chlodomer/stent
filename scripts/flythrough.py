"""Fly-through video with LTX 2.5, pinned to keyframes rendered along the real Blender camera path.

  python flythrough.py --keys 0:coronary/styled/key_001_00001_.png 40:coronary/styled/key_041_00001_.png ... --frames 289 --name main_fly

Each key is frame_index:image, the image path inside ComfyUI/input. Output lands in ComfyUI/output/coronary/ as mp4.
"""
import argparse
from comfy import run

PROMPT = ("Photorealistic cinematic medical visualization filmed by a tiny camera travelling straight down the inside of a coronary artery at a constant slow speed. "
          "The camera glides forward along the centre of the vessel toward a metal stent, passes through its polished silver wire rings one after another, "
          "passes the round opening of a side branch on the left, and continues into the empty vessel beyond. "
          "The stent is rigid metal pressed against the wall: its zig-zag rings keep their shape and only grow larger as the camera approaches and passes them. "
          "The vessel wall is wet glossy pink-red tissue with fine folds; highlights slide over it as the light travels with the camera. "
          "One continuous smooth shot, no cuts, no shake, no morphing. "
          "Sound: a low muffled underwater whoosh of flowing blood and a slow, deep, distant heartbeat. No speech, no music.")

ap = argparse.ArgumentParser()
ap.add_argument("--keys", nargs="+", required=True)
ap.add_argument("--prompt", default=PROMPT)
ap.add_argument("--frames", type=int, default=289)
ap.add_argument("--name", default="main_fly")
ap.add_argument("--seed", type=int, default=31)
ap.add_argument("--width", type=int, default=1280)
ap.add_argument("--height", type=int, default=704)
ap.add_argument("--fps", type=int, default=24)
ap.add_argument("--strength", type=float, default=0.8)
a = ap.parse_args()

g = {
    "unet": {"class_type": "UNETLoader", "inputs": {"unet_name": "ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors", "weight_dtype": "default"}},
    "vvae": {"class_type": "VAELoader", "inputs": {"vae_name": "ltx-2.5-video-vae-bf16.safetensors"}},
    "avae": {"class_type": "VAELoader", "inputs": {"vae_name": "ltx-2.5-audio-vae-bf16.safetensors"}},
    "clip": {"class_type": "CLIPLoader", "inputs": {"clip_name": "gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors", "type": "ltxv", "device": "default"}},
    "pos": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["clip", 0], "text": a.prompt}},
    "neg": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["clip", 0], "text": "cartoon, flat illustration, text, letters, labels, morphing, melting metal, extra instruments, catheter, balloon, flicker, jump cut, fade, dissolve"}},
    "cond": {"class_type": "LTXVConditioning", "inputs": {"positive": ["pos", 0], "negative": ["neg", 0], "frame_rate": a.fps}},
    "lv": {"class_type": "EmptyLTXVLatentVideo", "inputs": {"width": a.width, "height": a.height, "length": a.frames, "batch_size": 1}},
    "la": {"class_type": "LTXVEmptyLatentAudio", "inputs": {"frames_number": a.frames, "frame_rate": a.fps, "batch_size": 1, "audio_vae": ["avae", 0]}},
}
pos, neg, latent = ["cond", 0], ["cond", 1], ["lv", 0]
for i, key in enumerate(a.keys):
    idx, image = key.split(":", 1)
    g["img%d" % i] = {"class_type": "LoadImage", "inputs": {"image": image}}
    g["fit%d" % i] = {"class_type": "ImageScale", "inputs": {"image": ["img%d" % i, 0], "upscale_method": "lanczos", "width": a.width, "height": a.height, "crop": "center"}}
    g["pre%d" % i] = {"class_type": "LTXVPreprocess", "inputs": {"image": ["fit%d" % i, 0], "img_compression": 18}}
    g["guide%d" % i] = {"class_type": "LTXVAddGuide", "inputs": {"positive": pos, "negative": neg, "vae": ["vvae", 0], "latent": latent, "image": ["pre%d" % i, 0], "frame_idx": int(idx), "strength": a.strength}}
    pos, neg, latent = ["guide%d" % i, 0], ["guide%d" % i, 1], ["guide%d" % i, 2]
g.update({
    "av": {"class_type": "LTXVConcatAVLatent", "inputs": {"video_latent": latent, "audio_latent": ["la", 0]}},
    "guider": {"class_type": "LTXVDualCFGGuider", "inputs": {"model": ["unet", 0], "positive": pos, "negative": neg, "video_cfg": 1, "audio_cfg": 1}},
    "sampler": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler_ancestral"}},
    "sigmas": {"class_type": "ManualSigmas", "inputs": {"sigmas": "1.0, 0.99375, 0.9875, 0.98125, 0.975, 0.909375, 0.725, 0.421875, 0.0"}},
    "noise": {"class_type": "RandomNoise", "inputs": {"noise_seed": a.seed}},
    "sample": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["noise", 0], "guider": ["guider", 0], "sampler": ["sampler", 0], "sigmas": ["sigmas", 0], "latent_image": ["av", 0]}},
    "sep": {"class_type": "LTXVSeparateAVLatent", "inputs": {"av_latent": ["sample", 0]}},
    "crop": {"class_type": "LTXVCropGuides", "inputs": {"positive": pos, "negative": neg, "latent": ["sep", 0]}},
    "dec": {"class_type": "VAEDecodeTiled", "inputs": {"samples": ["crop", 2], "vae": ["vvae", 0], "tile_size": 512, "overlap": 64, "temporal_size": 64, "temporal_overlap": 16}},
    "adec": {"class_type": "LTXVAudioVAEDecode", "inputs": {"samples": ["sep", 1], "audio_vae": ["avae", 0]}},
    "vid": {"class_type": "CreateVideo", "inputs": {"images": ["dec", 0], "audio": ["adec", 0], "fps": a.fps}},
    "save": {"class_type": "SaveVideo", "inputs": {"video": ["vid", 0], "filename_prefix": "coronary/" + a.name, "format": "auto", "codec": "auto"}},
})
run(g, timeout=3000)
