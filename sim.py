import random

def play(w, c, g, rng):
    while True:
        # 夜晚
        if rng.random() < c / (c + g):
            c -= 1
        else:
            g -= 1
        if c == 0 or g == 0:
            return 0                       # 狼人勝
        # 白天
        T = w + c + g
        r = rng.random() * T
        if r < w:
            w -= 1
        elif r < w + c:
            c -= 1
        else:
            g -= 1
        if w == 0:
            return 1                       # 好人勝
        if c == 0 or g == 0:
            return 0

def run(w, c, g, n=100000, seed=2026):
    rng = random.Random(seed)
    wins = sum(play(w, c, g, rng) for _ in range(n))
    p = wins / n
    se = (p * (1 - p) / n) ** 0.5
    return p, se

if __name__ == "__main__":
    for name, s in [("5人", (1,2,2)), ("6人", (2,2,2)), ("9人", (3,3,3)), ("12人", (4,4,4))]:
        p, se = run(*s)
        print(name, round(p, 4), "SE", round(se, 4))
