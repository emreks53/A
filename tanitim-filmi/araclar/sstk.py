#!/usr/bin/env python3
"""Shutterstock helper for the Kenz video footage/music scouts.

Auth is injected by the session proxy: plain HTTPS calls to api.shutterstock.com work.
All commands are read-only (search / preview download). NEVER call a /licenses endpoint.

Usage:
  sstk.py vsearch "<query>" [--n 40] [--page 1] [--sort relevance|popular|newest] [--dmin 5] [--dmax 60]
      -> prints a table of API-collection videos (id, duration, aspect, description) and caches metadata
         (every API call is counted in a shared ledger: at most 85 per trailing hour; use --n 100 to get more per call)
  sstk.py budget                       -> how many API requests were made in the last hour
  sstk.py vdl <id> [<id> ...]          -> download preview mp4(s) of API-collection ids
  sstk.py vdl-url <id> <preview_url>   -> download a preview found through the MCP search tool
  sstk.py sheet <out.jpg> <id> [<id> ...] [--frames 5]
      -> contact sheet, one row per clip, N evenly spaced frames, labelled with id and timestamps
  sstk.py info <id>                    -> duration / resolution / fps of a downloaded preview
  sstk.py asearch "<query>" [--n 30] [--page 1] [--dmin 50] [--dmax 120] [--bpm-min 80] [--bpm-max 140]
                  [--mood "Epic / Orchestral"] [--genre "..."] [--sort score|ranking_all|freshness|bpm|duration]
      -> prints music tracks (id, bpm, duration, title, moods, genres, instruments, description)
  sstk.py adl <id> [<id> ...]          -> download preview mp3(s)
"""
import argparse, json, os, subprocess, sys, time, urllib.parse, urllib.request

WORK = os.environ.get("KENZ_CALISMA") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREV = os.path.join(WORK, "footage", "previews")
META = os.path.join(WORK, "footage", "meta")
MUSIC = os.path.join(WORK, "music", "previews")
API = "https://api.shutterstock.com/v2"
for d in (PREV, META, MUSIC):
    os.makedirs(d, exist_ok=True)


LEDGER = os.path.join(WORK, "footage", "api_istek.log")
HOURLY_CAP = int(os.environ.get("SSTK_SAATLIK_SINIR", "85"))   # the account allows 100 API requests per hour, shared


def _budget():
    """Shared request ledger: every API call (not CDN downloads) is logged; refuse when the trailing hour is full."""
    import fcntl
    now = time.time()
    with open(LEDGER, "a+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        ts = [float(x) for x in f.read().split() if x.strip()]
        ts = [t for t in ts if now - t < 3600]
        if len(ts) >= HOURLY_CAP:
            wait = int(3600 - (now - min(ts))) + 5
            fcntl.flock(f, fcntl.LOCK_UN)
            raise SystemExit(f"API BUDGET: {len(ts)} requests in the last hour (cap {HOURLY_CAP}). "
                             f"Do not retry for about {wait // 60 + 1} min; work on the previews you already have.")
        ts.append(now)
        f.seek(0)
        f.truncate()
        f.write("\n".join(f"{t:.1f}" for t in ts) + "\n")
        fcntl.flock(f, fcntl.LOCK_UN)
    return len(ts)


def _get(url, params=None, tries=5):
    if params:
        url = url + "?" + urllib.parse.urlencode(params, doseq=True)
    if "api.shutterstock.com" in url:
        _budget()
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "stock-scout/1.0", "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            last = e
            if e.code in (429, 500, 502, 503, 504):
                time.sleep(2 + 3 * i)
                continue
            body = e.read().decode("utf-8", "ignore")[:300]
            raise SystemExit(f"HTTP {e.code} for {url}: {body}")
        except Exception as e:  # network hiccup
            last = e
            time.sleep(2 + 2 * i)
    raise SystemExit(f"failed after retries: {url}: {last}")


def _download(url, path, tries=4):
    if os.path.exists(path) and os.path.getsize(path) > 10000:
        return path
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "stock-scout/1.0"})
            with urllib.request.urlopen(req, timeout=120) as r, open(path + ".part", "wb") as f:
                f.write(r.read())
            os.replace(path + ".part", path)
            return path
        except Exception as e:
            time.sleep(2 + 2 * i)
            err = e
    raise SystemExit(f"download failed: {url}: {err}")


def _meta_path(vid):
    return os.path.join(META, f"{vid}.json")


