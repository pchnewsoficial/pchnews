"""Local ComfyUI worker. Requires a trusted, already installed local model workflow."""
import argparse, json, pathlib, subprocess, time, urllib.request, urllib.parse, uuid
def request(base,path,data=None,ctype="application/json"):
    return urllib.request.urlopen(urllib.request.Request(base+path,data,{"Content-Type":ctype}),timeout=60).read()
def api(base,path,data=None):
    return json.loads(request(base,path,None if data is None else json.dumps(data).encode()))
def run(workflow,image,prompt,prompt_node,image_node,out,base="http://127.0.0.1:8188",timeout=1800):
    u=urllib.parse.urlsplit(base)
    if u.scheme!="http" or u.hostname not in ("127.0.0.1","localhost","::1") or u.username or u.password or u.path not in ("","/") or u.query or u.fragment:
        raise ValueError("Only trusted local ComfyUI; remote providers disabled")
    base=base.rstrip("/")
    graph=json.loads(pathlib.Path(workflow).read_text())
    graph[prompt_node]["inputs"]["text"]=prompt
    img=pathlib.Path(image)
    if img.suffix.lower() not in (".png",".jpg",".jpeg",".webp"): raise ValueError("Unsupported image")
    boundary=uuid.uuid4().hex
    name=uuid.uuid4().hex+img.suffix.lower()
    body=(f'--{boundary}\r\nContent-Disposition: form-data; name="image"; filename="{name}"\r\nContent-Type: application/octet-stream\r\n\r\n').encode()+img.read_bytes()+f'\r\n--{boundary}--\r\n'.encode()
    uploaded=json.loads(request(base,"/upload/image",body,"multipart/form-data; boundary="+boundary))
    graph[image_node]["inputs"]["image"]="/".join(filter(None,[uploaded.get("subfolder"),uploaded["name"]]))
    pid=api(base,"/prompt",{"prompt":graph,"client_id":str(uuid.uuid4())})["prompt_id"]
    print("Job:",pid,flush=True)
    deadline=time.monotonic()+timeout
    while time.monotonic()<deadline:
        h=api(base,"/history/"+urllib.parse.quote(pid,safe="")).get(pid)
        if h:
            if h.get("status",{}).get("status_str")!="success": raise RuntimeError("Workflow failed or incomplete")
            for node in h.get("outputs",{}).values():
                for items in node.values():
                    if not isinstance(items,list): continue
                    for item in items:
                        if not isinstance(item,dict) or item.get("type")!="output" or not item.get("filename","").lower().endswith((".mp4",".webm",".mov")): continue
                        dest=pathlib.Path(out); dest.parent.mkdir(parents=True,exist_ok=True)
                        raw=dest.with_suffix(".raw"+pathlib.Path(item["filename"]).suffix)
                        raw.write_bytes(request(base,"/view?"+urllib.parse.urlencode({k:item[k] for k in ("filename","subfolder","type") if k in item})))
                        duration=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(raw)]))
                        if duration<7.95: raise ValueError("Source too short; no freeze padding")
                        subprocess.run(["ffmpeg","-v","error","-y","-i",str(raw),"-vf","scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,setsar=1,fps=24","-t","8","-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac",str(dest)],check=True)
                        meta=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(dest)]))
                        s=next(x for x in meta["streams"] if x["codec_type"]=="video")
                        if s["width"]!=720 or s["height"]!=1280 or abs(float(meta["format"]["duration"])-8)>.1: raise RuntimeError("Output validation failed")
                        return {"job":pid,"output":str(dest),"duration":meta["format"]["duration"],"neural_provenance_verified":False}
            raise RuntimeError("No video output")
        time.sleep(3)
    raise TimeoutError(pid)
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("workflow","image","prompt","prompt-node","image-node","out"): p.add_argument("--"+k,required=True)
    p.add_argument("--base",default="http://127.0.0.1:8188")
    print(json.dumps(run(**vars(p.parse_args()))))
