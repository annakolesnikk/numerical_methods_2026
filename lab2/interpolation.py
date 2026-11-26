import csv
from math import factorial


def read_data(filename, x_col="n", y_col="t"):
    """Зчитує пари координат (x, y) із CSV-файлу."""
    x, y = [], []
    with open(filename, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            x.append(float(row[x_col]))
            y.append(float(row[y_col]))
    return x, y


def save_nodes_txt(filename, x_nodes, y_nodes):
    """Записує вхідні вузли (x, y) у текстовий файл."""
    with open(filename, "w", encoding="utf-8") as file:
        file.write("x y\n")
        for xv, yv in zip(x_nodes, y_nodes):
            file.write(f"{xv} {yv}\n")


def read_nodes_txt(filename):
    """Зчитує вузли (x, y) із текстового файлу."""
    x, y = [], []
    with open(filename, "r", encoding="utf-8") as file:
        next(file, None)
        for line in file:
            parts = line.strip().split()
            if len(parts) >= 2:
                x.append(float(parts[0]))
                y.append(float(parts[1]))
    return x, y


def omega(x_val, x_nodes, k):
    """Обчислює вузловий многочлен omega_k(x) = prod_{i=0..k} (x - x_i)."""
    prod = 1.0
    for i in range(k + 1):
        prod *= x_val - x_nodes[i]
    return prod


def divided_diff_table(x_nodes, y_nodes):
    """Будує таблицю розділених різниць; перший рядок містить коефіцієнти."""
    n = len(x_nodes)
    table = [[0.0] * n for _ in range(n)]
    for i in range(n):
        table[i][0] = float(y_nodes[i])
    for j in range(1, n):
        for i in range(n - j):
            table[i][j] = (table[i + 1][j - 1] - table[i][j - 1]) / (x_nodes[i + j] - x_nodes[i])
    return table


def divided_diff_explicit(x_nodes, y_nodes, k):
    """Обчислює розділену різницю k-го порядку за явною формулою."""
    total = 0.0
    for i in range(k + 1):
        denom = 1.0
        for j in range(k + 1):
            if j != i:
                denom *= x_nodes[i] - x_nodes[j]
        total += y_nodes[i] / denom
    return total


def newton_poly(x_nodes, dd_table, x_val):
    """Обчислює значення многочлена Ньютона через таблицю розділених різниць."""
    n = len(x_nodes)
    result = dd_table[0][0]
    for k in range(1, n):
        result += omega(x_val, x_nodes, k - 1) * dd_table[0][k]
    return result


def newton_poly_explicit(x_nodes, y_nodes, x_val):
    """Обчислює многочлен Ньютона через omega_{k-1}(x) і явні розділені різниці."""
    result = float(y_nodes[0])
    for k in range(1, len(x_nodes)):
        result += omega(x_val, x_nodes, k - 1) * divided_diff_explicit(x_nodes, y_nodes, k)
    return result


def lagrange_poly(x_nodes, y_nodes, x_val):
    """Обчислює значення інтерполяційного многочлена Лагранжа у точці x_val."""
    n = len(x_nodes)
    total = 0.0
    for i in range(n):
        basis = 1.0
        for j in range(n):
            if j != i:
                basis *= (x_val - x_nodes[j]) / (x_nodes[i] - x_nodes[j])
        total += float(y_nodes[i]) * basis
    return total


def finite_diff_table(y_nodes):
    """Будує таблицю скінченних різниць для рівновіддалених вузлів."""
    n = len(y_nodes)
    table = [[0.0] * n for _ in range(n)]
    for i in range(n):
        table[i][0] = float(y_nodes[i])
    for j in range(1, n):
        for i in range(n - j):
            table[i][j] = table[i + 1][j - 1] - table[i][j - 1]
    return table


def factorial_poly(t_val, fd_table):
    """Обчислює факторіальний многочлен у змінній t (з кроком 1 у вузлах 0..n-1)."""
    n = len(fd_table)
    result = fd_table[0][0]
    t_fact = 1.0
    for k in range(1, n):
        t_fact *= t_val - (k - 1)
        result += fd_table[0][k] * t_fact / factorial(k)
    return result


def interpolation_error(f_val, n_val):
    """Обчислює похибку інтерполяції eps(x) = |f(x) - N_n(x)|."""
    return abs(f_val - n_val)


def tabulate_interval(func, x_nodes, dd_table, a, b, step):
    """Табулює f(x), N_n(x), eps(x) та omega_n(x) на [a, b] із заданим кроком."""
    n = len(x_nodes) - 1
    rows = []
    curr = float(a)
    end = float(b) + step * 0.5
    while curr <= end:
        x_val = min(curr, float(b))
        f_val = func(x_val)
        n_val = newton_poly(x_nodes, dd_table, x_val)
        eps_val = interpolation_error(f_val, n_val)
        w_val = omega(x_val, x_nodes, n)
        rows.append((x_val, f_val, n_val, eps_val, w_val))
        curr += step
    return rows


def save_tabulation(filename, rows):
    """Записує результати табуляції у текстовий файл."""
    with open(filename, "w", encoding="utf-8") as file:
        file.write(f"{'x':>10} {'f(x)':>14} {'N_n(x)':>14} {'eps(x)':>14} {'w_n(x)':>14}\n")
        for x_val, f_val, n_val, eps_val, w_val in rows:
            file.write(f"{x_val:10.2f} {f_val:14.6e} {n_val:14.6e} {eps_val:14.6e} {w_val:14.6e}\n")


def save_nodes_tabulation(filename, x_nodes, y_nodes, dd_table, a, b, step):
    """Табулює N_n(x) і omega_n(x) на [a, b] за заданими (можливо нерівномірними) вузлами."""
    n = len(x_nodes) - 1
    with open(filename, "w", encoding="utf-8") as file:
        file.write(f"{'x':>10} {'N_n(x)':>14} {'w_n(x)':>14}\n")
        curr = float(a)
        end = float(b) + step * 0.5
        while curr <= end:
            xv = min(curr, float(b))
            nv = newton_poly(x_nodes, dd_table, xv)
            wv = omega(xv, x_nodes, n)
            file.write(f"{xv:10.2f} {nv:14.6e} {wv:14.6e}\n")
            curr += step
    return y_nodes
