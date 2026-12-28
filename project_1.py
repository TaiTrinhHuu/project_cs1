"""Mini-project Toi uu duong di khoan PCB: Nearest Neighbor, 2-opt, Held-Karp."""
import math
import random
import time
from itertools import combinations

import matplotlib.pyplot as plt
import numpy as np


# ===================== DU LIEU =====================
ids = ["H0", "H1", "H2", "H3", "H4", "H5", "H6", "H7",
       "H8", "H9", "H10", "H11", "H12", "H13", "H14"]
xs = [0, 12, 25, 38, 50, 8, 62, 75, 30, 88, 55, 95, 18, 70, 42]
ys = [0, 45, 10, 52, 28, 70, 64, 15, 85, 48, 90, 80, 30, 40, 70]


def make_instance(n, seed=2026):
    """Sinh bo mach n lo. Tra ve (xs, ys); lo 0 la goc (0, 0)."""
    rng = random.Random(seed * 1000 + n)
    xs, ys = [0], [0]
    used = {(0, 0)}
    while len(xs) < n:
        p = (rng.randint(0, 100), rng.randint(0, 100))
        if p not in used:
            used.add(p)
            xs.append(p[0])
            ys.append(p[1])
    return xs, ys


# ===================== HAM PHU =====================
def distance_matrix(xs, ys):
    """D[i][j] = khoang cach Euclid giua lo i va lo j."""
    x = np.array(xs, dtype=float)
    y = np.array(ys, dtype=float)
    D = np.sqrt((x[:, None] - x[None, :]) ** 2 + (y[:, None] - y[None, :]) ** 2)
    return D.tolist()  # list Python truy cap tung phan tu nhanh hon mang NumPy


def tour_length(tour, D):
    """Do dai hanh trinh, TINH CA doan quay ve diem dau."""
    total = 0.0
    for i in range(len(tour)):
        total += D[tour[i]][tour[(i + 1) % len(tour)]]
    return total


# ===================== 1. NEAREST NEIGHBOR =====================
def nearest_neighbor(D, s=0):
    tour = [s]
    unvisited = set(range(len(D))) - {s}
    cur = s
    while unvisited:
        nxt = min(unvisited, key=lambda j: D[cur][j])  # lo gan nhat
        tour.append(nxt)
        unvisited.remove(nxt)
        cur = nxt
    return tour


# ===================== 2. 2-OPT =====================
def two_opt(tour, D):
    T = tour[:]  # sao chep, khong sua hanh trinh NN goc
    n = len(T)
    best = tour_length(T, D)
    improved = True
    while improved:
        improved = False
        for i in range(1, n - 1):          # i = 1 .. n-2
            for j in range(i + 1, n):      # j = i+1 .. n-1
                new_T = T[:i] + T[i:j + 1][::-1] + T[j + 1:]
                new_len = tour_length(new_T, D)
                if new_len < best - 1e-9:  # 1e-9: bo qua sai so so thuc
                    T, best = new_T, new_len
                    improved = True
    return T


# ===================== 3. HELD-KARP =====================
def held_karp(D):
    n = len(D)
    F, P = {}, {}  # khoa (S, j); S la bitmask: bit j bat <=> lo j thuoc S

    for j in range(1, n):
        F[(1 << j, j)] = D[0][j]
        P[(1 << j, j)] = 0

    for size in range(2, n):
        for subset in combinations(range(1, n), size):
            S = 0
            for j in subset:
                S |= 1 << j
            for j in subset:
                R = S & ~(1 << j)          # R = S \ {j}
                best, best_k = float("inf"), None
                for k in subset:
                    if k != j:
                        value = F[(R, k)] + D[k][j]
                        if value < best:
                            best, best_k = value, k
                F[(S, j)] = best
                P[(S, j)] = best_k

    full = (1 << n) - 2                    # tat ca lo 1..n-1
    last = min(range(1, n), key=lambda j: F[(full, j)] + D[j][0])
    L_star = F[(full, last)] + D[last][0]

    tour, S, j = [], full, last            # truy vet
    while j != 0:
        tour.append(j)
        k = P[(S, j)]
        S &= ~(1 << j)
        j = k
    tour.append(0)
    tour.reverse()
    return tour, L_star


