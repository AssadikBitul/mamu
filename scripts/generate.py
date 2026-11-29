import json
import datetime
import urllib.request
from zoneinfo import ZoneInfo

JSON_URL = "https://raw.githubusercontent.com/kajju027/Fancode-Events-Json/refs/heads/main/fancode.json"
OLD_DOMAIN = "https://in-mc-vod.fancode.com"
NEW_DOMAIN = "https://bd-mc-vod.fancode.com"

M3U_FILE = "fancode_live.m3u"
JSON_FILE = "fancode_live.json"


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")


def main():
    data = json.loads(fetch(JSON_URL))
    matches = data.get("matches", [])

    live = []
    for m in matches:
        if m.get("status") != "LIVE":
            continue

        url = (m.get("streams") or {}).get("primary")
        if not url:
            continue

        url = url.replace(OLD_DOMAIN, NEW_DOMAIN)
        title = (m.get("title") or "Unknown").replace("\r", " ").replace("\n", " ")

        live.append({
            "match_id": str(m.get("match_id") or ""),
            "title": title,
            "category": m.get("category") or "Other",
            "language": m.get("language") or "",
            "status": m.get("status"),
            "image": m.get("image") or "",
            "stream_url": url,
        })

    now = datetime.datetime.now(ZoneInfo("Asia/Dhaka"))
    generated_at = now.strftime("%d/%m/%Y, %I:%M:%S %p")

    # JSON file
    output_json = {
        "source_updated_at": data.get("updatedAt"),
        "generated_at": generated_at,
        "total_live": len(live),
        "matches": live,
    }
    with open(JSON_FILE, "w", encoding="utf-8") as f:
        json.dump(output_json, f, ensure_ascii=False, indent=2)

    # M3U file
    lines = ["#EXTM3U", f"# Generated: {generated_at}"]
    for m in live:
        name = m["title"] + (f" [{m['language']}]" if m["language"] else "")
        lines.append(
            f'#EXTINF:-1 tvg-id="{m["match_id"]}" tvg-logo="{m["image"]}" '
            f'group-title="{m["category"]}",{name}'
        )
        lines.append(m["stream_url"])

    with open(M3U_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print(f"Done. Live matches: {len(live)}")


if __name__ == "__main__":
    main()
