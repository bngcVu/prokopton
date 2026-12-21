"""Đếm finding injection trong output Semgrep, bỏ các đoạn code mẫu của thử thách.

Chạy: uv run python eval/summarize.py
"""

import collections
import json
from pathlib import Path

from verifix.sources.semgrep import category_of

# `data/static/codefixes` là đáp án mẫu cho thử thách, không chạy trong ứng dụng
EXCLUDED = "data/static/codefixes/"

data = json.loads(
    (Path(__file__).parent / "data" / "semgrep_juice_shop.json").read_text(encoding="utf-8")
)
results = data["results"]
print("Tong so finding:", len(results))

# Giữ index gốc để dùng với `verifix verify --index`
injection = []
excluded = 0
for index, result in enumerate(results):
    category = category_of(result["extra"].get("metadata", {}).get("cwe"))
    if category is None:
        continue
    path = result["path"].replace("\\", "/")
    if EXCLUDED in path:
        excluded += 1
        continue
    injection.append((index, category, path, result))

print("Finding injection:", len(injection), f"(da bo {excluded} finding trong codefixes)")
print()
for category, count in collections.Counter(item[1] for item in injection).most_common():
    print(f"{count:3}  {category}")
print()
for index, category, path, result in injection:
    rule = result["check_id"].split(".")[-1]
    short = path.split("juice-shop/")[-1]
    print(f"#{index:<3} {category:18} {short}:{result['start']['line']}  ({rule})")
