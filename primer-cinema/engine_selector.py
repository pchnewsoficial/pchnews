"""Fail-closed engine selection. Pure policy; never submits generation."""
import math

def select(candidates, task="video"):
    eligible=[]; rejected={}
    for c in candidates:
        name=c["id"]
        reasons=[]
        if c.get("role")!=task: reasons.append("wrong_role")
        if c.get("ready") is not True: reasons.append("not_ready")
        if c.get("real_inference_verified") is not True: reasons.append("inference_unverified")
        if c.get("zero_cost_confirmed") is not True or type(c.get("incremental_cost")) not in (int,float) or c["incremental_cost"]!=0: reasons.append("cost_not_confirmed_zero")
        if c.get("licensed") is not True: reasons.append("license_unverified")
        if c.get("supports_requested_input") is not True: reasons.append("input_unsupported")
        scores=[c.get("quality"),c.get("speed")]
        if any(type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<=1 for v in scores): reasons.append("metrics_unverified")
        if reasons: rejected[name]=reasons
        else: eligible.append(c)
    eligible.sort(key=lambda c:(-.7*c["quality"]-.3*c["speed"],c["id"]))
    return {"selected":eligible[0]["id"] if eligible else None,"rejected":rejected,"generation_submitted":False}
