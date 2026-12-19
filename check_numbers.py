"""check_numbers.py:把文件(網頁、報告 markdown)裡的數字和 results.csv 逐項對照。
用法:python check_numbers.py results.csv 文件檔 [文件檔 ...]
只檢查「n 人局 ... q=x ... y%」這類可由 results.csv 算出的數字;
文獻數字(例如 49.31%)不在 results.csv,會標成「需人工對照」。
只用標準函式庫。"""
import csv, re, sys

FAIR_LO, FAIR_HI = 0.45, 0.55   # 公平範圍,跑實驗前就定好

def load(path):
    rows = {}
    with open(path, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["scenario"] in ("skills", "plain"):
                rows[(r["scenario"], int(r["n_players"]), round(float(r["q"]), 2))] = float(r["good_win_rate"])
    return rows

def fair_table(rows):
    out = {}
    for n in (6, 9, 12):
        grid = sorted(q for (s, m, q) in rows if s == "skills" and m == n)
        fair = [q for q in grid if FAIR_LO <= rows[("skills", n, q)] <= FAIR_HI]
        best = min(grid, key=lambda q: abs(rows[("skills", n, q)] - 0.5))
        out[n] = (min(fair), max(fair), best, rows[("skills", n, best)])
    return out

def main(csv_path, docs):
    rows = load(csv_path)
    ft = fair_table(rows)
    problems = 0
    print("由 results.csv 重新算出的公平範圍:")
    for n, (lo, hi, best, p) in ft.items():
        print(f"  {n} 人局:q {lo:.2f} 到 {hi:.2f};最接近 0.5 的 q = {best:.2f}(勝率 {p:.1%})")
    for d in docs:
        text = open(d, encoding="utf-8").read()
        print(f"\n檢查 {d}")
        # 1) 公平範圍句型:「6 人局 ... 0.15 到 0.20」
        for n, (lo, hi, best, p) in ft.items():
            for m in re.finditer(rf"{n} 人局[^0-9]{{0,12}}(\d\.\d\d) 到 (\d\.\d\d)", text):
                a, b = float(m.group(1)), float(m.group(2))
                ok = abs(a - lo) < 1e-9 and abs(b - hi) < 1e-9
                print(f"  [{'OK' if ok else '不符'}] {n} 人局公平範圍 {a:.2f} 到 {b:.2f}(results.csv:{lo:.2f} 到 {hi:.2f})")
                problems += not ok
        # 2) 「n 人局 q=x ... y%」
        for m in re.finditer(r"(\d+) 人局[^。\n]{0,8}?q ?= ?(\d\.\d+)[^0-9。\n]{0,12}?(\d+(?:\.\d+)?)%", text):
            n, q, y = int(m.group(1)), round(float(m.group(2)), 2), float(m.group(3))
            for sc in ("skills", "plain"):
                if (sc, n, q) in rows and abs(rows[(sc, n, q)] * 100 - y) < 0.05:
                    print(f"  [OK] {n} 人局 q={q} {y}% 對得上 {sc}")
                    break
            else:
                if not any((sc, n, q) in rows for sc in ("skills", "plain")):
                    print(f"  [無法核對] {n} 人局 q={q} 不在實驗格子(q 間隔 0.05),請改寫成格子上的值")
                else:
                    print(f"  [不符] {n} 人局 q={q} 寫 {y}%,results.csv 的值是 "
                          + "、".join(f"{sc} {rows[(sc, n, q)]:.1%}" for sc in ("skills", "plain") if (sc, n, q) in rows))
                    problems += 1
        # 3) 超出範圍:文獻數字
        for m in re.finditer(r"(\d+\.\d+)%\s*\(?(FanLang|MaKTO)?", text):
            v = float(m.group(1))
            if all(abs(r * 100 - v) >= 0.05 for r in rows.values()):
                print(f"  [需人工對照] {m.group(0).strip()} 不在 results.csv(可能來自論文,請對原文)")
    print("\n結果:", "有不符,請修正" if problems else "沒有發現不符")
    return 1 if problems else 0

if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2:]))
