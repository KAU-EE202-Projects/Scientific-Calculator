import math
import os
import sys
import numpy as np

from PyQt6 import uic
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QAction, QActionGroup
from PyQt6.QtWidgets import QApplication, QMainWindow, QMenu, QMessageBox, QPushButton, QVBoxLayout

from core.calculator import ScientificCalculator
from core.custom_plotter import custom_plotter
from core.validator import InputValidator

UI_FILE = os.path.join(os.path.dirname(__file__), "calculator.ui")

# What each key writes in the expression (keys not listed write their own text)
KEY_TEXT = {
    "xʸ": "^",
    "x!": "!",
    "√": "√(",
    "eˣ": "e^(",
    "sin": "sin(",
    "cos": "cos(",
    "tan": "tan(",
    "sin⁻¹": "sin⁻¹(",
    "cos⁻¹": "cos⁻¹(",
    "tan⁻¹": "tan⁻¹(",
    "ln": "ln(",
    "log": "log(",
}

# After "=", these keys continue from the answer: "=" then "+" gives "Ans+"
CONTINUE_KEYS = ["+", "-", "×", "÷", "xʸ", "x!"]

# Parts that the ⌫ key deletes in one go
WHOLE_PARTS = ["sin⁻¹(", "cos⁻¹(", "tan⁻¹(", "sin(", "cos(", "tan(", "ln(", "log(", "√(", "e^(", "Ans"]

# Keyboard keys that work like calculator keys
KEYBOARD = {"*": "×", "/": "÷", "^": "xʸ", "!": "x!"}
KEYBOARD_KEYS = list("0123456789.+-()=") + ["×", "÷", "xʸ", "x!"]

MAX_LENGTH = 80

# Same order as the items of comboFunction in Designer
PLOT_KEYS = ["linear", "quadratic", "cubic", "sin", "cos", "exponential", "ln", "custom"]


