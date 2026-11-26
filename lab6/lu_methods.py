import random


def generate_matrix(n, low=-1.0, high=1.0):
    """Генерує матрицю n x n з елементами в [low, high]."""
    return [[random.uniform(low, high) for _ in range(n)] for _ in range(n)]


def compute_b(A, x):
    """Обчислює вектор вільних членів b_i = sum(a_ij * x_j)."""
    n = len(A)
    return [sum(A[i][j] * x[j] for j in range(n)) for i in range(n)]


def write_matrix(filename, A):
    """Записує матрицю у текстовий файл."""
    with open(filename, "w", encoding="utf-8") as f:
        for row in A:
            f.write(" ".join(repr(val) for val in row) + "\n")


def read_matrix(filename):
    """Зчитує матрицю з текстового файлу."""
    with open(filename, "r", encoding="utf-8") as f:
        return [[float(val) for val in line.split()] for line in f if line.strip()]


def write_vector(filename, vec):
    """Записує вектор у текстовий файл."""
    with open(filename, "w", encoding="utf-8") as f:
        for val in vec:
            f.write(repr(val) + "\n")


def read_vector(filename):
    """Зчитує вектор з текстового файлу."""
    with open(filename, "r", encoding="utf-8") as f:
        return [float(line) for line in f if line.strip()]


def mat_vec(A, x):
    """Обчислює добуток матриці A на вектор x."""
    return [sum(a * b for a, b in zip(row, x)) for row in A]


def vector_norm(v):
    """Обчислює норму вектора max |v_i|."""
    return max(abs(val) for val in v)


def lu_decomposition(A):
    """Виконує LU-розклад: L нижня трикутна, U верхня з одиницями на діагоналі."""
    n = len(A)
    L = [[0.0] * n for _ in range(n)]
    U = [[0.0] * n for _ in range(n)]

    for i in range(n):
        U[i][i] = 1.0

    for k in range(n):
        for i in range(k, n):
            L[i][k] = A[i][k] - sum(L[i][j] * U[j][k] for j in range(k))
        for j in range(k + 1, n):
            U[k][j] = (A[k][j] - sum(L[k][p] * U[p][j] for p in range(k))) / L[k][k]

    return L, U


def write_lu(filename, L, U):
    """Записує матриці L та U у текстовий файл."""
    with open(filename, "w", encoding="utf-8") as f:
        f.write("Matrix L:\n")
        for row in L:
            f.write(" ".join(f"{val:12.6f}" for val in row) + "\n")
        f.write("\nMatrix U:\n")
        for row in U:
            f.write(" ".join(f"{val:12.6f}" for val in row) + "\n")


def lu_solve(L, U, B):
    """Розв'язує AX = B послідовно через LZ = B та UX = Z."""
    n = len(B)
    Z = [0.0] * n
    for k in range(n):
        Z[k] = (B[k] - sum(L[k][j] * Z[j] for j in range(k))) / L[k][k]

    X = [0.0] * n
    for k in range(n - 1, -1, -1):
        X[k] = Z[k] - sum(U[k][j] * X[j] for j in range(k + 1, n))

    return X


def residual_norm(A, X, B):
    """Обчислює похибку eps = max |AX - B|."""
    ax = mat_vec(A, X)
    return vector_norm([a_i - b_i for a_i, b_i in zip(ax, B)])


def refine_solution(A, L, U, B, X0, eps0, max_iter=100):
    """Виконує ітераційне уточнення розв'язку до заданої точності eps0."""
    X = list(X0)
    iterations = 0

    while iterations < max_iter:
        ax = mat_vec(A, X)
        R = [b_i - ax_i for b_i, ax_i in zip(B, ax)]
        dX = lu_solve(L, U, R)
        X = [x_i + dx_i for x_i, dx_i in zip(X, dX)]
        iterations += 1

        eps = residual_norm(A, X, B)
        if vector_norm(dX) <= eps0 and eps <= eps0:
            break

    return X, iterations, eps