def vsearch(a):
    params = {"query": a.query, "per_page": a.n, "page": a.page, "sort": a.sort, "aspect_ratio": "16_9"}
    if a.dmin:
        params["duration_from"] = a.dmin
    if a.dmax:
        params["duration_to"] = a.dmax
    d = _get(f"{API}/videos/search", params)
    print(f"# query={a.query!r} total={d.get('total_count')} page={a.page} shown={len(d.get('data', []))}")
    for x in d.get("data", []):
        m = {"id": str(x["id"]), "source": "api", "api_licensable": True, "duration": x.get("duration"),
             "aspect": x.get("aspect"), "description": x.get("description", ""),
             "preview_mp4": x.get("assets", {}).get("preview_mp4", {}).get("url"),
             "thumb": x.get("assets", {}).get("thumb_jpg", {}).get("url"), "url": x.get("url"),
             "has_model_release": x.get("has_model_release")}
        with open(_meta_path(m["id"]), "w") as f:
            json.dump(m, f)
        have = "*" if os.path.exists(os.path.join(PREV, m["id"] + ".mp4")) else " "
        print(f"{have}{m['id']:>11} {str(m['duration']):>5}s  {m['description'][:110]}")
    time.sleep(0.7)


def budget(a):
    now = time.time()
    ts = [float(x) for x in open(LEDGER).read().split()] if os.path.exists(LEDGER) else []
    ts = [t for t in ts if now - t < 3600]
    print(f"API requests in the last hour: {len(ts)} of {HOURLY_CAP}" + (f"; oldest expires in {int(3600 - (now - min(ts))) // 60 + 1} min" if ts else ""))


def vdl(a):
    for vid in a.ids:
        mp = _meta_path(vid)
        if os.path.exists(mp):
            m = json.load(open(mp))
        else:
            x = _get(f"{API}/videos/{vid}")
            m = {"id": str(vid), "source": "api", "api_licensable": True, "duration": x.get("duration"),
                 "aspect": x.get("aspect"), "description": x.get("description", ""),
                 "preview_mp4": x.get("assets", {}).get("preview_mp4", {}).get("url"), "url": x.get("url")}
            json.dump(m, open(mp, "w"))
        if not m.get("preview_mp4"):
            print(f"{vid}: no preview url")
            continue
        p = _download(m["preview_mp4"], os.path.join(PREV, f"{vid}.mp4"))
        print(f"{vid}: {os.path.getsize(p)//1024} KB  {_probe(p)}")


def vdl_url(a):
    mp = _meta_path(a.id)
    m = json.load(open(mp)) if os.path.exists(mp) else {"id": str(a.id)}
    m.update({"source": m.get("source", "mcp"), "preview_mp4": a.url})
    if "api_licensable" not in m:
        # is this id inside the API collection (licensable through the API)?
        try:
            req = urllib.request.Request(f"{API}/videos/{a.id}", headers={"Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as r:
                x = json.loads(r.read().decode())
            m["api_licensable"] = True
            m.setdefault("duration", x.get("duration"))
            m.setdefault("description", x.get("description", ""))
        except Exception:
            m["api_licensable"] = False
    json.dump(m, open(mp, "w"))
    p = _download(a.url, os.path.join(PREV, f"{a.id}.mp4"))
    print(f"{a.id}: {os.path.getsize(p)//1024} KB  {_probe(p)}  api_licensable={m['api_licensable']}")


def _probe(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,r_frame_rate:format=duration", "-of", "json", p],
                         capture_output=True, text=True).stdout
    try:
        j = json.loads(out)
        s = j["streams"][0]
        num, den = s["r_frame_rate"].split("/")
        return {"w": s["width"], "h": s["height"], "fps": round(float(num) / float(den), 2),
                "dur": round(float(j["format"]["duration"]), 2)}
    except Exception:
        return {}


def info(a):
    p = os.path.join(PREV, f"{a.id}.mp4")
    m = json.load(open(_meta_path(a.id))) if os.path.exists(_meta_path(a.id)) else {}
    print(json.dumps({"probe": _probe(p), "meta": m}, ensure_ascii=False, indent=1))


def sheet(a):
    from PIL import Image, ImageDraw
    tw, th = 320, 180
    rows = []
    for vid in a.ids:
        p = os.path.join(PREV, f"{vid}.mp4")
        if not os.path.exists(p):
            print(f"{vid}: preview missing, run vdl first")
            continue
        pr = _probe(p)
        dur = pr.get("dur", 0) or 1
        row = Image.new("RGB", (tw * a.frames, th + 16), (0, 0, 0))
        dr = ImageDraw.Draw(row)
        for i in range(a.frames):
            t = dur * (i + 0.5) / a.frames
            tmp = f"/tmp/_sstk_{os.getpid()}_{vid}_{i}.jpg"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", p, "-frames:v", "1",
                            "-vf", f"scale={tw}:{th}:force_original_aspect_ratio=decrease,pad={tw}:{th}:(ow-iw)/2:(oh-ih)/2",
                            tmp])
            if os.path.exists(tmp):
                row.paste(Image.open(tmp), (i * tw, 16))
                os.remove(tmp)
            dr.text((i * tw + 4, 2), f"{vid}  t={t:.1f}s / {dur:.1f}s", fill=(255, 255, 0))
        rows.append(row)
    if not rows:
        return
    out = Image.new("RGB", (tw * a.frames, sum(r.height for r in rows)))
    y = 0
    for r in rows:
        out.paste(r, (0, y))
        y += r.height
    out.save(a.out, quality=82)
    print(f"wrote {a.out} {out.size} rows={len(rows)}")


