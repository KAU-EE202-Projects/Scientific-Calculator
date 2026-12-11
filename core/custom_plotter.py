import ast
import io
import operator
import tokenize
from fractions import Fraction

import numpy as np

from core.plotter import FunctionPlotter


def _real_power(base, exponent):
    """Raise base to exponent, keeping real odd roots of negative numbers.

    NumPy returns NaN for (-8) ** (1/3), because for a negative base it only
    accepts whole-number exponents. But an odd root of a negative number is
    real: the cube root of -8 is -2. So when the exponent is a fraction p/q
    with an odd q (1/3, 2/3, 1/5, ...), we use sign(base)**p * |base|**(p/q).
    Even roots such as x^(1/2) stay NaN for x < 0, which is correct.
    """
    if np.ndim(exponent) == 0:
        fraction = Fraction(float(exponent)).limit_denominator(1000)
        is_fraction = abs(fraction - exponent) < 1e-12 and fraction.denominator > 1
        if is_fraction and fraction.denominator % 2 == 1:
            return np.sign(base) ** fraction.numerator * np.abs(base) ** exponent
    return np.power(base, exponent)


_OPERATIONS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: _real_power,
}
_FUNCTIONS = {
    "sin": np.sin,
    "cos": np.cos,
    "tan": np.tan,
    "exp": np.exp,
    "ln": np.log,
    "log": np.log10,
    "sqrt": np.sqrt,
    "abs": np.abs,
}
_CONSTANTS = {"pi": np.pi, "e": np.e}
_VARIABLES = {"x", *_CONSTANTS}


def _parse_expression(expression):
    expression = expression.lower().translate(
        str.maketrans({"π": " pi ", "^": "**", "×": "*", "÷": "/", "−": "-"})
    ).strip()

    # Insert multiplication between factors, as in 2pi, 2x, or (x+1)(x-1).
    parts = []
    previous = None
    try:
        tokens = tokenize.generate_tokens(io.StringIO(expression).readline)
        for token in tokens:
            if token.type == tokenize.COMMENT:
                raise ValueError("Comments are not supported in mathematical expressions")
            if token.type in (tokenize.NEWLINE, tokenize.ENDMARKER):
                continue
            if previous:
                ends_factor = (
                    previous.type == tokenize.NUMBER
                    or previous.string in _VARIABLES
                    or previous.string == ")"
                )
                starts_factor = token.type == tokenize.NAME or token.string == "("
                if ends_factor and starts_factor:
                    parts.append("*")
            parts.append(token.string)
            previous = token
        return ast.parse(" ".join(parts), mode="eval").body
    except (SyntaxError, tokenize.TokenError) as error:
        raise ValueError("Invalid expression. Example: sin(2pi*x)") from error


class CustomFunctionPlotter(FunctionPlotter):
    def _evaluate(self, expression, x):
        tree = _parse_expression(expression)
        gaps = np.zeros(max(x.size - 1, 0), dtype=bool)

        def mark_zero_crossings(values):
            if np.ndim(values) == 0:
                return
            left, right = values[:-1], values[1:]
            gaps[:] |= (
                np.isfinite(left) & np.isfinite(right)
                & (np.signbit(left) != np.signbit(right))
            )
            # A denominator that is exactly 0 at a sample (for example an
            # interval that starts at x = 0) is also an asymptote.
            gaps[:] |= (left == 0) | (right == 0)

        def calculate(node):
            if isinstance(node, ast.Constant) and type(node.value) in (int, float):
                return np.float64(node.value)

            if isinstance(node, ast.Name):
                if node.id == "x":
                    return x
                if node.id in _CONSTANTS:
                    return _CONSTANTS[node.id]
                raise ValueError(f"Unknown name: {node.id}")

            if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
                value = calculate(node.operand)
                return -value if isinstance(node.op, ast.USub) else value

            if isinstance(node, ast.BinOp) and type(node.op) in _OPERATIONS:
                left, right = calculate(node.left), calculate(node.right)
                if isinstance(node.op, ast.Div):
                    mark_zero_crossings(right)

                    # An even power can hide a zero crossing of its base.
                    denominator = node.right
                    if isinstance(denominator, ast.BinOp) and isinstance(denominator.op, ast.Pow):
                        exponent = calculate(denominator.right)
                        if np.ndim(exponent) == 0 and exponent > 0:
                            mark_zero_crossings(calculate(denominator.left))
                if isinstance(node.op, ast.Pow) and np.ndim(right) == 0 and right < 0:
                    mark_zero_crossings(left)
                return _OPERATIONS[type(node.op)](left, right)

            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                name = node.func.id
                if name not in _FUNCTIONS:
                    raise ValueError(f"Unknown function: {name}")
                if len(node.args) != 1 or node.keywords:
                    raise ValueError(f"{name} needs one argument")
                argument = calculate(node.args[0])
                if name == "tan":
                    cosine = np.cos(argument)
                    mark_zero_crossings(cosine)
                    return np.where(np.abs(cosine) <= np.finfo(float).eps, np.nan, np.tan(argument))
                return _FUNCTIONS[name](argument)

            raise ValueError("Use numbers, x, pi, e, or a supported function")

        with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
            values = np.broadcast_to(calculate(tree), x.shape)

        valid = np.isfinite(values)
        # A line needs at least two points. sqrt(x) on -10 to 0 is real only
        # at x = 0, and one point alone would leave the graph empty.
        if valid.sum() < 2:
            raise ValueError("Not enough real values in this interval to draw a graph. Try another interval.")
        return np.where(valid, values, np.nan), gaps

    def evaluate_custom(self, expression: str, x: np.ndarray):
        values, _ = self._evaluate(expression, np.asarray(x, dtype=float))
        return values

    def plot_custom(self, expression: str, start: float, end: float):
        x = np.linspace(start, end, 16385)
        y, gaps = self._evaluate(expression, x)

        # Give Matplotlib a gap wherever a sampled denominator crosses zero.
        indices = np.flatnonzero(gaps)
        x = np.insert(x, indices + 1, x[indices])
        y = np.insert(y, indices + 1, np.nan)
        # Asymptote (tan, 1/x): cut off the huge values near it.
        # Otherwise only zoom if small turning points would look flat, so
        # steep curves like exp(x) keep their full height.
        zoom = "asymptote" if gaps.any() else "turning points"
        self.draw_graph(x, np.ma.masked_invalid(y), f"f(x) = {expression}",
                        zoom_y=zoom)