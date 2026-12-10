import ast
import math
import re


# Scientific Calculator Logic (OOP Engine)
class ScientificCalculator:
    def __init__(self, mode="radian"):
        self.memoryValue = 0.0
        self.currentExpression = ""
        self.angleMode = mode

    def set_memory(self, value):
        self.memoryValue = float(value)

    def get_memory(self):
        return self.memoryValue

    def add(self, a, b):
        return float(a) + float(b)

    def subtract(self, a, b):
        return float(a) - float(b)

    def multiply(self, a, b):
        return float(a) * float(b)

    def divide(self, a, b):
        return float(a) / float(b)

    def sin(self, angle):
        rad = math.radians(angle) if self.angleMode == "degree" else angle
        return round(math.sin(rad), 15)

    def cos(self, angle):
        rad = math.radians(angle) if self.angleMode == "degree" else angle
        return round(math.cos(rad), 15)

    def tan(self, angle):
        rad = math.radians(angle) if self.angleMode == "degree" else angle
        return round(math.tan(rad), 15)

    def arcsin(self, value):
        rad = math.asin(value)
        return math.degrees(rad) if self.angleMode == "degree" else rad

    def arccos(self, value):
        rad = math.acos(value)
        return math.degrees(rad) if self.angleMode == "degree" else rad

    def arctan(self, value):
        rad = math.atan(value)
        return math.degrees(rad) if self.angleMode == "degree" else rad

    def ln(self, value):
        return math.log(value)

    def log(self, value):
        return math.log10(value)

    def power(self, base, exponent):
        return math.pow(base, exponent)

    def root(self, value, n=2.0):
        return float(value ** (1.0 / n))

    def exp(self, value):
        return math.exp(value)

    def factorial(self, n):
        return float(math.factorial(int(n)))

    def pi(self):
        return math.pi

    def switch_angle_mode(self):
        self.angleMode = "degree" if self.angleMode == "radian" else "radian"

    def clear(self):
        self.currentExpression = ""

    # ================= evaluating a whole expression =================
    # The user types a full expression, e.g. 4+5×10+sin(15).
    # It is rewritten in Python syntax ("4+5*10+sin(15)"), then Python's own
    # ast module reads it in the correct mathematical order:
    #   brackets and functions, then powers, then × ÷, then + -
    # Every operation is then done by the methods above (add, multiply, sin ...).

    FUNCTIONS = ["sin⁻¹", "cos⁻¹", "tan⁻¹", "sin", "cos", "tan", "ln", "log", "√", "e^"]

    # Calculator text -> Python text (longer names first).
    # Spaces keep "××" from becoming "**" (a power).
    TO_PYTHON = [("sin⁻¹", "asin"), ("cos⁻¹", "acos"), ("tan⁻¹", "atan"), ("√", "sqrt"),
                 ("e^", "exp"), ("π", "pi"), ("Ans", "ans"), ("×", " * "), ("÷", " / "), ("^", " ** ")]

    # Python function name -> calculator function name
    FROM_PYTHON = {"asin": "sin⁻¹", "acos": "cos⁻¹", "atan": "tan⁻¹", "sqrt": "√", "exp": "e^"}

    def evaluate(self, expression, validator):
        self.currentExpression = expression
        self.validator = validator

        text = expression
        for old, new in self.TO_PYTHON:
            text = text.replace(old, new)
        text = re.sub(r"(?<![\d.])0+(?=\d)", "", text)  # 007 -> 7 (Python refuses leading zeros)
        text = self.wrap_factorials(self.add_hidden_multiplication(text))

        try:
            tree = ast.parse(text, mode="eval")
        except SyntaxError:
            raise ValueError("Syntax error") from None
        return self.calculate(tree.body)

    def add_hidden_multiplication(self, text):
        # 2pi -> 2*pi,  3(4+5) -> 3*(4+5),  2sin(30) -> 2*sin(30),  5!2 -> 5!*2
        text = re.sub(r"(?<=[\d.)!])(?=[a-z(])", "*", text)
        text = re.sub(r"(?<=[)!])(?=[\d.])", "*", text)
        return re.sub(r"(?<=pi|ns)(?=[\d.(a-z])", "*", text)  # after pi and ans

    def wrap_factorials(self, text):
        # Python has no "!": 5! -> fact(5),  (2+3)! -> fact((2+3)),  sqrt(9)! -> fact(sqrt(9))
        while "!" in text:
            end = text.index("!")
            start = end
            if text[start - 1:start] == ")":
                depth = 0
                while start > 0:
                    start -= 1
                    depth += {")": 1, "(": -1}.get(text[start], 0)
                    if depth == 0:
                        break
                if depth != 0:
                    raise ValueError("Syntax error")
                while start > 0 and text[start - 1].isalpha():  # function name before "("
                    start -= 1
            else:
                while start > 0 and (text[start - 1].isalnum() or text[start - 1] == "."):
                    start -= 1
            if start == end:
                raise ValueError("Syntax error")  # "!" with nothing before it
            text = text[:start] + "fact(" + text[start:end] + ")" + text[end + 1:]
        return text

    def calculate(self, node):
        # A number: 5
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return float(node.value)

        # A name: pi or ans
        if isinstance(node, ast.Name) and node.id == "pi":
            return self.pi()
        if isinstance(node, ast.Name) and node.id == "ans":
            return self.get_memory()

        # A sign: -5 or +5
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return self.multiply(-1, self.calculate(node.operand))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.UAdd):
            return self.calculate(node.operand)

        # An operation between two values: a + b, a * b, a ** b ...
        if isinstance(node, ast.BinOp):
            a = self.calculate(node.left)
            b = self.calculate(node.right)
            if isinstance(node.op, ast.Add):
                return self.add(a, b)
            if isinstance(node.op, ast.Sub):
                return self.subtract(a, b)
            if isinstance(node.op, ast.Mult):
                return self.multiply(a, b)
            if isinstance(node.op, ast.Div):
                return self.divide(a, self.validator.validate_non_zero(b))
            if isinstance(node.op, ast.Pow):
                return self.power(*self.validator.validate_power(a, b))

        # A function: sin(30), sqrt(16), fact(5) ...
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and len(node.args) == 1:
            name = node.func.id
            value = self.calculate(node.args[0])
            if name == "fact":
                value = self.validator.validate_domain("factorial", value)
                if value > 170:
                    raise OverflowError("Result is too large")
                return self.factorial(value)
            name = self.FROM_PYTHON.get(name, name)
            if name in self.FUNCTIONS:
                return self.apply_function(name, value)

        raise ValueError("Syntax error")  # anything else, e.g. "()" or "5+"

    def apply_function(self, name, value):
        value = self.validator.validate_domain(name, value)
        if name == "sin":
            return self.sin(value)
        if name == "cos":
            return self.cos(value)
        if name == "tan":
            if self.angleMode == "degree":
                at_pole = abs(math.remainder(value, 180.0)) == 90.0
            else:
                at_pole = abs(math.remainder(value, math.pi)) == math.pi / 2

            if at_pole:
                raise ValueError("tan is undefined for this angle")
            return self.tan(value)
        if name == "sin⁻¹":
            return self.arcsin(value)
        if name == "cos⁻¹":
            return self.arccos(value)
        if name == "tan⁻¹":
            return self.arctan(value)
        if name == "√":
            return self.root(value)
        if name == "ln":
            return self.ln(value)
        if name == "log":
            return self.log(value)
        return self.exp(value)  
