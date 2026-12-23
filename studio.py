#!/usr/bin/env python3
"""Local planning toolkit for reward-based short-form video campaigns."""
import argparse
import datetime as dt
import json
import math
from decimal import Decimal
from pathlib import Path
import sys
import re

class Invalid(ValueError):
    pass

def need(condition, message):
    if not condition:
        raise Invalid(message)

def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result

def load(path):
    need(Path(path).stat().st_size <= 1024 * 1024, "JSON file exceeds 1 MiB")
    with open(path, encoding="utf-8") as file:
        data = json.load(file, object_pairs_hook=unique_keys)
    need(isinstance(data, dict), f"{path}: expected JSON object")
    return data

def field(obj, key, typ):
    value = obj.get(key)
    need(type(value) is typ, f"{key}: expected {typ.__name__}")
    return value

def number(obj, key, minimum=0, maximum=None):
    value = obj.get(key)
    need(type(value) in (int, float) and math.isfinite(value) and value >= minimum
         and (maximum is None or value <= maximum), f"{key}: invalid number or range")
    return value

def sequence(obj, key, empty=False):
    items = field(obj, key, list)
    need((empty or bool(items)) and all(type(x) is str and x.strip() for x in items),
         f"{key}: expected list of non-empty strings")
    return items

def iso(value):
    need(type(value) is str, "expected timezone-aware ISO-8601 datetime")
    try:
        timestamp = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise Invalid("invalid ISO-8601 datetime") from exc
    need(timestamp.tzinfo is not None, "datetime must include timezone")
    return timestamp

def campaign(path):
    c = load(path)
    for key in ("name", "rules_reference", "language", "currency"):
        need(field(c, key, str).strip(), f"{key}: empty")
    platforms = sequence(c, "platforms")
    source = sequence(c, "source_rights")
    need(set(source) <= {"owned", "licensed", "campaign_authorized"}, "unknown source rights")
    for key in ("allow_generated_video", "allow_generated_audio", "allow_clipping",
                "require_commercial_disclosure", "require_ai_disclosure"):
        field(c, key, bool)
    for key in ("required_hashtags", "required_mentions", "audience_countries"):
        sequence(c, key, empty=True)
    need(all(re.fullmatch(r"#[\w]+", tag) for tag in c["required_hashtags"]), "invalid hashtag")
    if "first_required_hashtag" in c:
        need(field(c,"first_required_hashtag",str) in c["required_hashtags"], "first_required_hashtag must be a required hashtag")
    if "submission_window_minutes" in c:
        number(c,"submission_window_minutes",minimum=1,maximum=10080)
    for key in ("min_account_followers","min_account_age_days"):
        if key in c:
            need(type(c[key]) is int and c[key]>=0, key+": expected nonnegative integer")
    need(all(re.fullmatch(r"@[\w.]+", tag) for tag in c["required_mentions"]), "invalid mention")
    need(all(re.fullmatch(r"[A-Z]{2}", country) for country in c["audience_countries"]),
         "audience_countries: use two-letter country codes")
    min_share = number(c, "min_audience_share", maximum=1)
    need(not min_share or c["audience_countries"], "audience share requires specified countries")
    lower = number(c, "min_duration", minimum=0.1)
    number(c, "max_duration", minimum=lower, maximum=3600)
    start, end = iso(c.get("active_from")), iso(c.get("active_until"))
    need(start < end <= iso(c.get("submission_deadline")), "invalid campaign window")
    number(c, "rate_per_1000")
    number(c, "fee_fraction", maximum=1)
    minimum_views = number(c, "minimum_eligible_views")
    need(int(minimum_views) == minimum_views, "minimum_eligible_views must be integer")
    number(c, "minimum_payout")
    if c.get("maximum_payout") is not None:
        number(c, "maximum_payout", minimum=c["minimum_payout"])
    return c

