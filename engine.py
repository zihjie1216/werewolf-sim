"""狼人殺板子模擬引擎 v1(含技能)
規則與假設見規格文件 v0.2。skills=False、q=0、tie_rule="random"、
wolf_vote="random" 時,等同「白板全隨機基準」,可與 exact.py 的精確解比對。
"""
import math
import random
from collections import Counter

BOARDS = {
    5:  dict(wolf=1, civ=2, gods=["seer", "witch"]),                      # 只供精確解驗證
    6:  dict(wolf=2, civ=2, gods=["seer", "witch"]),
    9:  dict(wolf=3, civ=3, gods=["seer", "witch", "hunter"]),
    12: dict(wolf=4, civ=4, gods=["seer", "witch", "hunter", "guard"]),
}


def play_game(n, q, rng, skills=True, tau=1.0, w_seer=3.0,
              tie_rule="revote", wolf_vote="focus", trace=None):
    """玩一場,回傳 dict(win, days, reason, seer_death_day)。win=1 代表好人勝。"""
    if n not in BOARDS:
        raise ValueError(f"不支援的人數 {n}")
    if not 0 <= q <= 1:
        raise ValueError(f"q 必須在 0 到 1 之間,收到 {q}")
    if not 0 <= tau <= 1:
        raise ValueError(f"tau 必須在 0 到 1 之間,收到 {tau}")
    if w_seer <= 0:
        raise ValueError("w_seer 必須大於 0")
    if tie_rule not in ("revote", "random") or wolf_vote not in ("focus", "random"):
        raise ValueError("tie_rule 或 wolf_vote 的值不合法")

    b = BOARDS[n]
    roles = ["wolf"] * b["wolf"] + ["civ"] * b["civ"] + list(b["gods"])
    rng.shuffle(roles)
    alive = [True] * n
    pos = {r: i for i, r in enumerate(roles) if r not in ("wolf", "civ")}

    known_wolf, gold, checked = set(), set(), set()   # 公開資訊與預言家已驗過的人
    st = dict(antidote=True, poison=True, last_guard=None,
              seer_public=False, seer_death_day=None, day=0)

    def alive_list():
        return [i for i in range(n) if alive[i]]

    def winner():
        w = sum(1 for i in range(n) if alive[i] and roles[i] == "wolf")
        c = sum(1 for i in range(n) if alive[i] and roles[i] == "civ")
        g = sum(1 for i in range(n) if alive[i] and roles[i] not in ("wolf", "civ"))
        if w == 0:
            return 1, "wolves_out"
        if c == 0:
            return 0, "civ_out"
        if g == 0:
            return 0, "gods_out"
        return None

    def kill(i):
        alive[i] = False
        if roles[i] == "seer":
            st["seer_death_day"] = st["day"]

    def good_vote(voter, cands):
        """好人(含女巫毒藥、獵人開槍)選目標的 q 模型。"""
        cands = [j for j in cands if j != voter]
        kw = [j for j in cands if j in known_wolf]
        if skills and kw and rng.random() < tau:      # 查殺:以機率 tau 必投
            return rng.choice(kw)
        if rng.random() < q:                          # 有推理能力:直接投一匹狼
            ws = [j for j in cands if roles[j] == "wolf"]
            if ws:
                return rng.choice(ws)
        pool = [j for j in cands if j not in gold] if skills else cands   # 金水不被投
        if not pool:
            pool = cands
        return rng.choice(pool)

    def vote_round(cands, rnd):
        voters = alive_list()
        wolves = [v for v in voters if roles[v] == "wolf"]
        wv = {}
        goods = [j for j in cands if roles[j] != "wolf"]
        focus = rng.choice(goods) if (wolf_vote == "focus" and goods) else None
        for v in wolves:
            if focus is not None:
                wv[v] = focus
            else:
                wv[v] = rng.choice([j for j in cands if j != v])
        cnt = Counter()
        for v in voters:
            t = wv[v] if roles[v] == "wolf" else good_vote(v, cands)
            cnt[t] += 1
            if trace is not None:
                trace.append(("vote", st["day"], rnd, v, roles[v], t,
                              tuple(sorted(j for j in known_wolf if alive[j])),
                              tuple(sorted(gold))))
        top = max(cnt.values())
        return sorted(j for j, c in cnt.items() if c == top)

    def shoot(h):
        t = good_vote(h, alive_list())
        if trace is not None:
            trace.append(("shoot", st["day"], h, t))
        kill(t)

    while True:
        st["day"] += 1
        day = st["day"]

        # ---------- 夜晚:守衛 → 狼人 → 女巫 → 預言家 ----------
        guard_target = None
        if skills and "guard" in pos and alive[pos["guard"]]:
            options = [j for j in alive_list() if j != st["last_guard"]]
            guard_target = rng.choice(options)
            st["last_guard"] = guard_target
            if trace is not None:
                trace.append(("guard", day, guard_target))

        goods = [j for j in alive_list() if roles[j] != "wolf"]
        if skills:
            weights = [w_seer if (roles[j] == "seer" and st["seer_public"]) else 1 for j in goods]
            target = rng.choices(goods, weights)[0]
        else:
            target = rng.choice(goods)

        saved, poisoned = False, None
        if skills and "witch" in pos and alive[pos["witch"]]:
            wi = pos["witch"]
            if st["antidote"] and (day == 1 or target != wi):
                saved, st["antidote"] = True, False
            if st["poison"] and day >= 2 and not saved:
                poisoned = good_vote(wi, alive_list())
                st["poison"] = False
                if trace is not None:
                    trace.append(("poison", day, poisoned, roles[poisoned]))

        pending = None
        if skills and "seer" in pos and alive[pos["seer"]]:
            si = pos["seer"]
            options = [j for j in alive_list() if j != si and j not in checked]
            if options:
                t = rng.choice(options)
                checked.add(t)
                pending = (t, roles[t] == "wolf")

        # ---------- 天亮:結算死亡 ----------
        deaths = set()
        guarded = (guard_target == target)
        if saved:
            if guarded:
                deaths.add(target)              # 同守同救,仍然死亡
        elif not guarded:
            deaths.add(target)
        if poisoned is not None:
            deaths.add(poisoned)
        for d in sorted(deaths):
            kill(d)
        if skills and "hunter" in pos and pos["hunter"] in deaths and poisoned != pos["hunter"]:
            shoot(pos["hunter"])                # 被毒不能開槍
        res = winner()
        if res:
            return dict(win=res[0], days=day, reason=res[1], seer_death_day=st["seer_death_day"])

        if pending and alive[pos["seer"]]:      # 預言家天亮還活著才公開結果
            t, is_wolf = pending
            (known_wolf if is_wolf else gold).add(t)
            st["seer_public"] = True

        # ---------- 白天:投票放逐 ----------
        tied = vote_round(alive_list(), 1)
        if len(tied) == 1:
            out = tied[0]
        elif tie_rule == "random":
            out = rng.choice(tied)
        else:
            tied2 = vote_round(tied, 2)
            out = tied2[0] if len(tied2) == 1 else None
        if out is not None:
            kill(out)
            if skills and roles[out] == "hunter":
                shoot(out)
        res = winner()
        if res:
            return dict(win=res[0], days=day, reason=res[1], seer_death_day=st["seer_death_day"])


def wilson(wins, n, z=1.96):
    """Wilson 95% 信賴區間。"""
    p = wins / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def simulate(n, q, games, seed, **kw):
    rng = random.Random(seed)
    wins, days, reasons = 0, 0, Counter()
    for _ in range(games):
        r = play_game(n, q, rng, **kw)
        wins += r["win"]
        days += r["days"]
        reasons[r["reason"]] += 1
    lo, hi = wilson(wins, games)
    return dict(n=n, q=q, games=games, p=wins / games, ci_low=lo, ci_high=hi,
                mean_days=days / games, reasons=dict(reasons))
