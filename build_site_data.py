"""把 results.csv 轉成網站用的 assets/data.js。
用法:python build_site_data.py results.csv assets/data.js
網站不用 fetch 讀檔(瀏覽器直接開本機檔案時 fetch 會被擋),所以改成 <script> 載入 data.js。
"""
import csv
import json
import sys
from datetime import date

src = sys.argv[1] if len(sys.argv) > 1 else "results.csv"
dst = sys.argv[2] if len(sys.argv) > 2 else "assets/data.js"

rows = list(csv.DictReader(open(src, encoding="utf-8")))
qkey = lambda q: f"{float(q):.2f}"

main = {"skills": {}, "plain": {}}
sens = {}
games = None
for r in rows:
    n = r["n_players"]
    q = qkey(r["q"])
    games = int(r["games"])
    p = float(r["good_win_rate"])
    if r["scenario"] in ("skills", "plain"):
        tot = int(r["end_wolves_out"]) + int(r["end_civ_out"]) + int(r["end_gods_out"])
        main[r["scenario"]].setdefault(n, []).append({
            "q": float(q), "p": p, "lo": float(r["ci_low"]), "hi": float(r["ci_high"]),
            "days": float(r["mean_days"]),
            "end": [int(r["end_wolves_out"]) / tot, int(r["end_civ_out"]) / tot, int(r["end_gods_out"]) / tot],
        })
    # 敏感度表:預言家參數 tau 與 w_seer 的所有組合(含預設組合)
    if r["scenario"] in ("sens", "skills"):
        key = f'{float(r["tau"]):.1f}|{float(r["w_seer"]):.0f}'
        sens.setdefault(n, {}).setdefault(q, {})[key] = p

for sc in main:
    for n in main[sc]:
        main[sc][n].sort(key=lambda d: d["q"])

# 敏感度只保留 0.1 為間隔的 q,且每個 q 要有完整 9 組
for n in list(sens):
    sens[n] = {q: v for q, v in sens[n].items() if round(float(q) * 10) == float(q) * 10 and len(v) == 9}

data = {"games": games, "built": date.today().isoformat(), "main": main, "sens": sens}
with open(dst, "w", encoding="utf-8") as f:
    f.write("// 由 build_site_data.py 從 results.csv 產生,請勿手改\n")
    f.write("window.WW_DATA = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n")
print("寫入", dst, "共", sum(len(v) for sc in main.values() for v in sc.values()), "個主要格子")
