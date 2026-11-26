from math import log2
import matplotlib.pyplot as plt
import numpy as np

from interpolation import (
    divided_diff_table,
    factorial_poly,
    finite_diff_table,
    interpolation_error,
    lagrange_poly,
    newton_poly,
    newton_poly_explicit,
    read_data,
    read_nodes_txt,
    save_nodes_tabulation,
    save_nodes_txt,
    save_tabulation,
    tabulate_interval,
)


def runge_func(x_val, a, b):
    """Тестова функція Рунге, відображена з [a, b] на [-1, 1]."""
    t = -1.0 + 2.0 * (x_val - a) / (b - a)
    return 1.0 / (1.0 + 25.0 * t * t)


def main():
    # Зберігаємо вхідні вузли у текстовий файл і зчитуємо назад (п. 1 загального ходу)
    x_raw, y_raw = read_data("data.csv", "n", "t")
    save_nodes_txt("input_nodes.txt", x_raw, y_raw)
    x, y = read_nodes_txt("input_nodes.txt")
    print("Вхідні дані x:", x)
    print("Вхідні дані y:", y)

    # Таблиця розділених різниць та прогноз при n = 6000
    dd_table = divided_diff_table(x, y)
    print("\nТаблиця розділених різниць:")
    for row in dd_table:
        print([f"{val:.6e}" for val in row])

    x_target = 6000.0
    pred_newton = newton_poly(x, dd_table, x_target)
    pred_explicit = newton_poly_explicit(x, y, x_target)
    pred_lagrange = lagrange_poly(x, y, x_target)
    print(f"\nПрогноз методом Ньютона при n={int(x_target)}: {pred_newton:.4f} мс")
    print(f"Прогноз за явною формулою при n={int(x_target)}: {pred_explicit:.4f} мс")
    print(f"Прогноз методом Лагранжа при n={int(x_target)}: {pred_lagrange:.4f} мс")
    print(f"|N(6000) - L(6000)| = {abs(pred_newton - pred_lagrange):.6e} мс")

    # Факторіальний многочлен у змінній t = log2(n / x[0]) з кроком h = 1
    fd_table = finite_diff_table(y)
    t_target = log2(x_target / x[0])
    pred_fact = factorial_poly(t_target, fd_table)
    print(f"Прогноз факторіальним многочленом при n={int(x_target)} (t={t_target:.4f}): {pred_fact:.4f} мс")

    # Графік інтерполяції та прогнозу
    x_dense = np.linspace(min(x), max(x), 300)
    y_dense = [newton_poly(x, dd_table, xv) for xv in x_dense]
    y_lagrange_dense = [lagrange_poly(x, y, xv) for xv in x_dense]
    max_nl_diff = max(abs(yn - yl) for yn, yl in zip(y_dense, y_lagrange_dense))
    print(f"Макс. різниця між Ньютоном і Лагранжем на [{min(x)}, {max(x)}]: {max_nl_diff:.6e}")

    plt.figure(figsize=(8, 5))
    plt.plot(x, y, "ro", label="Експериментальні точки")
    plt.plot(x_dense, y_dense, "b-", label="Многочлен Ньютона")
    plt.plot(x_target, pred_newton, "g*", markersize=13, label=f"Прогноз n={int(x_target)}")
    plt.xlabel("n (розмір вхідних даних)")
    plt.ylabel("t (час виконання, мс)")
    plt.title("Інтерполяція методом Ньютона (Варіант 1)")
    plt.legend()
    plt.grid(True)
    plt.savefig("newton_forecast.png")
    plt.close()

    # Дослідження точності прогнозу при 5, 10, 20 вузлах
    print("\nДослідження прогнозу при 5, 10, 20 вузлах:")
    for n_nodes in [5, 10, 20]:
        x_sub = list(np.linspace(min(x), max(x), n_nodes))
        y_sub = [newton_poly(x, dd_table, xv) for xv in x_sub]
        table_sub = divided_diff_table(x_sub, y_sub)
        p_sub = newton_poly(x_sub, table_sub, x_target)
        diff = abs(p_sub - pred_newton)
        print(f"  вузлів={n_nodes:2d}: прогноз={p_sub:.4f} мс, |різниця з еталоном|={diff:.6e}")

    # Табуляція для нерівномірних вхідних вузлів [1000, 16000]
    a, b = x[0], x[-1]
    n_input = len(x) - 1
    h_nodes = (b - a) / (20 * n_input)
    save_nodes_tabulation("tabulation_nodes.txt", x, y, dd_table, a, b, h_nodes)
    print("Табуляцію для вхідних вузлів записано у tabulation_nodes.txt")

    # Табуляція f(x), N_n(x), eps(x), w_n(x) на тестовій функції Рунге з кроком h = (b - a) / (20 * n)
    n_deg = 5
    x_nodes = [a + i * (b - a) / n_deg for i in range(n_deg + 1)]
    y_nodes = [runge_func(xv, a, b) for xv in x_nodes]
    table_runge = divided_diff_table(x_nodes, y_nodes)

    h_tab = (b - a) / (20 * n_deg)
    tab_rows = tabulate_interval(lambda xv: runge_func(xv, a, b), x_nodes, table_runge, a, b, h_tab)
    save_tabulation("tabulation.txt", tab_rows)
    max_eps_tab = max(r[3] for r in tab_rows)
    print(f"\nТабуляцію записано у tabulation.txt; макс. похибка eps(x) при n={n_deg}: {max_eps_tab:.6e}")

    # Графіки f(x), N_n(x), eps(x) та w_n(x)
    xs_tab = [r[0] for r in tab_rows]
    fs_tab = [r[1] for r in tab_rows]
    ns_tab = [r[2] for r in tab_rows]
    eps_tab = [r[3] for r in tab_rows]
    ws_tab = [r[4] for r in tab_rows]

    fig, axes = plt.subplots(3, 1, figsize=(8, 10))
    axes[0].plot(xs_tab, fs_tab, "b-", label="f(x)")
    axes[0].plot(xs_tab, ns_tab, "r--", label="N_n(x)")
    axes[0].plot(x_nodes, y_nodes, "ko", label="вузли")
    axes[0].set_title("Функція f(x) та многочлен Ньютона N_n(x)")
    axes[0].legend()
    axes[0].grid(True)

    axes[1].plot(xs_tab, eps_tab, "g-")
    axes[1].set_title("Похибка інтерполяції eps(x) = |f(x) - N_n(x)|")
    axes[1].grid(True)

    axes[2].plot(xs_tab, ws_tab, "m-")
    axes[2].axhline(0, color="k", lw=0.8)
    axes[2].set_title("Функція w_n(x)")
    axes[2].set_xlabel("x")
    axes[2].grid(True)

    plt.tight_layout()
    plt.savefig("tabulation_plot.png")
    plt.close()

    # Дослідження впливу кроку h (фіксований інтервал [a, b], 5, 10, 20 вузлів)
    print("\nВплив кроку h (фіксований інтервал):")
    plt.figure(figsize=(8, 5))
    for n_nodes in [5, 10, 20]:
        h = (b - a) / (n_nodes - 1)
        xn = [a + k * h for k in range(n_nodes)]
        yn = [runge_func(xv, a, b) for xv in xn]
        tbl = divided_diff_table(xn, yn)
        h_eval = h / 20.0
        xs_eval = [a + i * h_eval for i in range(20 * (n_nodes - 1) + 1)]
        errs = [interpolation_error(runge_func(xv, a, b), newton_poly(xn, tbl, xv)) for xv in xs_eval]
        print(f"  n={n_nodes:2d}, h={h:8.2f}: макс. похибка={max(errs):.6e}")
        plt.plot(xs_eval, errs, label=f"{n_nodes} вузлів, h={h:.0f}")
    plt.xlabel("x")
    plt.ylabel("|f(x) - N(x)|")
    plt.title("Похибка при різному кроці h (фіксований інтервал)")
    plt.legend()
    plt.grid(True)
    plt.savefig("error_step_influence.png")
    plt.close()

    # Дослідження кількості вузлів (фіксований крок h, змінний інтервал [a, b_var])
    print("\nВплив кількості вузлів (фіксований крок, змінний інтервал):")
    h_fixed = (b - a) / 20.0
    plt.figure(figsize=(8, 5))
    for n_nodes in [5, 10, 20]:
        b_var = a + h_fixed * (n_nodes - 1)
        xn = [a + k * h_fixed for k in range(n_nodes)]
        yn = [runge_func(xv, a, b) for xv in xn]
        tbl = divided_diff_table(xn, yn)
        h_eval = h_fixed / 20.0
        xs_eval = [a + i * h_eval for i in range(20 * (n_nodes - 1) + 1)]
        errs = [interpolation_error(runge_func(xv, a, b), newton_poly(xn, tbl, xv)) for xv in xs_eval]
        print(f"  n={n_nodes:2d}, [{int(a)}, {int(b_var)}]: макс. похибка={max(errs):.6e}")
        plt.plot(xs_eval, errs, label=f"{n_nodes} вузлів, b={b_var:.0f}")
    plt.xlabel("x")
    plt.ylabel("|f(x) - N(x)|")
    plt.yscale("log")
    plt.title(f"Похибка при фіксованому кроці h={h_fixed:.0f}")
    plt.legend()
    plt.grid(True)
    plt.savefig("error_interval_influence.png")
    plt.close()


if __name__ == "__main__":
    main()