def production(c, b, now):
    need(iso(c["active_from"]) <= now <= iso(c["active_until"]), "campaign outside active window")
    need(now <= iso(c["submission_deadline"]), "submission window closed")
    need(field(b, "platform", str) in c["platforms"], "platform not eligible")
    need(field(b, "language", str) == c["language"], "language not eligible")
    need(field(b, "source_rights", str) in c["source_rights"], "source rights not allowed")
    need(field(b, "rights_attested", bool), "creator must attest source rights")
    need(not field(b, "generated_audio", bool) or c["allow_generated_audio"], "AI audio prohibited")
    need(not field(b, "generated_video", bool) or c["allow_generated_video"], "AI video prohibited")
    need(c["min_duration"] <= number(b, "duration") <= c["max_duration"], "duration not eligible")
    if "audience_share" in b:
        need(number(b, "audience_share", maximum=1) >= c["min_audience_share"],
             "audience share below minimum")
    for rule, value in (("min_account_followers","account_followers"),("min_account_age_days","account_age_days")):
        if rule in c and c[rule]>0:
            need(type(b.get(value)) is int and b[value]>=c[rule], value+": declared value missing or below campaign minimum")

def generate(c, b, now):
    production(c,b,now)
    need(b["generated_video"], "generation plan requires generated_video=true")
    provider = field(b, "provider", str)
    need(provider in {"generic", "muse", "flow", "gemini"}, "unsupported provider")
    number(b, "authorized_credits")
    number(b, "max_new_spend", maximum=0)
    hook = field(b, "hook", str)
    need(hook.strip(), "hook: empty")
    message = field(b, "message", str)
    need(message.strip(), "message: empty")
    shots = field(b, "shots", list)
    need(1 <= len(shots) <= 20, "expected 1–20 shots")
    need(all(isinstance(x, dict) for x in shots), "invalid shot")
    duration = b["duration"]
    need(abs(sum(number(x,"seconds",minimum=0.1) for x in shots)-duration)<0.001,
         "shot durations must sum to target duration")
    prompts, timeline, elapsed = [], [], 0
    for i, shot in enumerate(shots, 1):
        scene = field(shot,"visual",str)
        camera = field(shot,"camera",str)
        narrative = field(shot,"narration",str)
        need(scene.strip() and camera.strip(), "shot visual and camera must be nonempty")
        time = shot["seconds"]
        timeline.append({"start":round(elapsed,3),"end":round(elapsed+time,3),
                         "visual":scene,"camera":camera,"narration":narrative})
        base = f"Vertical 9:16. {time:g} seconds. Shot {i}: {scene}. Camera: {camera}. Natural lighting, temporal continuity, no random text or logos, no misleading product demonstrations."
        hints = {
            "generic": "Use the supplied shot description and maintain visual continuity.",
            "muse": "Use as a single shot brief; verify selected model and displayed credit estimate before generating.",
            "flow": "Use as a scene prompt; keep matching keyframes/subject references across shots if supported by the selected model.",
            "gemini": "Submit as a scene request; check the available video model, supported duration and credit limits in the interface."
        }
        prompts.append({"shot":i,"prompt":base+" "+hints[provider]})
        elapsed += time
    return {"type":"generation-plan","campaign":c["name"],"provider":provider,
            "hook":hook,"message":message,"script":[s["narration"] for s in timeline],
            "storyboard":timeline,"prompts":prompts,
            "audio_note":"Use only licensed/owned audio. No synthetic audio." if not b["generated_audio"] else "Verify rights and voice consent.",
            "caption_requirements":caption_requirements(c,b),"authorized_credits":b["authorized_credits"],
            "checks":["Verify actual credit cost and supported settings before generation; no purchases.",
                      "Compare reference structure, not proprietary creative assets or identities.",
                      "Review rendered frames, audio, claims and rights; add required disclosures.",
                      "No media generated or uploaded by this plan."]}

def caption_requirements(c,b):
    return {"hashtags":c["required_hashtags"],"mentions":c["required_mentions"],
            "commercial_disclosure":c["require_commercial_disclosure"],
            "ai_disclosure":(b["generated_video"] or b["generated_audio"]) and c["require_ai_disclosure"]}

