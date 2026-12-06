"""Experimental LTX image-to-video Space; no paid API fallback."""
import os, tempfile, hashlib, json
from pathlib import Path
import gradio as gr
import spaces
import torch
from PIL import ImageOps
from diffusers import LTXImageToVideoPipeline
from diffusers.utils import export_to_video

MODEL="Lightricks/LTX-Video"
REVISION=os.environ.get("LTX_REVISION","")
if not REVISION or len(REVISION)!=40 or any(c not in "0123456789abcdef" for c in REVISION):
    raise RuntimeError("Set LTX_REVISION to a reviewed immutable model commit before launch.")
pipe=LTXImageToVideoPipeline.from_pretrained(MODEL, revision=REVISION, torch_dtype=torch.bfloat16)
pipe.vae.enable_tiling()

@spaces.GPU(duration=120)
def generate(image,prompt,seed):
    if image is None or not prompt.strip(): raise gr.Error("Reference image and prompt required")
    if not torch.cuda.is_available(): raise gr.Error("No GPU allocated")
    image=ImageOps.fit(image.convert("RGB"),(288,512))
    try:
        pipe.to("cuda")
        frames=pipe(image=image,prompt=prompt,negative_prompt="distorted face, flicker, frozen motion, deformed hands",height=512,width=288,num_frames=193,frame_rate=24,num_inference_steps=30,guidance_scale=3,decode_timestep=.05,decode_noise_scale=.025,generator=torch.Generator(device="cpu").manual_seed(int(seed))).frames[0]
        if len(frames)!=193: raise RuntimeError("Unexpected frame count")
        dest=Path(tempfile.mkdtemp(prefix="primer-"))/"scene.mp4"
        export_to_video(frames[:192],str(dest),fps=24)
        evidence={"model":MODEL,"revision":REVISION,"frames":192,"fps":24,"seconds":8,"native_resolution":[288,512],"seed":int(seed),"sha256":hashlib.sha256(dest.read_bytes()).hexdigest(),"visual_review":"pending"}
        return str(dest),evidence
    finally:
        pipe.to("cpu")
        torch.cuda.empty_cache()

demo=gr.Interface(fn=generate,inputs=[gr.Image(type="pil",label="Authorized reference"),gr.Textbox(label="Scene prompt"),gr.Number(value=42,precision=0,label="Seed")],outputs=[gr.Video(),gr.JSON()],title="PRIMER CINEMA — experimental LTX",description="Use only a verified free ZeroGPU allocation. Do not upload private references to an untrusted Space.")
if __name__=="__main__": demo.queue(default_concurrency_limit=1).launch()
