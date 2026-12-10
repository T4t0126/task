"""Vercel serverless entry point (mirrors app.py for local dev).

Vercel turns this file into a function; vercel.json rewrites /jobs to it.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, jsonify, request, send_from_directory

from jobfeed.feed import load, search

app = Flask(__name__)

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOBS = load(os.path.join(_ROOT, "data", "jobs.json"))


@app.get("/jobs")
def jobs():
    fresher_only = request.args.get("fresher_only", "1") not in ("0", "false", "no")
    return jsonify(
        search(
            JOBS,
            city=request.args.get("city") or None,
            role_contains=request.args.get("q") or None,
            fresher_only=fresher_only,
        )
    )


@app.get("/")
def index():
    return send_from_directory(_ROOT, "index.html")


@app.get("/data/jobs.json")
def raw_jobs():
    return jsonify(JOBS)


@app.get("/api/info")
def info():
    return jsonify(
        {
            "service": "fresher job feed",
            "usage": "GET /jobs?city=Pune&q=analyst",
            "count_total": len(JOBS),
            "count_fresher": len(search(JOBS)),
        }
    )
