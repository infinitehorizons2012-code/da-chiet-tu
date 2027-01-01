"""
Đồng bộ các chỉnh sửa của tài khoản `admin` từ Cloudflare Pages (/api/updates)
về file tĩnh public/data/research_data_1.json ở dạng MINIFIED (để đảm bảo dưới
giới hạn 25 MiB/file của Cloudflare Pages).

Cách chạy (từ thư mục gốc dự án):
    python scripts/fetch_and_sync.py
"""

import json
import os
import urllib.request

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MASTER_JSON_PATH = os.path.join(BASE_DIR, "public", "data", "research_data_1.json")
UPDATES_URL = os.environ.get(
    "DA_CHIET_TU_UPDATES_URL",
    "https://da-chiet-tu.pages.dev/api/updates?username=admin",
)


def main():
    req = urllib.request.Request(UPDATES_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))

    updates = payload.get("updates", {})
    with open(MASTER_JSON_PATH, "r", encoding="utf-8") as f:
        master_data = json.load(f)

    char_map = {
        item["Chữ Trung Quốc"]: item
        for item in master_data
        if "Chữ Trung Quốc" in item
    }

    updated_count = 0
    for char, data_obj in updates.items():
        if char in char_map:
            item = char_map[char]
            for key, value in data_obj.items():
                if key not in ("srs", "quiz_mapping"):
                    item[key] = value
            updated_count += 1

    # BẮT BUỘC minify (separators=(',', ':')) để file luôn dưới ngưỡng 25 MiB của Cloudflare Pages
    with open(MASTER_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(master_data, f, ensure_ascii=False, separators=(",", ":"))

    size_mb = os.path.getsize(MASTER_JSON_PATH) / (1024 * 1024)
    print(f"Updated {updated_count} characters in {MASTER_JSON_PATH}")
    print(f"Output size: {size_mb:.2f} MB (Cloudflare Pages limit: 25.00 MB)")
    if size_mb >= 24.0:
        print("WARNING: File size is approaching the 25 MB Cloudflare Pages limit!")


if __name__ == "__main__":
    main()
