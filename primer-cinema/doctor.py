import json, shutil, subprocess, importlib.util, os, urllib.request
from pathlib import Path
root=Path(__file__).parent
def probe(cmd):
    return bool(shutil.which(cmd))
def gpu():
    if not probe("nvidia-smi"): return False
    try: return subprocess.run(["nvidia-smi","-L"],capture_output=True,timeout=5).returncode==0
    except (OSError,subprocess.TimeoutExpired): return False
def main():
    state={"ffmpeg":probe("ffmpeg"),"ffprobe":probe("ffprobe"),"blender":probe("blender"),"piper":probe("piper"),"audacity":probe("audacity"),"opencv":importlib.util.find_spec("cv2") is not None,"gpu_detected":gpu(),"comfyui_reachable":False,"neural_ready":False,"paid_fallback":False}
    try:
        with urllib.request.urlopen("http://127.0.0.1:8188/system_stats",timeout=3) as response:
            state["comfyui_reachable"]=response.status==200
    except OSError: pass
    state["reason"]="Neural readiness requires successful real model inference, not merely installation."
    print(json.dumps(state,indent=2))
if __name__=="__main__": main()
