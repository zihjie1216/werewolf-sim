from functools import lru_cache
from fractions import Fraction

@lru_cache(maxsize=None)
def p_good(w, c, g):
    """夜晚開始時,好人最後獲勝的精確機率(白板、全隨機、屠邊)。"""
    total_good = c + g
    result = Fraction(0)
    # 夜晚:狼人在存活好人中均勻刀一人
    for (c2, g2, pr) in [(c-1, g, Fraction(c, total_good)), (c, g-1, Fraction(g, total_good))]:
        if pr == 0:
            continue
        if c2 == 0 or g2 == 0:      # 屠邊,狼人勝
            continue
        T = w + c2 + g2             # 白天:在全部存活者中均勻放逐一人
        for (w3, c3, g3, p2) in [(w-1, c2, g2, Fraction(w, T)),
                                 (w, c2-1, g2, Fraction(c2, T)),
                                 (w, c2, g2-1, Fraction(g2, T))]:
            if p2 == 0:
                continue
            if w3 == 0:
                result += pr * p2   # 狼全出局,好人勝
            elif c3 == 0 or g3 == 0:
                continue            # 屠邊,狼人勝
            else:
                result += pr * p2 * p_good(w3, c3, g3)
    return result

if __name__ == "__main__":
    for name, s in [("5人(1狼2民2神)", (1,2,2)), ("6人", (2,2,2)), ("9人", (3,3,3)), ("12人", (4,4,4))]:
        v = p_good(*s)
        print(name, v, float(v))
