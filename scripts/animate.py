"""Animate a still with LTX 2.5 (image to video, with sound).

  python animate.py coronary/stent_photoreal_00001_.png "camera move and action" --name stent_fly [--seconds 8]

The image path is inside ComfyUI/input. Output lands in ComfyUI/output/coronary/ as mp4.
"""
import argparse
from comfy import run

STYLE = ("Use the provided image as the first frame. Photorealistic cinematic medical visualization filmed from inside a coronary artery, like a tiny endoscopic camera. "
         "The wet glossy pink-red vessel wall keeps its shape; highlights slide over the moist tissue as the light travels with the camera. "
         "Smooth, slow, steady motion with no cuts, no shake and no morphing. ")
SOUND = " Sound: a low muffled underwater whoosh of flowing blood and a slow, deep, distant heartbeat. No speech, no music."

ap = argparse.ArgumentParser()
ap.add_argument("image")
ap.add_argument("motion")
ap.add_argument("--name", default="clip")
ap.add_argument("--seconds", type=int, default=5)
ap.add_argument("--seed", type=int, default=31)
ap.add_argument("--width", type=int, default=1280)
ap.add_argument("--height", type=int, default=704)
ap.add_argument("--fps", type=int, default=24)
a = ap.parse_args()
length = a.seconds * a.fps + 1

g = {
    "unet": {"class_type": "UNETLoader", "inputs": {"unet_name": "ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors", "weight_dtype": "default"}},
    "vvae": {"class_type": "VAELoader", "inputs": {"vae_name": "ltx-2.5-video-vae-bf16.safetensors"}},
    "avae": {"class_type": "VAELoader", "inputs": {"vae_name": "ltx-2.5-audio-vae-bf16.safetensors"}},
    "clip": {"class_type": "CLIPLoader", "inputs": {"clip_name": "gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors", "type": "ltxv", "device": "default"}},
    "up": {"class_type": "LatentUpscaleModelLoader", "inputs": {"model_name": "ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors"}},
    "pos": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["clip", 0], "text": STYLE + a.motion + SOUND}},
    "neg": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["clip", 0], "text": "cartoon, flat illustration, text, letters, labels, morphing, melting metal, extra instruments, catheter, balloon, flicker, jump cut"}},
    "cond": {"class_type": "LTXVConditioning", "inputs": {"positive": ["pos", 0], "negative": ["neg", 0], "frame_rate": a.fps}},
    "lv": {"class_type": "EmptyLTXVLatentVideo", "inputs": {"width": a.width // 2, "height": a.height // 2, "length": length, "batch_size": 1}},
    "la": {"class_type": "LTXVEmptyLatentAudio", "inputs": {"frames_number": length, "frame_rate": a.fps, "batch_size": 1, "audio_vae": ["avae", 0]}},
    "img": {"class_type": "LoadImage", "inputs": {"image": a.image}},
    "fit": {"class_type": "ImageScale", "inputs": {"image": ["img", 0], "upscale_method": "lanczos", "width": a.width, "height": a.height, "crop": "center"}},
    "pre": {"class_type": "LTXVPreprocess", "inputs": {"image": ["fit", 0], "img_compression": 18}},
    "i1": {"class_type": "LTXVImgToVideoInplace", "inputs": {"vae": ["vvae", 0], "image": ["pre", 0], "latent": ["lv", 0], "strength": 0.7, "bypass": False}},
    "i2": {"class_type": "LTXVImgToVideoInplace", "inputs": {"vae": ["vvae", 0], "image": ["pre", 0], "latent": ["ups", 0], "strength": 1.0, "bypass": False}},
    "av1": {"class_type": "LTXVConcatAVLatent", "inputs": {"video_latent": ["i1", 0], "audio_latent": ["la", 0]}},
    "g1": {"class_type": "LTXVDualCFGGuider", "inputs": {"model": ["unet", 0], "positive": ["cond", 0], "negative": ["cond", 1], "video_cfg": 1, "audio_cfg": 1}},
    "s1": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler_ancestral"}},
    "sig1": {"class_type": "ManualSigmas", "inputs": {"sigmas": "1.0, 0.99375, 0.9875, 0.98125, 0.975, 0.909375, 0.725, 0.421875, 0.0"}},
    "n1": {"class_type": "RandomNoise", "inputs": {"noise_seed": a.seed}},
    "samp1": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["n1", 0], "guider": ["g1", 0], "sampler": ["s1", 0], "sigmas": ["sig1", 0], "latent_image": ["av1", 0]}},
    "sep1": {"class_type": "LTXVSeparateAVLatent", "inputs": {"av_latent": ["samp1", 0]}},
    "ups": {"class_type": "LTXVLatentUpsampler", "inputs": {"samples": ["sep1", 0], "upscale_model": ["up", 0], "vae": ["vvae", 0]}},
    "av2": {"class_type": "LTXVConcatAVLatent", "inputs": {"video_latent": ["i2", 0], "audio_latent": ["sep1", 1]}},
    "g2": {"class_type": "LTXVDualCFGGuider", "inputs": {"model": ["unet", 0], "positive": ["cond", 0], "negative": ["cond", 1], "video_cfg": 1, "audio_cfg": 1}},
    "sig2": {"class_type": "ManualSigmas", "inputs": {"sigmas": "0.85, 0.7250, 0.4219, 0.0"}},
    "n2": {"class_type": "RandomNoise", "inputs": {"noise_seed": a.seed + 11}},
    "samp2": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["n2", 0], "guider": ["g2", 0], "sampler": ["s1", 0], "sigmas": ["sig2", 0], "latent_image": ["av2", 0]}},
    "sep2": {"class_type": "LTXVSeparateAVLatent", "inputs": {"av_latent": ["samp2", 0]}},
    "dec": {"class_type": "VAEDecodeTiled", "inputs": {"samples": ["sep2", 0], "vae": ["vvae", 0], "tile_size": 512, "overlap": 64, "temporal_size": 64, "temporal_overlap": 16}},
    "adec": {"class_type": "LTXVAudioVAEDecode", "inputs": {"samples": ["sep2", 1], "audio_vae": ["avae", 0]}},
    "vid": {"class_type": "CreateVideo", "inputs": {"images": ["dec", 0], "audio": ["adec", 0], "fps": a.fps}},
    "save": {"class_type": "SaveVideo", "inputs": {"video": ["vid", 0], "filename_prefix": "coronary/" + a.name, "format": "auto", "codec": "auto"}},
}
run(g)
