# Kaggle GPU job: anima um quadro com Wan2.2 TI2V-5B. Entrada embutida em base64.
import base64, io, json, time, os, torch
from PIL import Image
from diffusers import WanImageToVideoPipeline, AutoencoderKLWan
from diffusers.utils import export_to_video
JOBS = json.loads(r'''__JOBS__''')
mid = "Wan-AI/Wan2.2-TI2V-5B-Diffusers"
t0 = time.time()
vae = AutoencoderKLWan.from_pretrained(mid, subfolder="vae", torch_dtype=torch.float32)
pipe = WanImageToVideoPipeline.from_pretrained(mid, vae=vae, torch_dtype=torch.float16)
pipe.enable_model_cpu_offload()
print("load", time.time() - t0, flush=True)
os.makedirs("/kaggle/working/clips", exist_ok=True)
NEG = "photorealistic, realistic humans, deformed, extra limbs, morphing, melting, blurry, text, watermark, static, frozen"
for j in JOBS:
    img = Image.open(io.BytesIO(base64.b64decode(j["image"]))).convert("RGB").resize((j["w"], j["h"]))
    t = time.time()
    frames = pipe(image=img, prompt=j["prompt"], negative_prompt=NEG, height=j["h"], width=j["w"],
                  num_frames=j["frames"], num_inference_steps=j.get("steps", 30), guidance_scale=5.0).frames[0]
    export_to_video(frames, f"/kaggle/working/clips/{j['name']}.mp4", fps=24)
    print("clip", j["name"], round(time.time() - t), "s", flush=True)
