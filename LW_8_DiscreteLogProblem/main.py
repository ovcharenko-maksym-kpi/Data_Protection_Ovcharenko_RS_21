import math


def discrete_log(g, h, q):
    # baby-step giant-step: шукаємо найменший x, де g^x mod q = h
    m = math.isqrt(q) + 1

    # малі кроки: зберігаємо g^j для j = 0..m-1
    g_j = dict()
    leftside = 1
    for j in range(m):
        if leftside not in g_j:
            g_j[leftside] = j
        leftside = (leftside * g) % q

    # великі кроки: h * (g^-m)^i
    const = pow(g, -m, q)
    rightside = h
    for i in range(m):
        if rightside in g_j:
            return i * m + g_j[rightside]
        rightside = (rightside * const) % q

    return None


def run_tests():
    # приклад з умови
    assert discrete_log(18, 65, 163) == 132

    samples = [(18, 65, 163), (2, 3, 5), (5, 3, 23)]
    for g, h, q in samples:
        x = discrete_log(g, h, q)
        assert x is not None
        assert pow(g, x, q) == h
        print(f"[OK] g={g} h={h} q={q} -> x={x}")

    print("Усі assert пройшли")


if __name__ == "__main__":
    run_tests()
