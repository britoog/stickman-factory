# Kaggle GPU job: gera cenarios com SDXL. PROMPTS e injetado pelo orquestrador.
import json, os, torch
from diffusers import StableDiffusionXLPipeline
PROMPTS = json.loads(r'''__PROMPTS__''')
STYLE = ", stylized 3D render, cozy video game environment, unreal engine 5, pixar-like lighting, vibrant saturated colors, clean shapes, highly detailed, sharp focus, no people, empty scene"
NEG = "people, person, human, character, animal, text, watermark, logo, blurry, lowres, deformed, photo grain"
pipe = StableDiffusionXLPipeline.from_pretrained("stabilityai/stable-diffusion-xl-base-1.0", torch_dtype=torch.float16, variant="fp16", use_safetensors=True).to("cuda")
os.makedirs("/kaggle/working/bg", exist_ok=True)
for name, prompt in PROMPTS.items():
    for seed in (1, 2):
        g = torch.Generator("cuda").manual_seed(seed)
        img = pipe(prompt + STYLE, negative_prompt=NEG, width=768, height=1344, num_inference_steps=30, guidance_scale=6.5, generator=g).images[0]
        img.save(f"/kaggle/working/bg/{name}_{seed}.png")
        print("ok", name, seed, flush=True)
