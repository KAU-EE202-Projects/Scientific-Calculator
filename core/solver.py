import numpy as np


# Two-Equation Solver:  a1*x + b1*y = c1
#                       a2*x + b2*y = c2
class EquationSolver:

    def solve_system(self, a1, b1, c1, a2, b2, c2):
        A = [[a1, b1], [a2, b2]]  # coefficients of x and y
        b = [c1, c2]              # right-hand side constants

        # Rank 2 means the two lines cross at exactly one point.
        # Rank below 2 means they are parallel (no solution) or the same line (infinite solutions).
        if np.linalg.matrix_rank(A) < 2:
            raise ValueError("No unique solution: the two equations are parallel or the same line")

        x, y = np.linalg.solve(A, b)
        return float(x), float(y)
