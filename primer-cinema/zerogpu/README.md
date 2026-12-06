---
title: PRIMER CINEMA LTX Lab
sdk: gradio
sdk_version: 5.49.1
app_file: app.py
---

Experimental alternative to local ComfyUI. Requires a separately authorized Hugging Face Space with confirmed free ZeroGPU allocation, platform-compatible torch/spaces, reviewed model license, and LTX_REVISION set to a verified 40-character model commit. No paid fallback. Do not deploy automatically or upload private references to a public Space. Native pilot output 288x512, 192 frames at 24 fps; final 720x1280 scaling is postproduction, not native detail. GPU time and VRAM unverified; 120s request may exceed available quota. Dependency compatibility and model inference not yet tested. API reference: https://github.com/huggingface/diffusers/blob/main/src/diffusers/pipelines/ltx/pipeline_ltx_image2video.py (inspected blob a92cc8f4d6046ff5e4f7471b7bab1aad452be579). No Space created. No video generated.