def safe_path(root, relative):
    need(type(relative) is str and relative and not Path(relative).is_absolute(), "use non-empty relative paths")
    need(".." not in Path(relative).parts, "path traversal forbidden")
    path = (root / relative).resolve()
    need(path.is_relative_to(root), "path leaves manifest directory")
    return path

def clip_seconds(obj, key, minimum, maximum):
    value = number(obj,key,minimum=minimum,maximum=maximum)
    need(Decimal(str(value)).as_tuple().exponent >= -3, key + ": millisecond precision required")
    return value

def clipping(c,b,now,output):
    need(c["allow_clipping"], "clipping prohibited")
    production(c,b,now)
    need(not b["generated_video"], "clipping plan requires generated_video=false")
    clips = field(b,"clips",list)
    need(1 <= len(clips) <= 100 and all(isinstance(x,dict) for x in clips), "expected 1–100 clips")
    root = Path(output).resolve().parent
    need(root.is_dir(), "manifest directory must exist")
    seen=set()
    commands=[]
    total=0
    for clip in clips:
        input_name, output_name = field(clip,"input",str),field(clip,"output",str)
        src,dest = safe_path(root,input_name),safe_path(root,output_name)
        need(not (root / output_name).is_symlink(), "symlink output forbidden")
        need(src.is_file() and src.suffix.lower() in {".mp4",".mov",".webm",".mkv"}, "source must be local video")
        need(dest.parent.is_dir() and dest.suffix.lower()==".mp4" and not dest.exists(), "destination must be new MP4 in existing directory")
        need(src!=dest and dest not in seen and dest!=Path(output).resolve(), "duplicate or conflicting output")
        seen.add(dest)
        duration=clip_seconds(clip,"duration",c["min_duration"],min(600,c["max_duration"]))
        need(b["duration"] == duration, "clip durations must match candidate duration")
        mode=field(clip,"mode",str)
        need(mode in {"crop","fit"}, "mode must be crop or fit")
        size=field(clip,"size",int)
        need(size in {720,1080}, "size must be 720 or 1080")
        commands.append({"input":input_name,"output":output_name,"start":clip_seconds(clip,"start",0,86400),
                         "duration":duration,"mode":mode,"size":size})
        total+=duration
    need(total<=3600, "total batch duration exceeds 3600 seconds")
    return {"clips":commands}

def check_post(c,b,now):
    # Production can be valid before campaign closure even when submission follows it.
    posted=iso(b["post_time"]) if "post_time" in b else now
    production(c,b,posted)
    need(now<=iso(c["submission_deadline"]), "submission window closed")
    if "post_time" in b:
        posted=iso(b["post_time"])
        need(iso(c["active_from"])<=posted<=now and posted<=iso(c["active_until"]), "post time outside active window")
    if "submitted_at" in b:
        submitted=iso(b["submitted_at"])
        need("post_time" in b and iso(b["post_time"])<=submitted<=now and submitted<=iso(c["submission_deadline"]), "invalid submission time")
        if "submission_window_minutes" in c:
            need((submitted-posted).total_seconds()<=c["submission_window_minutes"]*60, "submission exceeds allowed time after publication")
    elif "post_time" in b and "submission_window_minutes" in c:
        need((now-posted).total_seconds()<=c["submission_window_minutes"]*60, "submission window elapsed")
    caption=field(b,"caption",str)
    required=caption_requirements(c,b)
    tag_order=re.findall(r"(?<![\w#])#[\w]+",caption)
    tags=set(tag_order)
    if "first_required_hashtag" in c:
        need(tag_order and tag_order[0]==c["first_required_hashtag"], "first required hashtag is not first in caption")
    mentions=set(re.findall(r"(?<![\w@])@[\w.]+",caption))
    need(set(required["hashtags"]) <= tags,"missing required hashtag")
    need(set(required["mentions"]) <= mentions,"missing required mention")
    need(not required["commercial_disclosure"] or field(b,"commercial_disclosure_enabled",bool), "commercial disclosure not enabled")
    need(not required["ai_disclosure"] or field(b,"ai_disclosure_enabled",bool), "AI disclosure not enabled")
    return {"checks_passed":True,"submission_status":"declared checked" if "submitted_at" in b else "not submitted/verified",
            "audience_status":"attested" if "audience_share" in b else "not measured",
            "warnings":["Input metadata only; inspect the actual video, account and live campaign rules.",
                        "No acceptance, earnings, rights or publish action verified."]}

