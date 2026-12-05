import math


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
        return float(math.sin(rad))

    def cos(self, angle):
        rad = math.radians(angle) if self.angleMode == "degree" else angle
        return float(math.cos(rad))

    def tan(self, angle):
        rad = math.radians(angle) if self.angleMode == "degree" else angle
        return float(math.tan(rad))

    def arcsin(self, value):
        rad = math.asin(value)
        return float(math.degrees(rad)) if self.angleMode == "degree" else float(rad)

    def arccos(self, value):
        rad = math.acos(value)
        return float(math.degrees(rad)) if self.angleMode == "degree" else float(rad)

    def arctan(self, value):
        rad = math.atan(value)
        return float(math.degrees(rad)) if self.angleMode == "degree" else float(rad)

    def ln(self, value):
        return float(math.log(value))

    def log(self, value):
        return float(math.log10(value))

    def power(self, base, exponent):
        return float(math.pow(base, exponent))

    def root(self, value, n=2.0):
        return float(value ** (1.0 / n))
    
    def exp(self, value):
        return float(math.exp(value))
    
    def factorial(self, n):
        return float(math.factorial(int(n)))

    def pi(self):
        return float(math.pi)

    def switch_angle_mode(self):
        self.angleMode = "degree" if self.angleMode == "radian" else "radian"

    def clear(self):
        self.currentExpression = ""
import math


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
        return float(math.sin(rad))

    def cos(self, angle):
        rad = math.radians(angle) if self.angleMode == "degree" else angle
        return float(math.cos(rad))

    def tan(self, angle):
        rad = math.radians(angle) if self.angleMode == "degree" else angle
        return float(math.tan(rad))

    def arcsin(self, value):
        rad = math.asin(value)
        return float(math.degrees(rad)) if self.angleMode == "degree" else float(rad)

    def arccos(self, value):
        rad = math.acos(value)
        return float(math.degrees(rad)) if self.angleMode == "degree" else float(rad)

    def arctan(self, value):
        rad = math.atan(value)
        return float(math.degrees(rad)) if self.angleMode == "degree" else float(rad)

    def ln(self, value):
        return float(math.log(value))

    def log(self, value):
        return float(math.log10(value))

    def power(self, base, exponent):
        return float(math.pow(base, exponent))

    def root(self, value, n=2.0):
        return float(value ** (1.0 / n))

    def exp(self, value):
        return float(math.exp(value))

    def factorial(self, n):
        return float(math.factorial(int(n)))

    def pi(self):
        return float(math.pi)

    def switch_angle_mode(self):
        self.angleMode = "degree" if self.angleMode == "radian" else "radian"

    def clear(self):
        self.currentExpression = ""

    # ================= evaluating a whole expression =================
    # The user types a full expression, e.g. 4+5×10+sin(15).
    # It is read in the mathematical order, strongest first:
    #   1. brackets and functions   ( )  sin(  √(  ln( ...
    #   2. factorial                5!
    #   3. power                    2^3
    #   4. sign                     -5
    #   5. multiply and divide      ×  ÷   (also 2π, 3(4+5), 2sin(30))
    #   6. add and subtract         +  -
    # Every operation is done by the methods above (add, multiply, sin ...).

    FUNCTIONS = ["sin⁻¹", "cos⁻¹", "tan⁻¹", "sin", "cos", "tan", "ln", "log", "√", "e^"]

    def evaluate(self, expression, validator):
        self.currentExpression = expression
        self.validator = validator
        self.tokens = self.split_into_tokens(expression)
        self.position = 0

        if not self.tokens:
            raise ValueError("Syntax error")
        result = self.read_sum()
        if self.position < len(self.tokens):
            raise ValueError("Syntax error")  # something is left over, e.g. an extra ")"
        return result

    def split_into_tokens(self, text):
        # "12+sin(30)" -> [12.0, "+", "sin", "(", 30.0, ")"]
        tokens = []
        i = 0
        while i < len(text):
            char = text[i]
            if char == " ":
                i += 1
            elif char.isdigit() or char == ".":
                start = i
                while i < len(text) and (text[i].isdigit() or text[i] == "."):
                    i += 1
                number = text[start:i]
                if number == "." or number.count(".") > 1:
                    raise ValueError("Syntax error")
                tokens.append(float(number))
            elif text.startswith("Ans", i):
                tokens.append("Ans")
                i += 3
            else:
                for name in self.FUNCTIONS:
                    if text.startswith(name, i):
                        tokens.append(name)
                        i += len(name)
                        break
                else:
                    if char not in "+-×÷^!()π":
                        raise ValueError("Syntax error")
                    tokens.append(char)
                    i += 1
        return tokens

    def peek(self):
        if self.position < len(self.tokens):
            return self.tokens[self.position]
        return None

    def take(self):
        token = self.peek()
        self.position += 1
        return token

    def starts_value(self, token):
        return isinstance(token, float) or token in ("π", "Ans", "(") or token in self.FUNCTIONS

    def read_sum(self):
        result = self.read_product()
        while self.peek() in ("+", "-"):
            if self.take() == "+":
                result = self.add(result, self.read_product())
            else:
                result = self.subtract(result, self.read_product())
        return result

    def read_product(self):
        result = self.read_sign()
        while True:
            token = self.peek()
            if token == "×":
                self.take()
                result = self.multiply(result, self.read_sign())
            elif token == "÷":
                self.take()
                divisor = self.validator.validate_non_zero(self.read_sign())
                result = self.divide(result, divisor)
            elif self.starts_value(token):
                # no sign between two values means multiply: 2π, 3(4+5), 2sin(30)
                result = self.multiply(result, self.read_sign())
            else:
                return result

    def read_sign(self):
        if self.peek() == "-":
            self.take()
            return self.multiply(-1, self.read_sign())
        if self.peek() == "+":
            self.take()
            return self.read_sign()
        return self.read_power()

    def read_power(self):
        base = self.read_factorial()
        if self.peek() == "^":
            self.take()
            exponent = self.read_sign()  # allows 2^-1, and 2^3^2 = 2^(3^2)
            return self.power(base, exponent)
        return base

    def read_factorial(self):
        value = self.read_value()
        while self.peek() == "!":
            self.take()
            value = self.validator.validate_domain("factorial", value)
            if value > 170:
                raise OverflowError("Result is too large")
            value = self.factorial(value)
        return value

    def read_value(self):
        token = self.take()
        if isinstance(token, float):
            return token
        if token == "π":
            return self.pi()
        if token == "Ans":
            return self.get_memory()
        if token == "(":
            return self.read_inside_brackets()
        if token in self.FUNCTIONS:
            if self.take() != "(":
                raise ValueError("Syntax error")
            return self.apply_function(token, self.read_inside_brackets())
        raise ValueError("Syntax error")  # e.g. "5+" or "×5" or "()"

    def read_inside_brackets(self):
        value = self.read_sum()
        if self.peek() == ")":
            self.take()
        elif self.peek() is not None:
            raise ValueError("Syntax error")
        # reaching the end without ")" is allowed: the bracket closes itself
        return value

    def apply_function(self, name, value):
        value = self.validator.validate_domain(name, value)
        if name == "sin":
            return self.sin(value)
        if name == "cos":
            return self.cos(value)
        if name == "tan":
            if abs(self.cos(value)) < 1e-12:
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
        return self.exp(value)  # "e^"