def asearch(a):
    params = {"query": a.query, "per_page": a.n, "page": a.page, "view": "full", "sort": a.sort}
    if a.dmin:
        params["duration_from"] = a.dmin
    if a.dmax:
        params["duration_to"] = a.dmax
    if a.bpm_min:
        params["bpm_from"] = a.bpm_min
    if a.bpm_max:
        params["bpm_to"] = a.bpm_max
    if a.mood:
        params["moods"] = a.mood
    if a.genre:
        params["genre"] = a.genre
    if not a.query:
        params.pop("query")
    d = _get(f"{API}/audio/search", params)
    print(f"# query={a.query!r} total={d.get('total_count')} shown={len(d.get('data', []))}")
    os.makedirs(os.path.join(WORK, "music", "meta"), exist_ok=True)
    for x in d.get("data", []):
        m = {k: x.get(k) for k in ("id", "title", "bpm", "duration", "genres", "moods", "instruments",
                                   "is_instrumental", "vocal_description", "description")}
        m["preview_mp3"] = x.get("assets", {}).get("preview_mp3", {}).get("url")
        m["url"] = x.get("url") or f"https://www.shutterstock.com/music/track-{x.get('id')}"
        json.dump(m, open(os.path.join(WORK, "music", "meta", f"{m['id']}.json"), "w"), ensure_ascii=False)
        print(f"{m['id']:>9} bpm={str(m['bpm']):>4} dur={str(m['duration']):>4}s instr={m['is_instrumental']} | {m['title']} | "
              f"moods={m['moods']} | genres={(m['genres'] or [])[:4]} | instr={(m['instruments'] or [])[:8]}\n"
              f"          {(m['description'] or '')[:220]}")
    time.sleep(0.7)


def adl(a):
    for aid in a.ids:
        mp = os.path.join(WORK, "music", "meta", f"{aid}.json")
        if os.path.exists(mp):
            url = json.load(open(mp)).get("preview_mp3")
        else:
            url = f"https://ak.picdn.net/shutterstock/audio/{aid}/preview/preview.mp3"
        p = _download(url, os.path.join(MUSIC, f"{aid}.mp3"))
        print(f"{aid}: {os.path.getsize(p)//1024} KB -> {p}")


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("vsearch"); s.add_argument("query"); s.add_argument("--n", type=int, default=40)
    s.add_argument("--page", type=int, default=1); s.add_argument("--sort", default="relevance")
    s.add_argument("--dmin", type=int); s.add_argument("--dmax", type=int); s.set_defaults(fn=vsearch)
    s = sp.add_parser("budget"); s.set_defaults(fn=budget)
    s = sp.add_parser("vdl"); s.add_argument("ids", nargs="+"); s.set_defaults(fn=vdl)
    s = sp.add_parser("vdl-url"); s.add_argument("id"); s.add_argument("url"); s.set_defaults(fn=vdl_url)
    s = sp.add_parser("sheet"); s.add_argument("out"); s.add_argument("ids", nargs="+")
    s.add_argument("--frames", type=int, default=5); s.set_defaults(fn=sheet)
    s = sp.add_parser("info"); s.add_argument("id"); s.set_defaults(fn=info)
    s = sp.add_parser("asearch"); s.add_argument("query", nargs="?", default=""); s.add_argument("--n", type=int, default=30)
    s.add_argument("--page", type=int, default=1); s.add_argument("--dmin", type=int); s.add_argument("--dmax", type=int)
    s.add_argument("--bpm-min", type=int, dest="bpm_min"); s.add_argument("--bpm-max", type=int, dest="bpm_max")
    s.add_argument("--mood"); s.add_argument("--genre"); s.add_argument("--sort", default="score"); s.set_defaults(fn=asearch)
    s = sp.add_parser("adl"); s.add_argument("ids", nargs="+"); s.set_defaults(fn=adl)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
