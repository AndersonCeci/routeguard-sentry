"""Render a silent terminal-style demo from actual live subprocess output."""
import os,subprocess, pathlib, tempfile
from PIL import Image,ImageDraw,ImageFont
ROOT=pathlib.Path(__file__).parent
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
BOLD="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def render(log, path):
    img=Image.new("RGB",(1280,720),"#0D1525")
    d=ImageDraw.Draw(img)
    d.rectangle((0,0,1280,100),fill="#21395C")
    d.text((40,23),"RouteGuard  |  AI agent trace demo",font=ImageFont.truetype(BOLD,36),fill="#ECF3FA")
    d.text((42,69),"Actual local CPU model run · synthetic inventory only · no audio",font=ImageFont.truetype(FONT,18),fill="#CCDDF3")
    d.rounded_rectangle((24,120,1256,680),radius=18,fill="#111E33",outline="#405776",width=2)
    y=146
    for line in log[-20:]:
        color="#F4A6A0" if "FAIL" in line else "#88E6BE" if "PASS" in line else "#D0E5FF"
        d.text((42,y),line[:118],font=ImageFont.truetype(FONT,16),fill=color)
        y+=25
    img.save(path)
with tempfile.TemporaryDirectory() as tmp:
    p=subprocess.Popen(["bash","run.sh","--verbose","--output","demo-results.json"],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,bufsize=1)
    n=0; log=["$ bash run.sh --verbose", "Waiting for localhost model and executing the baseline and fixed agent..."]
    for _ in range(3):
        render(log,pathlib.Path(tmp)/f"{n:04d}.png");n+=1
    for line in p.stdout:
        log.append(line.rstrip())
        if not line.strip():continue
        render(log,pathlib.Path(tmp)/f"{n:04d}.png");n+=1
    assert p.wait()==0
    import json
    summary=json.load(open(ROOT/"demo-results.json"))["summary"]
    log=["Measured summary | actual run","",f"Baseline: {summary['baseline']['correct']}/8 exact; {summary['baseline']['total_tokens']} tokens; {summary['baseline']['median_latency_ms']} ms median",
         f"Fixed:    {summary['fixed']['correct']}/8 exact; {summary['fixed']['total_tokens']} tokens; {summary['fixed']['median_latency_ms']} ms median",
         "",f"Model-only fixed routing: {summary['fixed']['model_routes_correct']}/8; guard overrides: {summary['fixed']['guard_overrides']}",
         "Local SDK envelopes captured: agent spans, model spans, tool spans.",
         "Sentry-backed screenshots must be captured separately after remote ingestion.",
         "The shown outcome is measured on eight synthetic fixtures, not production data."]
    for _ in range(10):
        render(log,pathlib.Path(tmp)/f"{n:04d}.png");n+=1
    subprocess.run(["ffmpeg","-y","-framerate","2","-i",f"{tmp}/%04d.png","-c:v","libx264","-pix_fmt","yuv420p","-r","24",str(ROOT/"RouteGuard-demo.mp4")],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    print("Saved actual-run silent video with",n,"frames")
