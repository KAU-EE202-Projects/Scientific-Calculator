import numpy as np
class EquationSolver:
    @staticmethod
    def solve_system(a1, b1, c1, a2, b2, c2):
        A = np.array([[a1, b1], [a2, b2]], dtype=float)
        b = np.array([c1, c2], dtype=float)

        if not (np.isfinite(A).all() and np.isfinite(b).all()):
            raise ValueError("All inputs must be finite numbers")

        # Scale each equation by its largest coefficient.
        scale = np.max(np.abs(A), axis=1)
        if np.any(scale == 0):
            raise ValueError("No unique solution")

        A = A / scale[:, None]
        if np.linalg.matrix_rank(A) < 2:
            raise ValueError("No reliable unique solution at this precision")

        with np.errstate(over="ignore", invalid="ignore"):
            try:
                x, y = np.linalg.solve(A, b / scale)
            except np.linalg.LinAlgError as error:
                raise ValueError("No reliable unique solution") from error

        if not (np.isfinite(x) and np.isfinite(y)):
            raise OverflowError("Result is too large")

        return float(x), float(y)