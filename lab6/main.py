from lu_methods import (
    compute_b,
    generate_matrix,
    lu_decomposition,
    lu_solve,
    read_matrix,
    read_vector,
    refine_solution,
    residual_norm,
    write_lu,
    write_matrix,
    write_vector,
)


def main():
    n = 100
    x_const = 2.5
    eps0 = 1e-14

    # Генерація матриці A та вектора B для заданого розв'язку x_i = 2.5
    A_gen = generate_matrix(n)
    x_exact = [x_const] * n
    B_gen = compute_b(A_gen, x_exact)
    write_matrix("matrix_A.txt", A_gen)
    write_vector("vector_B.txt", B_gen)
    print(f"Матрицю A ({n}x{n}) згенеровано та записано у matrix_A.txt")
    print("Вектор B обчислено та записано у vector_B.txt")

    # Зчитування даних, LU-розклад та розв'язок системи AX = B
    A = read_matrix("matrix_A.txt")
    B = read_vector("vector_B.txt")
    L, U = lu_decomposition(A)
    write_lu("lu_result.txt", L, U)
    X = lu_solve(L, U, B)
    eps = residual_norm(A, X, B)

    print("\nLU-розклад виконано та записано у lu_result.txt")
    print(f"Розв'язок (перші 5 елементів): {X[:5]}")
    print(f"Точність розв'язку eps = {eps:.3e}")

    # Ітераційне уточнення розв'язку
    X_ref, iterations, eps_ref = refine_solution(A, L, U, B, X, eps0)
    print(f"\nУточнений розв'язок (перші 5 елементів): {X_ref[:5]}")
    print(f"Кількість ітерацій: {iterations}")
    print(f"Точність уточненого розв'язку eps = {eps_ref:.3e}")


if __name__ == "__main__":
    main()
