"""Vercel serverless entry point (mirrors app.py for local dev).

Vercel turns this file into a function; vercel.json rewrites /jobs to it.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, Response, jsonify, request, send_from_directory

from jobfeed.feed import load, search

app = Flask(__name__)

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOBS = load(os.path.join(_ROOT, "data", "jobs.json"))

FALLBACK_PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Fresher Job Feed</title>
<style>
body{margin:0;font-family:system-ui,sans-serif;background:#f6f7fb;color:#14161f}
header{position:sticky;top:0;background:#fff;border-bottom:1px solid #e5e7eb;padding:14px 16px}
h1{font-size:20px;margin:0 0 4px}.sub{color:#6b7280;font-size:13px;margin:0 0 12px}
.controls{display:flex;flex-direction:column;gap:8px}
input,select{width:100%;padding:12px;border:1px solid #e5e7eb;border-radius:10px;font-size:16px}
main{padding:16px;max-width:720px;margin:0 auto}
.job{background:#fff;border:1px solid #e5e7eb;border-radius:12px;padding:14px 16px;margin-bottom:10px}
.job h2{font-size:16px;margin:0 0 2px}.company{color:#4f46e5;font-weight:600;font-size:14px}
.meta{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.tag{font-size:12px;background:#eef2ff;color:#3730a3;border-radius:999px;padding:3px 9px}
.empty{text-align:center;color:#6b7280;padding:40px 16px}a{color:#4f46e5;font-weight:600;text-decoration:none}
@media(min-width:640px){.controls{flex-direction:row}}
</style></head><body>
<header><h1>🎓 Fresher Job Feed</h1><p class="sub">Jobs accepting 0–1 years of experience.</p>
<div class="controls"><input id="q" type="search" placeholder="Search role… e.g. analyst">
<select id="city"><option value="">All cities</option></select></div></header>
<main><p id="count" style="color:#6b7280;font-size:13px"></p><div id="list">Loading…</div></main>
<script>
const q=document.getElementById("q"),city=document.getElementById("city"),list=document.getElementById("list"),count=document.getElementById("count");
let timer;
async function load(){
  const p=new URLSearchParams(); if(city.value)p.set("city",city.value); if(q.value.trim())p.set("q",q.value.trim());
  const jobs=await (await fetch("/jobs?"+p)).json();
  count.textContent=jobs.length+" fresher jobs";
  list.innerHTML=jobs.length?jobs.map(j=>'<article class="job"><h2>'+j.title+'</h2><div class="company">'+j.company+'</div><div class="meta"><span class="tag">📍 '+j.city+'</span><span class="tag">'+j.experience+'</span><span class="tag">'+j.posted_on+'</span></div><p style="margin:10px 0 0"><a href="'+j.url+'" target="_blank" rel="noopener">View job →</a></p></article>').join(""):'<p class="empty">No jobs match.</p>';
}
q.addEventListener("input",()=>{clearTimeout(timer);timer=setTimeout(load,300)});city.addEventListener("change",load);
fetch("/jobs").then(r=>r.json()).then(jobs=>{[...new Set(jobs.map(j=>j.city))].sort().forEach(c=>{const o=document.createElement("option");o.value=c;o.textContent=c;city.appendChild(o)})}).finally(load);
</script></body></html>"""


def _jobs_response():
    fresher_only = request.args.get("fresher_only", "1") not in ("0", "false", "no")
    return jsonify(
        search(
            JOBS,
            city=request.args.get("city") or None,
            role_contains=request.args.get("q") or None,
            fresher_only=fresher_only,
        )
    )


def _info_response():
    return jsonify(
        {
            "service": "fresher job feed",
            "usage": "GET /jobs?city=Pune&q=analyst",
            "count_total": len(JOBS),
            "count_fresher": len(search(JOBS)),
        }
    )


def _index_response():
    # index.html may sit next to this function when Vercel bundles it;
    # check the likely locations before falling back to the embedded page.
    here = os.path.dirname(os.path.abspath(__file__))
    for base in (_ROOT, here, os.path.join(here, ".."), os.getcwd()):
        try:
            return send_from_directory(os.path.abspath(base), "index.html")
        except Exception:
            continue
    return Response(FALLBACK_PAGE, mimetype="text/html")


@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def dispatch(path=""):
    # Vercel rewrites /jobs and /api/info to /api/index.py?__route=...
    # so check __route first, then fall back to path matching for local runs.
    route = request.args.get("__route", "")
    p = "/" + path.strip("/")
    if route == "jobs" or p.endswith("/jobs"):
        return _jobs_response()
    if route == "info" or p.endswith("/api/info") or p.endswith("/info"):
        return _info_response()
    if p.endswith("/data/jobs.json"):
        return jsonify(JOBS)
    return _index_response()