# ===================== VE HINH =====================
def plot_tour(ax, xs, ys, tour, title):
    closed = tour + [tour[0]]  # noi lai diem dau de khep kin
    ax.plot([xs[i] for i in closed], [ys[i] for i in closed], "-o", color="tab:blue")
    for i in range(len(xs)):
        ax.annotate(f"H{i}", (xs[i], ys[i]), xytext=(4, 4), textcoords="offset points")
    ax.plot(xs[0], ys[0], "rs", markersize=11, label="Xuất phát H0")
    ax.set_title(title)
    ax.set_aspect("equal")
    ax.legend(loc="lower right")


# ===================== CHAY VA DO THOI GIAN =====================
def timed(func, *args):
    """Tra ve (ket qua, thoi gian chay tinh bang giay)."""
    start = time.perf_counter()
    result = func(*args)
    return result, time.perf_counter() - start


def run(xs, ys, exact=True):
    """Tra ve {ten: (hanh trinh, do dai, thoi gian)}."""
    D = distance_matrix(xs, ys)
    out = {}
    nn, t_nn = timed(nearest_neighbor, D)
    out["NN"] = (nn, tour_length(nn, D), t_nn)
    opt2, t_2 = timed(two_opt, nn, D)
    out["2-opt"] = (opt2, tour_length(opt2, D), t_nn + t_2)  # gom ca thoi gian NN
    if exact:
        (hk, L), t_hk = timed(held_karp, D)
        out["Held-Karp"] = (hk, L, t_hk)
    return out


# ===================== BANG KET QUA =====================
def print_table(table):
    line = "-" * 66
    print(line)
    print(f"{'n':>4}  {'Thuat toan':10}  {'Do dai(mm)':>10}  {'Toi uu(mm)':>10}  "
          f"{'Gap(%)':>7}  {'Thoi gian(s)':>12}")
    print(line)
    for n, result in table.items():
        best = result["Held-Karp"][1] if "Held-Karp" in result else None
        for name, (_, length, sec) in result.items():
            if best is None:  # n lon: khong chay Held-Karp nen khong co gap
                best_text, gap_text = "-", "-"
            else:
                gap = (length - best) / best * 100
                best_text = f"{best:.2f}"
                gap_text = f"{max(gap, 0):.2f}"  # tranh in -0.00 do sai so
            print(f"{n:>4}  {name:10}  {length:>10.2f}  {best_text:>10}  "
                  f"{gap_text:>7}  {sec:>12.5f}")
        print(line)


def main():
    # (a) Bo chinh 15 lo
    main_result = run(xs, ys)
    print("=== BO CHINH 15 LO ===")
    for name, (tour, length, _) in main_result.items():
        print(f"{name}: {length:.2f} mm")
        print("  " + " -> ".join(ids[i] for i in tour + [0]))

    print("\n=== BANG BO CHINH ===")
    print_table({15: main_result})

    # (b) Nhieu kich thuoc: Held-Karp chi chay khi n <= 18
    sizes = [10, 12, 14, 16, 18, 50, 100, 200]
    table = {n: run(*make_instance(n), exact=n <= 18) for n in sizes}
    print("\n=== BANG NHIEU KICH THUOC ===")
    print_table(table)

    # (c) Ve 3 hanh trinh cua bo chinh
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))
    for ax, (name, (tour, length, _)) in zip(axes, main_result.items()):
        plot_tour(ax, xs, ys, tour, f"{name}: {length:.2f} mm")
    plt.tight_layout()
    plt.savefig("hanh_trinh.png", dpi=150)

    # (c) Ve bieu do thoi gian chay
    plt.figure(figsize=(8, 5))
    for name in ["NN", "2-opt", "Held-Karp"]:
        ns = [n for n in sizes if name in table[n]]
        plt.plot(ns, [table[n][name][2] for n in ns], "-o", label=name)
    plt.yscale("log")
    plt.xlabel("Số lỗ n")
    plt.ylabel("Thời gian chạy (giây, thang log)")
    plt.legend()
    plt.grid(True)
    plt.savefig("thoi_gian.png", dpi=150)
    plt.show()


if __name__ == "__main__":
    main()
