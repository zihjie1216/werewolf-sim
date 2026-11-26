"""完整實驗:跑出所有「人數 x q x 情境」的格子,存成 results.csv。
執行方式:python run_experiment.py        (約 2 到 5 分鐘)
每一格跑 GAMES 場,種子由格子內容決定,所以重跑結果完全一致。
"""
import csv
import time
from multiprocessing import Pool

from engine import simulate

GAMES = 20000
BOARDS = (6, 9, 12)
Q_FINE = [round(0.05 * i, 2) for i in range(21)]     # 0, 0.05, ..., 1.0
Q_COARSE = [round(0.1 * i, 1) for i in range(11)]    # 0, 0.1, ..., 1.0


def cells():
    out = []
    # 主情境:有技能(預言家查殺必投,tau=1,w_seer=3)
    for n in BOARDS:
        for q in Q_FINE:
            out.append(dict(scenario="skills", n=n, q=q, tau=1.0, w_seer=3.0, skills=True))
    # 對照情境:白板(神職沒有技能,狼人仍集中投票、平票再投一次)
    for n in BOARDS:
        for q in Q_FINE:
            out.append(dict(scenario="plain", n=n, q=q, tau=1.0, w_seer=3.0, skills=False))
    # 敏感度:tau 與 w_seer 的所有組合(q 用較粗的間隔)
    for n in BOARDS:
        for tau in (1.0, 0.8, 0.6):
            for w in (1.0, 3.0, 5.0):
                if tau == 1.0 and w == 3.0:
                    continue                       # 已在主情境
                for q in Q_COARSE:
                    out.append(dict(scenario="sens", n=n, q=q, tau=tau, w_seer=w, skills=True))
    return out


def _worker(c):
    """跑一格。種子由格子內容算出(固定公式,不用 hash(),因為它每次執行會變)。"""
    key = f'{c["scenario"]}|{c["n"]}|{c["q"]}|{c["tau"]}|{c["w_seer"]}'
    seed = 0
    for ch in key:
        seed = (seed * 131 + ord(ch)) % 2147483647
    r = simulate(c["n"], c["q"], GAMES, seed, skills=c["skills"], tau=c["tau"],
                 w_seer=c["w_seer"], tie_rule="revote", wolf_vote="focus")
    return c, seed, r


if __name__ == "__main__":
    t0 = time.time()
    grid = cells()
    print(f"共 {len(grid)} 格,每格 {GAMES} 場")
    with Pool() as pool:
        results = pool.map(_worker, grid, chunksize=4)
    with open("results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["scenario", "n_players", "q", "tau", "w_seer", "games", "seed",
                    "good_win_rate", "ci_low", "ci_high", "mean_days",
                    "end_wolves_out", "end_civ_out", "end_gods_out"])
        for c, seed, r in results:
            rs = r["reasons"]
            w.writerow([c["scenario"], c["n"], c["q"], c["tau"], c["w_seer"], r["games"], seed,
                        round(r["p"], 5), round(r["ci_low"], 5), round(r["ci_high"], 5),
                        round(r["mean_days"], 3), rs.get("wolves_out", 0),
                        rs.get("civ_out", 0), rs.get("gods_out", 0)])
    print(f"完成,寫入 results.csv,共用 {time.time() - t0:.0f} 秒")
