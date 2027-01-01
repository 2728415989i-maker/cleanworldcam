#!/usr/bin/env python3
"""Clean, legal public-webcam helper.

Only official/public-agency webcams that are clearly intended for the public.
No private/unsecured cameras, no location detection, no IP geolocation,
no credential collection, no user-agent spoofing, no access-control bypass.
Python standard library only.
"""
import json
import random
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

USER_AGENT = "cleanworldcam/1.0 (personal public-webcam viewer)"
TIMEOUT = 20
MAX_BYTES = 8 * 1024 * 1024
SAVE_DIR = Path.home() / "worldcam-clean"

YELL_PAGE = "https://www.nps.gov/yell/learn/photosmultimedia/webcams.htm"
ARD_PAGE = "https://www.nps.gov/subjects/air/webcams.htm"


def _yell(cam_id, title, place, filename, category="national-park"):
    return {
        "id": cam_id,
        "title": title,
        "place": place,
        "category": category,
        "image_url": f"https://www.nps.gov/webcams-yell/{filename}",
        "source_page": YELL_PAGE,
        "source_name": "U.S. National Park Service (Yellowstone)",
    }


def _ard(cam_id, title, place, code):
    return {
        "id": cam_id,
        "title": title,
        "place": place,
        "category": "national-park",
        "image_url": f"https://www.nps.gov/featurecontent/ard/webcams/images/{code}large.jpg",
        "source_page": ARD_PAGE,
        "source_name": "U.S. National Park Service Air Resources Division",
    }


# Every image_url below was verified on 2027-01-01 to return HTTP 200,
# content-type image/jpeg, and JPEG magic bytes, using the honest
# User-Agent above. USGS volcano cams returned 403 to that agent and were
# deliberately excluded rather than worked around.
CAMS = [
    _yell("yellowstone-north-arch", "黄石北入口·罗斯福拱门", "Yellowstone National Park, Montana, USA", "mammoth_arch.jpg"),
    _yell("yellowstone-electric-peak", "黄石北入口·电峰", "Yellowstone National Park, Montana, USA", "mammoth_electric.jpg", "mountain"),
    _yell("yellowstone-mammoth", "黄石·猛犸温泉", "Mammoth Hot Springs, Yellowstone, USA", "mammoth_parade.jpg", "hot-spring"),
    _yell("yellowstone-washburn-ne", "黄石·沃什伯恩山东北", "Mount Washburn, Yellowstone, USA", "washburn_ne.jpg", "mountain"),
    _yell("yellowstone-washburn-sw", "黄石·沃什伯恩山南", "Mount Washburn, Yellowstone, USA", "washburn_sw.jpg", "mountain"),
    _yell("yellowstone-west-gate", "黄石西入口·出园方向", "West Entrance, Yellowstone, USA", "west_gate.jpg"),
    _yell("yellowstone-west-into", "黄石西入口·入园方向", "West Entrance, Yellowstone, USA", "west_into.jpg"),
    _yell("yellowstone-east-out", "黄石东入口·出园方向", "East Entrance, Yellowstone, USA", "east_out.jpg"),
    _yell("yellowstone-east-in", "黄石东入口·入园方向", "East Entrance, Yellowstone, USA", "east_in.jpg"),
    _ard("acadia", "阿卡迪亚国家公园", "Acadia National Park, Maine, USA", "acad"),
    _ard("grand-canyon", "大峡谷·亚瓦派角", "Grand Canyon National Park, Arizona, USA", "grca"),
    _ard("joshua-tree", "约书亚树国家公园", "Joshua Tree National Park, California, USA", "jotr"),
    _ard("mount-rainier", "雷尼尔山国家公园", "Mount Rainier National Park, Washington, USA", "mora"),
    _ard("olympic", "奥林匹克国家公园", "Olympic National Park, Washington, USA", "olym"),
    _ard("sequoia-kings", "红杉与国王峡谷国家公园", "Sequoia and Kings Canyon National Parks, California, USA", "seki"),
    _ard("shenandoah", "谢南多厄国家公园", "Shenandoah National Park, Virginia, USA", "shen"),
    _ard("yosemite", "优胜美地·龟背穹丘", "Yosemite National Park, California, USA", "yose"),
    _ard("grand-teton", "大提顿国家公园", "Grand Teton National Park, Wyoming, USA", "grte"),
    _ard("bryce-canyon", "布莱斯峡谷国家公园", "Bryce Canyon National Park, Utah, USA", "brda"),
    {
        "id": "south-pole",
        "title": "南极·阿蒙森-斯科特站",
        "place": "Amundsen-Scott South Pole Station, Antarctica",
        "category": "polar",
        "image_url": "https://gml.noaa.gov/webdata/spo/webcam/cmdlfullsize.jpg",
        "source_page": "https://gml.noaa.gov/obop/spo/livecamera.html",
        "source_name": "NOAA Global Monitoring Laboratory",
    },
]

