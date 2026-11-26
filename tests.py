"""測試 T01~T09。執行:python3 tests.py"""
import random
from fractions import Fraction
from engine import BOARDS, play_game, simulate
from exact import p_good

BASE = dict(skills=False, tau=1.0, tie_rule="random", wolf_vote="random")


def t01_baseline_vs_exact():
    print("T01 白板基準 vs 精確解(10 萬場,差距須在 3 個標準誤內)")
    ok = True
    for n in (5, 6, 9, 12):
        b = BOARDS[n]
        exact = float(p_good(b["wolf"], b["civ"], len(b["gods"])))
        r = simulate(n, 0.0, 100000, 2026, **BASE)
        se = (exact * (1 - exact) / r["games"]) ** 0.5
        z = abs(r["p"] - exact) / se
        flag = "通過" if z <= 3 else "失敗"
        ok &= z <= 3
        print(f"  {n:>2}人 精確 {exact:.4f} 模擬 {r['p']:.4f} 差距 {z:.2f} 個標準誤 {flag}")
    return ok


def t02_q_boundaries():
    print("T02 q=0 與 q=1(含技能)")
    ok = True
    for n in (6, 9, 12):
        p0 = simulate(n, 0.0, 20000, 1)["p"]
        p1 = simulate(n, 1.0, 20000, 1)["p"]
        print(f"  {n:>2}人 q=0: {p0:.4f}  q=1: {p1:.4f}")
        ok &= p1 > p0
    return ok


def t03_probabilities_sum():
    print("T03 結束原因機率總和為 1")
    ok = True
    for n in (6, 9, 12):
        r = simulate(n, 0.3, 5000, 3)
        s = sum(r["reasons"].values())
        ok &= (s == r["games"])
        print(f"  {n:>2}人 總場數 {r['games']} 原因合計 {s}")
    return ok


def t04_guard_no_repeat():
    print("T04 守衛不可連續兩晚守同一人(12 人局 5000 場)")
    rng, bad, seen = random.Random(4), 0, 0
    for _ in range(5000):
        tr = []
        play_game(12, 0.3, rng, trace=tr)
        g = [e[2] for e in tr if e[0] == "guard"]
        seen += max(len(g) - 1, 0)
        bad += sum(1 for a, b in zip(g, g[1:]) if a == b)
    print(f"  檢查連續守衛 {seen} 對,違規 {bad}")
    return bad == 0 and seen > 0


def t05_poisoned_hunter_no_shot():
    print("T05 被毒的獵人不開槍(9 人局 30000 場)")
    rng, cases, bad = random.Random(5), 0, 0
    for _ in range(30000):
        tr = []
        play_game(9, 0.3, rng, trace=tr)
        hunters = [e[2] for e in tr if e[0] == "poison" and e[3] == "hunter"]
        shooters = [e[2] for e in tr if e[0] == "shoot"]
        for h in hunters:
            cases += 1
            if h in shooters:
                bad += 1
    print(f"  獵人被毒 {cases} 次,其中開槍 {bad} 次")
    return bad == 0 and cases > 0


def t06_gold_not_voted_by_good():
    print("T06 金水不被好人投(第一輪投票,9 人局 5000 場)")
    rng, votes, bad = random.Random(6), 0, 0
    for _ in range(5000):
        tr = []
        play_game(9, 0.3, rng, trace=tr)
        for e in tr:
            if e[0] == "vote" and e[2] == 1 and e[4] != "wolf":
                votes += 1
                if e[5] in e[7]:
                    bad += 1
    print(f"  好人第一輪投票 {votes} 票,投到金水 {bad} 票")
    return bad == 0 and votes > 0


def t07_known_wolf_always_voted():
    print("T07 tau=1 且有查殺時,好人第一輪全投查殺的狼(12 人局 5000 場)")
    rng, votes, bad = random.Random(7), 0, 0
    for _ in range(5000):
        tr = []
        play_game(12, 0.3, rng, tau=1.0, trace=tr)
        for e in tr:
            if e[0] == "vote" and e[2] == 1 and e[4] != "wolf" and e[6]:
                votes += 1
                if e[5] not in e[6]:
                    bad += 1
    print(f"  有查殺時好人投票 {votes} 票,沒投查殺 {bad} 票")
    return bad == 0 and votes > 0


def t08_invalid_inputs():
    print("T08 非法輸入須報錯")
    rng, ok = random.Random(8), True
    for kw in (dict(n=6, q=-0.1), dict(n=6, q=1.2), dict(n=7, q=0.5)):
        try:
            play_game(kw["n"], kw["q"], rng)
            print(f"  {kw} 沒有報錯 -> 失敗")
            ok = False
        except ValueError as e:
            print(f"  {kw} 正確報錯:{e}")
    return ok


def t09_same_seed():
    print("T09 固定種子重跑結果一致")
    a = simulate(9, 0.2, 3000, 99)
    b = simulate(9, 0.2, 3000, 99)
    print(f"  第一次 {a['p']:.4f} 第二次 {b['p']:.4f}")
    return a == b


if __name__ == "__main__":
    results = {}
    for f in (t01_baseline_vs_exact, t02_q_boundaries, t03_probabilities_sum, t04_guard_no_repeat,
              t05_poisoned_hunter_no_shot, t06_gold_not_voted_by_good,
              t07_known_wolf_always_voted, t08_invalid_inputs, t09_same_seed):
        results[f.__name__[:3].upper()] = f()
    print("\n總結:", {k: ("通過" if v else "失敗") for k, v in results.items()})