class ScientificCalculatorGUI(QMainWindow):

    def __init__(self):
        super().__init__()
        uic.loadUi(UI_FILE, self)

        # Logic classes written by the team
        self.calc = ScientificCalculator(mode="degree")
        self.plotter = custom_plotter()
        self.validator = InputValidator()

        # What the calculator remembers
        self.expression = ""         # the expression being typed, e.g. "4+5×10"
        self.entry_too_long = False
        self.just_evaluated = False  # True right after "=" is pressed
        self.shift_on = False
        self.error_shown = False

        # The keys that change with Shift: button -> (normal text, Shift text)
        self.shift_keys = {
            self.btnSqrt: ("√", "ln"),
            self.btnPower: ("xʸ", "log"),
            self.btnFactorial: ("x!", "eˣ"),
            self.btnSin: ("sin", "sin⁻¹"),
            self.btnCos: ("cos", "cos⁻¹"),
            self.btnTan: ("tan", "tan⁻¹"),
        }
        # Remember the colours set in Designer, to restore them after Shift
        self.normal_style = {}
        for button in list(self.shift_keys) + [self.btnShift]:
            self.normal_style[button] = button.styleSheet()

        # Let typed keys reach the window instead of the screen
        self.screen.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.connect_calculator()
        self.connect_solver()
        self.connect_plotter()
        self.create_menu()
        self.show_calculator()

    # ================= setup =================

    def connect_calculator(self):
        for button in self.calcPage.findChildren(QPushButton):
            if button == self.btnAngle:
                button.clicked.connect(self.toggle_angle)
            elif button != self.btnMenu:
                button.clicked.connect(self.button_clicked)

    def connect_solver(self):
        self.btnSolve.clicked.connect(self.solve)

    def connect_plotter(self):
        # Put the Matplotlib canvas inside the empty plotArea from Designer
        layout = QVBoxLayout(self.plotArea)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.plotter.get_canvas())

        self.btnPlot.clicked.connect(self.plot)
        self.inputStart.returnPressed.connect(self.plot)
        self.inputEnd.returnPressed.connect(self.plot)
        self.inputExpression.returnPressed.connect(self.plot)
        self.comboFunction.currentIndexChanged.connect(self.function_changed)
        self.function_changed(self.comboFunction.currentIndex())

    def create_menu(self):
        # One ≡ menu shared by the three pages
        menu = QMenu(self)
        group = QActionGroup(self)

        self.calc_action = QAction("Scientific Calculator", self)
        self.solver_action = QAction("Equation Solver", self)
        self.plot_action = QAction("Function Plotting", self)

        for action in [self.calc_action, self.solver_action, self.plot_action]:
            action.setCheckable(True)
            group.addAction(action)
            menu.addAction(action)

        self.calc_action.triggered.connect(self.show_calculator)
        self.solver_action.triggered.connect(self.show_solver)
        self.plot_action.triggered.connect(self.show_plotter)

        self.btnMenu.setMenu(menu)
        self.btnMenu2.setMenu(menu)
        self.btnMenu3.setMenu(menu)

    # ================= pages =================

    def show_calculator(self):
        self.stackedWidget.setCurrentWidget(self.calcPage)
        self.calc_action.setChecked(True)
        self.setWindowTitle("Scientific Calculator")
        self.resize(502, 760)
        self.setFocus()  # so the keyboard works on the calculator

    def show_solver(self):
        self.stackedWidget.setCurrentWidget(self.solverPage)
        self.solver_action.setChecked(True)
        self.setWindowTitle("Equation Solver")
        self.resize(502, 430)

    def show_plotter(self):
        self.stackedWidget.setCurrentWidget(self.plotPage)
        self.plot_action.setChecked(True)
        self.setWindowTitle("Function Plotting")
        self.resize(780, 600)

    # ================= calculator page =================

    def button_clicked(self):
        self.press(self.sender().text())

    def keyPressEvent(self, event):
        # Typing on the keyboard works like pressing the keys
        if self.stackedWidget.currentWidget() != self.calcPage:
            super().keyPressEvent(event)
            return

        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.press("=")
        elif event.key() == Qt.Key.Key_Backspace:
            self.press("⌫")
        elif event.key() in (Qt.Key.Key_Escape, Qt.Key.Key_Delete):
            self.press("C")
        else:
            key = KEYBOARD.get(event.text(), event.text())
            if key in KEYBOARD_KEYS:
                self.press(key)
            else:
                super().keyPressEvent(event)

    def press(self, key):
        if self.entry_too_long and key not in ("C", "⌫"):
            self.show_error(f"Maximum {MAX_LENGTH} characters. Backspace or clear to edit.")
            return
        
        if key == "Shift":
            self.set_shift(not self.shift_on)
            return

        # A Shift function was used: Shift works for one key only
        if self.shift_on and key in [shifted for normal, shifted in self.shift_keys.values()]:
            self.set_shift(False)

        # A new key hides the error message; the expression stays so it can be fixed
        if self.error_shown:
            self.show_result("0")

        try:
            if key == "=":
                self.equals()
            elif key == "C":
                self.clear_all()
            elif key == "⌫":
                self.backspace()
            elif key == "±":
                if self.just_evaluated:
                    self.expression = "Ans"
                    self.just_evaluated = False
                self.toggle_sign()
            else:
                self.start_new_expression(key)
                self.write(KEY_TEXT.get(key, key))
        except (ValueError, ArithmeticError, TypeError) as error:
            self.show_error(error_message(error))

        if not self.just_evaluated:
            self.exprLine.setText(self.expression)

    def start_new_expression(self, key):
        # After "=", an operator continues from the answer; any other key starts again
        if not self.just_evaluated:
            return
        self.just_evaluated = False
        if key in CONTINUE_KEYS:
            self.expression = "Ans"
        else:
            self.expression = ""
            self.show_result("0")

    def write(self, text):
        self.set_entry(self.expression + text)

    def set_entry(self, text):
        if len(text) > MAX_LENGTH:
            self.entry_too_long = True
            raise ValueError(f"Maximum {MAX_LENGTH} characters. Backspace or clear to edit.")
        self.expression = text

    def toggle_sign(self):
        text = self.expression
        start = len(text)

        while start and text[start - 1] == "!":
            start -= 1

        operand = text[:start]
        if operand.endswith(")"):
            depth = 1
            start -= 1
            while start and depth:
                start -= 1
                if text[start] == ")":
                    depth += 1
                elif text[start] == "(":
                    depth -= 1

            if depth:
                raise ValueError("Check the parentheses before changing sign")

            for function in self.calc.FUNCTIONS:
                if text[:start].endswith(function):
                    start -= len(function)
                    break
        elif operand.endswith("Ans"):
            start -= 3
        elif operand.endswith("π"):
            start -= 1
        else:
            while start and (text[start - 1].isdigit() or text[start - 1] == "."):
                start -= 1

        prefix = text[:start]
        if prefix.endswith("-") and (len(prefix) == 1 or prefix[-2] in "+-×÷^("):
            prefix = prefix[:-1]
        elif prefix and prefix[-1] not in "+-×÷^(" and start < len(text):
            prefix += "×-"
        else:
            prefix += "-"

        self.set_entry(prefix + text[start:])
    def backspace(self):
        self.entry_too_long = False
        self.just_evaluated = False  # go back to editing the expression
        for part in WHOLE_PARTS:
            if self.expression.endswith(part):
                self.expression = self.expression[:-len(part)]
                return
        self.expression = self.expression[:-1]

    def clear_all(self):
        self.entry_too_long = False
        self.calc.clear()
        self.expression = ""
        self.just_evaluated = False
        self.show_result("0")

    def equals(self):
        if self.expression == "":
            return

        # Close brackets the user left open: "√(16" -> "√(16)"
        missing = self.expression.count("(") - self.expression.count(")")
        if missing > 0:
            self.set_entry(self.expression + ")" * missing)
        self.exprLine.setText(self.expression)

        result = self.calc.evaluate(self.expression, self.validator)
        text = format_number(result)

        self.calc.set_memory(result)  # the answer is kept for the Ans key
        self.exprLine.setText(self.expression + " =")
        self.show_result(text)
        self.just_evaluated = True

    def set_shift(self, on):
        self.shift_on = on
        for button, (normal, shifted) in self.shift_keys.items():
            if on:
                button.setText(shifted)
                button.setStyleSheet(self.normal_style[button] + "\nQPushButton { color: #f5c04a; }")
            else:
                button.setText(normal)
                button.setStyleSheet(self.normal_style[button])

        if on:
            self.btnShift.setStyleSheet("QPushButton { background: #f5c04a; color: #1b1c20; }")
        else:
            self.btnShift.setStyleSheet(self.normal_style[self.btnShift])

    def toggle_angle(self):
        self.calc.switch_angle_mode()
        if self.calc.angleMode == "degree":
            self.btnAngle.setText("DEG / rad")
        else:
            self.btnAngle.setText("deg / RAD")

    def show_result(self, text):
        self.screen.setText(text)
        self.screen.setStyleSheet("")
        self.error_shown = False

    def show_error(self, message):
        self.screen.setText(message)
        self.screen.setStyleSheet("color: #a01818; font-size: 17px;")
        self.error_shown = True

    # ================= solver page =================

    def solve(self):
        try:
            a1, b1, c1, a2, b2, c2 = self.validator.validate_equation_coeffs(
                self.a1.text(), self.b1.text(), self.c1.text(),
                self.a2.text(), self.b2.text(), self.c2.text())
            A = [[a1, b1], [a2, b2]]
            b = [c1, c2]

            if np.linalg.matrix_rank(A) < 2:
                raise ValueError("No reliable unique solution")

            x, y = np.linalg.solve(A, b)
            self.lblResult.setText(f"x = {format_number(round(x, 3))}\ny = {format_number(round(y, 3))}")
        except (ValueError, ArithmeticError) as error:
            self.lblResult.setText("")
            QMessageBox.warning(self, "Equation Solver", error_message(error))

    # ================= plot page =================

    def function_changed(self, index):
        # The equation box is shown only for "Custom function"
        is_custom = PLOT_KEYS[index] == "custom"
        self.lblExpression.setVisible(is_custom)
        self.inputExpression.setVisible(is_custom)

    def plot(self):
        key = PLOT_KEYS[self.comboFunction.currentIndex()]
        try:
            if key == "custom":
                expression = self.validator.validate_custom_expression(self.inputExpression.text())
            start, end = self.validator.validate_plot_range(
                self.inputStart.text(), self.inputEnd.text(), key)

            if key == "linear":
                self.plotter.plot_linear(start, end)
            elif key == "quadratic":
                self.plotter.plot_quadratic(start, end)
            elif key == "cubic":
                self.plotter.plot_cubic(start, end)
            elif key == "sin":
                self.plotter.plot_sin(start, end)
            elif key == "cos":
                self.plotter.plot_cos(start, end)
            elif key == "exponential":
                self.plotter.plot_exponential(start, end)
            elif key == "ln":
                self.plotter.plot_ln(start, end)
            else:
                self.plotter.plot_custom(expression, start, end)
        except (ValueError, ArithmeticError, TypeError, RecursionError) as error:
            QMessageBox.warning(self, "Function Plotting", error_message(error))


# ================= helpers =================

def format_number(value):
    if not math.isfinite(value):
        raise OverflowError("Result is too large")
    if value == 0:
        return "0"  # e.g. cos(90) gives 6e-17
    if value == int(value) and abs(value) < 1e15:
        return str(int(value))  # 25.0 -> 25
    return f"{value:.12g}"  # hide float noise like 0.30000000000000004


def error_message(error):
    if isinstance(error, RecursionError):
        return "Expression is too long or nested too deeply"
    if isinstance(error, ZeroDivisionError):
        return "Cannot divide by zero"
    if isinstance(error, OverflowError):
        return "Result is too large"
    if isinstance(error, TypeError) or "math domain error" in str(error) or str(error) == "":
        return "Invalid input for this operation"
    return str(error)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ScientificCalculatorGUI()
    window.show()
    sys.exit(app.exec())
