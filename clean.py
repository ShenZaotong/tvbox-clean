import json, re, unicodedata, urllib.request, os

SRC = "https://raw.githubusercontent.com/TVboxorg/TVbox/main/dist/official.json"


def clean(s):
    s = str(s or "")
    s = s.replace(chr(0x2503), " . ").replace(chr(0xFF5C), " . ")
    s = s.replace(chr(0x3010), "").replace(chr(0x3011), "")
    s = "".join(c for c in s
                if unicodedata.category(c) not in ("So", "Sk", "Cf", "Cs", "Co", "Cn", "Mn"))
    s = re.sub(r"\s*\.\s*", " \u00b7 ", s)
    s = re.sub(r"([\u4e00-\u9fff])([A-Za-z0-9])", r"\1 \2", s)
    s = re.sub(r"([A-Za-z])([48]K)", r"\1 \2", s)
    s = re.sub(r"\s+", " ", s).strip(" \u00b7-_")
    return s


def main():
    req = urllib.request.Request(SRC, headers={"User-Agent": "okhttp/3.12.0"})
    data = json.loads(urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "ignore"))
    n = 0
    for site in data.get("sites", []):
        new = clean(site.get("name"))
        if new and new != site.get("name"):
            site["name"] = new
            n += 1
    for live in data.get("lives", []):
        new = clean(live.get("name"))
        if new:
            live["name"] = new
    os.makedirs("dist", exist_ok=True)
    with open("dist/official-clean.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    print("cleaned %d names, sites=%d lives=%d"
          % (n, len(data.get("sites", [])), len(data.get("lives", []))))


if __name__ == "__main__":
    main()