def roi(c,b):
    raw=field(b,"raw_views",int)
    need(raw>=0,"raw_views must be nonnegative")
    eligible=b.get("eligible_views")
    if eligible is not None:
        need(type(eligible) is int and 0<=eligible<=raw,"eligible_views: invalid count")
    cost=Decimal(str(number(b,"cost")))
    hours=Decimal(str(number(b,"hours")))
    rate=Decimal(str(c["rate_per_1000"]))
    fee=Decimal(str(c["fee_fraction"]))
    threshold=Decimal(str(c["minimum_payout"]))
    estimate=None
    status=field(b,"status",str)
    need(status in {"draft","submitted","rejected","accepted","paid"}, "unknown payout status")
    if eligible is not None:
        estimate=rate*eligible/1000
        if eligible<c["minimum_eligible_views"] or estimate<threshold:
            estimate=Decimal(0)
        if c.get("maximum_payout") is not None:
            estimate=min(estimate, Decimal(str(c["maximum_payout"])))
        estimate*=1-fee
    def actual(key, allowed):
        if key not in b:
            return None
        need(status in allowed, f"{key} incompatible with status")
        return Decimal(str(number(b,key)))
    approved=actual("approved_net_amount",{"accepted","paid"})
    paid=actual("paid_net_amount",{"paid"})
    if approved is not None and paid is not None:
        need(paid<=approved,"paid amount exceeds approved amount")
    def cash(v):
        return None if v is None else str(v.quantize(Decimal("0.01")))
    return {"currency":c["currency"],"status":status,"raw_views":raw,"eligible_views":eligible,
            "modeled_net_if_accepted":cash(estimate),"approved_net_amount":cash(approved),
            "paid_net_amount":cash(paid),"cost":cash(cost),
            "realized_profit":cash(paid-cost if paid is not None else None),
            "realized_profit_per_hour":cash((paid-cost)/hours if paid is not None and hours else None),
            "realized_roi_percent":cash((paid-cost)/cost*100 if paid is not None and cost else None),
            "note":"Illustrative model; paid amount must be independently confirmed. Thresholds, fees and caps may use other campaign-specific definitions."}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--as-of", help="ISO datetime; default current UTC")
    sub=p.add_subparsers(dest="command",required=True)
    for action in ("validate","prompt","plan-clips","check-post","roi"):
        cmd=sub.add_parser(action)
        cmd.add_argument("campaign")
        if action!="validate":
            cmd.add_argument("candidate")
        if action=="plan-clips":
            cmd.add_argument("manifest")
    args=p.parse_args(argv)
    try:
        now=iso(args.as_of) if args.as_of else dt.datetime.now(dt.timezone.utc)
        c=campaign(args.campaign)
        if args.command=="validate":
            result={"campaign":c["name"],"valid":True,"active":iso(c["active_from"])<=now<=iso(c["active_until"]),
                    "warning":"Schema validated; verify live campaign rules independently."}
        else:
            b=load(args.candidate)
            if args.command=="prompt": result=generate(c,b,now)
            elif args.command=="check-post": result=check_post(c,b,now)
            elif args.command=="roi": result=roi(c,b)
            else:
                result=clipping(c,b,now,args.manifest)
                with open(args.manifest,"x",encoding="utf-8") as file:
                    json.dump(result,file,indent=2,ensure_ascii=False)
                    file.write("\n")
                result={"manifest":args.manifest,"clips":len(result["clips"]),"status":"planned only; review local clipper --dry-run"}
        print(json.dumps(result,indent=2,ensure_ascii=False))
        return 0
    except (Invalid,OSError,ValueError,TypeError,ArithmeticError,RecursionError) as exc:
        print(f"Error: {exc}",file=sys.stderr)
        return 2

if __name__=="__main__":
    sys.exit(main())
