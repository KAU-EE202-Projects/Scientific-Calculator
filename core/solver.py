import numpy as np
class EquationSolver:
    def __init__(self):
        self.a1 = 0.0
        self.b1 = 0.0
        self.c1 = 0.0
        self.a2 = 0.0
        self.b2 = 0.0
        self.c2 = 0.0

    def determinant(self, a1: float, b1: float, a2: float, b2: float) -> float:
        return (float(a1) * float(b2)) - (float(b1) * float(a2))

    @staticmethod
    def _normalized_matrix(a1, b1, a2, b2):
        matrix = np.array([[a1, b1], [a2, b2]], dtype=float)
        if not np.all(np.isfinite(matrix)):
            raise ValueError("Coefficients must be finite")

        scales = np.max(np.abs(matrix), axis=1)
        safe_scales = np.where(scales == 0, 1, scales)
        return matrix / safe_scales[:, None], safe_scales

    def has_unique_solution(self, a1, b1, a2, b2):
        matrix, _ = self._normalized_matrix(a1, b1, a2, b2)
        return np.linalg.matrix_rank(matrix) == 2

    def solve_system(self, a1, b1, c1, a2, b2, c2):
        self.a1, self.b1, self.c1 = float(a1), float(b1), float(c1)
        self.a2, self.b2, self.c2 = float(a2), float(b2), float(c2)

        matrix, scales = self._normalized_matrix(a1, b1, a2, b2)
        if np.linalg.matrix_rank(matrix) < 2:
            raise ValueError("No reliable unique solution at this precision")

        constants = np.array([c1, c2], dtype=float)
        if not np.all(np.isfinite(constants)):
            raise ValueError("Constants must be finite")

        with np.errstate(over="ignore", invalid="ignore"):
            try:
                solution = np.linalg.solve(matrix, constants / scales)
            except np.linalg.LinAlgError as error:
                raise ValueError("No reliable unique solution") from error

        if not np.all(np.isfinite(solution)):
            raise OverflowError("Result is too large")

        return tuple(map(float, solution))

