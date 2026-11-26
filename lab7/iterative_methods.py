import random


def generate_diagonal_dominant_matrix(n, off_diag_bound=0.01, diag_margin=1.0):
    """Генерує матрицю n x n з діагональним переважанням."""
    A = [[0.0] * n for _ in range(n)]
    for i in range(n):
        row_off_sum = 0.0
        for j in range(n):
            if i != j:
                val = random.uniform(-off_diag_bound, off_diag_bound)
                A[i][j] = val
                row_off_sum += abs(val)
        A[i][i] = row_off_sum + diag_margin
    return A


def compute_b(A, x):
    """Обчислює вектор вільних членів b_i = sum(a_ij * x_j)."""
    return [sum(a_ij * x_j for a_ij, x_j in zip(row, x)) for row in A]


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
    return [sum(a_ij * x_j for a_ij, x_j in zip(row, x)) for row in A]


def vector_norm(v):
    """Обчислює норму вектора max |v_i|."""
    return max(abs(val) for val in v)


def matrix_norm(A):
    """Обчислює норму матриці max_i sum_j |a_ij|."""
    return max(sum(abs(val) for val in row) for row in A)


def _is_converged(A, B, x_new, x_old, eps0):
    """Перевіряє умови зупинки ||x^(k+1) - x^(k)|| < eps0 та ||AX^(k+1) - B|| <= eps0."""
    diff_norm = vector_norm([new_i - old_i for new_i, old_i in zip(x_new, x_old)])
    ax_new = mat_vec(A, x_new)
    res_norm = vector_norm([ax_i - b_i for ax_i, b_i in zip(ax_new, B)])
    return diff_norm < eps0 and res_norm <= eps0


def simple_iteration(A, B, x0, eps0, max_iter=10000):
    """Розв'язує AX = B методом простої ітерації з параметром tau = 1 / ||A||."""
    n = len(B)
    tau = 1.0 / matrix_norm(A)
    x = list(x0)

    for k in range(1, max_iter + 1):
        ax = mat_vec(A, x)
        x_new = [x[i] - tau * (ax[i] - B[i]) for i in range(n)]
        if _is_converged(A, B, x_new, x, eps0):
            return x_new, k
        x = x_new

    return x, max_iter


def jacobi(A, B, x0, eps0, max_iter=10000):
    """Розв'язує AX = B методом Якобі."""
    n = len(B)
    x = list(x0)

    for k in range(1, max_iter + 1):
        x_new = [0.0] * n
        for i in range(n):
            off_sum = sum(A[i][j] * x[j] for j in range(n) if j != i)
            x_new[i] = (B[i] - off_sum) / A[i][i]
        if _is_converged(A, B, x_new, x, eps0):
            return x_new, k
        x = x_new

    return x, max_iter


def seidel(A, B, x0, eps0, max_iter=10000):
    """Розв'язує AX = B методом Зейделя."""
    n = len(B)
    x = list(x0)

    for k in range(1, max_iter + 1):
        x_new = list(x)
        for i in range(n):
            s_new = sum(A[i][j] * x_new[j] for j in range(i))
            s_old = sum(A[i][j] * x[j] for j in range(i + 1, n))
            x_new[i] = (B[i] - s_new - s_old) / A[i][i]
        if _is_converged(A, B, x_new, x, eps0):
            return x_new, k
        x = x_new

    return x, max_iter
