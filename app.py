"""HTTP endpoint for the fresher job feed.

Run:  python app.py          (then http://127.0.0.1:5000/jobs?city=Pune&q=analyst)
GET /jobs?city=Pune&q=analyst -> JSON list, newest first (fresher-only by default).
Optional: fresher_only=0 to include experienced posts.
"""
import os

from flask import Flask, jsonify, request, send_from_directory

from jobfeed.feed import load, search

app = Flask(__name__)

DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "jobs.json")
JOBS = load(DATA_PATH)


@app.get("/jobs")
def jobs():
    fresher_only = request.args.get("fresher_only", "1") not in ("0", "false", "no")
    results = search(
        JOBS,
        city=request.args.get("city") or None,
        role_contains=request.args.get("q") or None,
        fresher_only=fresher_only,
    )
    return jsonify(results)


@app.get("/")
def index():
    base = os.path.dirname(os.path.abspath(__file__))
    return send_from_directory(base, "index.html")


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


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
