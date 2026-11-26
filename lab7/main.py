from iterative_methods import (
    compute_b,
    generate_diagonal_dominant_matrix,
    jacobi,
    mat_vec,
    matrix_norm,
    read_matrix,
    read_vector,
    seidel,
    simple_iteration,
    vector_norm,
    write_matrix,
    write_vector,
)


def main():
    n = 100
    exact_val = 2.5
    init_val = 1.0
    eps0 = 1e-14

    # 1. Генерація матриці A з діагональним переважанням та вектора B
    A_gen = generate_diagonal_dominant_matrix(n)
    x_exact = [exact_val] * n
    B_gen = compute_b(A_gen, x_exact)
    write_matrix("matrix_A.txt", A_gen)
    write_vector("vector_B.txt", B_gen)

    # 2. Зчитування даних та початкове наближення x_i^(0) = 1.0
    A = read_matrix("matrix_A.txt")
    B = read_vector("vector_B.txt")
    x0 = [init_val] * len(B)

    norm_a = matrix_norm(A)
    tau = 1.0 / norm_a
    print(f"Норма матриці ||A|| = {norm_a:.6f}")
    print(f"Параметр tau = 1/||A|| = {tau:.6f}")

    # 3. Розв'язання СЛАР трьома ітераційними методами
    methods = [
        ("Метод простої ітерації", simple_iteration),
        ("Метод Якобі", jacobi),
        ("Метод Зейделя", seidel),
    ]

    for name, method in methods:
        x_sol, iterations = method(A, B, x0, eps0)
        ax_sol = mat_vec(A, x_sol)
        eps = vector_norm([ax_i - b_i for ax_i, b_i in zip(ax_sol, B)])
        print(f"\n{name}")
        print(f"  Розв'язок (перші 5 елементів): {x_sol[:5]}")
        print(f"  Кількість ітерацій: {iterations}")
        print(f"  Точність eps = ||AX - B|| = {eps:.3e}")


if __name__ == "__main__":
    main()