# Live video streams (not snapshots). `look` returns the official stream
# link instead of downloading. Verified via NASA official YouTube on
# 2027-01-01. ISS orbits Earth about every 90 minutes; the view goes dark
# on the night side, which is normal.
STREAMS = [
    {
        "id": "iss-earth-hd",
        "title": "国际空间站·太空看地球（高清）",
        "place": "International Space Station, Earth orbit (~425 km)",
        "category": "space",
        "stream_url": "https://www.youtube.com/watch?v=1NnJYU17ulc",
        "source_page": "https://www.nasa.gov/iss",
        "source_name": "NASA (official YouTube stream)",
        "kind": "live-stream",
    },
    {
        "id": "iss-live",
        "title": "国际空间站直播（含舱内画面）",
        "place": "International Space Station, Earth orbit (~425 km)",
        "category": "space",
        "stream_url": "https://www.youtube.com/watch?v=zY-ep8L9KGQ",
        "source_page": "https://www.nasa.gov/iss",
        "source_name": "NASA (official YouTube stream)",
        "kind": "live-stream",
    },
]

BY_ID = {c["id"]: c for c in CAMS}
STREAM_BY_ID = {s["id"]: s for s in STREAMS}


def emit(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2))


def cmd_list():
    emit({"count": len(CAMS), "cams": CAMS, "stream_count": len(STREAMS), "streams": STREAMS})


def cmd_search(keyword):
    kw = keyword.lower()
    hits = [
        c for c in CAMS + STREAMS
        if kw in " ".join([c["id"], c["title"], c["place"], c["category"], c["source_name"]]).lower()
    ]
    emit({"keyword": keyword, "count": len(hits), "cams": hits})


def cmd_random():
    emit(random.choice(CAMS))


def cmd_sources():
    emit({
        "curated": {
            "count": len(CAMS),
            "description": "Official public-agency snapshot webcams verified to return a JPEG to an honest User-Agent.",
            "sources": sorted({c["source_name"] for c in CAMS}),
        },
        "worldwide": {
            "description": "For worldwide public webcams, see the official Windy Webcams API (free key required).",
            "url": "https://api.windy.com/webcams",
        },
        "excluded": [
            "insecam and camhacker: many cameras there are unsecured/private and not clearly intended for the public",
            "USGS volcano cams: returned 403 to the honest User-Agent on 2027-01-01, excluded rather than bypassed",
            "location detection and IP geolocation",
            "credential collection, user-agent spoofing, and scraping that bypasses access controls",
        ],
    })


def cmd_look(cam_id):
    stream = STREAM_BY_ID.get(cam_id)
    if stream is not None:
        emit({"ok": True, "kind": "live-stream", **stream,
              "note": "Open stream_url to watch live. Dark picture means the ISS is on Earth's night side; wait a few minutes."})
        return 0
    cam = BY_ID.get(cam_id)
    if cam is None:
        emit({"ok": False, "error": f"unknown cam id: {cam_id}", "hint": "run: cleanworldcam.py list"})
        return 2
    req = urllib.request.Request(cam["image_url"], headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            content_type = resp.headers.get_content_type()
            data = resp.read(MAX_BYTES + 1)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        emit({"ok": False, "id": cam_id, "error": f"{type(exc).__name__}: {exc}", "image_url": cam["image_url"]})
        return 1
    if len(data) > MAX_BYTES:
        emit({"ok": False, "id": cam_id, "error": f"image exceeds {MAX_BYTES} byte cap"})
        return 1
    if not data.startswith(b"\xff\xd8\xff"):
        emit({"ok": False, "id": cam_id, "error": "response is not a JPEG", "content_type": content_type, "bytes": len(data)})
        return 1
    SAVE_DIR.mkdir(parents=True, exist_ok=True)
    saved = SAVE_DIR / f"{cam_id}.jpg"
    saved.write_bytes(data)
    emit({
        "ok": True,
        "id": cam["id"],
        "title": cam["title"],
        "place": cam["place"],
        "category": cam["category"],
        "source_name": cam["source_name"],
        "source_page": cam["source_page"],
        "image_url": cam["image_url"],
        "saved_path": str(saved),
        "bytes": len(data),
        "content_type": content_type,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
    })
    return 0


def main(argv):
    if len(argv) < 2:
        print(__doc__.strip())
        print("\nCommands: list | search <keyword> | random | look <id> | sources")
        return 2
    cmd = argv[1]
    if cmd == "list":
        cmd_list()
    elif cmd == "search" and len(argv) >= 3:
        cmd_search(" ".join(argv[2:]))
    elif cmd == "random":
        cmd_random()
    elif cmd == "sources":
        cmd_sources()
    elif cmd == "look" and len(argv) >= 3:
        return cmd_look(argv[2])
    else:
        print("Commands: list | search <keyword> | random | look <id> | sources", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
