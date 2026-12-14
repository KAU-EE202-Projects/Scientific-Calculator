# Scientific Calculator UML (Version 2: matches the implemented code)

Version 1 (`UML_v1.md`) was the proposed design. This version shows the classes, attributes and methods as they are written in the code now. It has **six project classes**: the GUI, the input validator, the scientific calculator, the equation solver, the predefined-function plotter, and a child plotter for user-defined expressions. `QMainWindow` comes from PyQt and is not counted.

![UML class diagram v2](UML_v2.png)

## UML Class Diagram

```mermaid
classDiagram
    direction TB

    class QMainWindow {
        <<PyQt6>>
    }

    class ScientificCalculatorGUI {
        <<main.py>>
        -calc : ScientificCalculator
        -solver : EquationSolver
        -plotter : CustomFunctionPlotter
        -validator : InputValidator
        -expression : str
        -just_evaluated : bool
        -shift_on : bool
        -error_shown : bool
        -shift_keys : dict
        -normal_style : dict
        +ScientificCalculatorGUI()
        +connect_calculator() None
        +connect_solver() None
        +connect_plotter() None
        +create_menu() None
        +show_page(page, action, title: str, width: int, height: int) None
        +show_calculator() None
        +show_solver() None
        +show_plotter() None
        +button_clicked() None
        +keyPressEvent(event) None
        +press(key: str) None
        +start_new_expression(key: str) None
        +write(text: str) None
        +set_entry(text: str) None
        +toggle_sign() None
        +backspace() None
        +clear_all() None
        +equals() None
        +set_shift(on: bool) None
        +toggle_angle() None
        +show_result(text: str) None
        +show_error(message: str) None
        +solve() None
        +function_changed(index: int) None
        +plot() None
    }

    class InputValidator {
        <<core/validator.py>>
        -allowed_functions : list~str~
        +validate_not_empty(value, field_name: str) str
        +validate_numeric(value, field_name: str) float
        +validate_non_zero(value, field_name: str) float
        +validate_domain(func: str, value) float
        +validate_equation_coeffs(a1, b1, c1, a2, b2, c2) tuple
        +validate_plot_range(start: str, end: str, func: str) tuple
        +validate_custom_expression(expression: str) str
        +validate_power(base, exponent) tuple
    }

    class ScientificCalculator {
        <<core/calculator.py>>
        +FUNCTIONS : list~str~$
        -memoryValue : float
        -currentExpression : str
        -angleMode : str
        -tokens : list
        -position : int
        -validator : InputValidator
        +ScientificCalculator(mode: str)
        +set_memory(value: float) None
        +get_memory() float
        +add(a, b) float
        +subtract(a, b) float
        +multiply(a, b) float
        +divide(a, b) float
        +sin(angle) float
        +cos(angle) float
        +tan(angle) float
        +arcsin(value) float
        +arccos(value) float
        +arctan(value) float
        +ln(value) float
        +log(value) float
        +power(base, exponent) float
        +root(value, n: float) float
        +exp(value) float
        +factorial(n) float
        +pi() float
        +switch_angle_mode() None
        +clear() None
        +evaluate(expression: str, validator: InputValidator) float
        +split_into_tokens(text: str) list
        +peek() object
        +take() object
        +starts_value(token) bool
        +read_sum() float
        +read_product() float
        +read_sign() float
        +read_power() float
        +read_factorial() float
        +read_value() float
        +read_inside_brackets() float
        +apply_function(name: str, value: float) float
    }

    class EquationSolver {
        <<core/solver.py>>
        +solve_system(a1, b1, c1, a2, b2, c2) tuple
    }

    class FunctionPlotter {
        <<core/plotter.py>>
        -_figure : Figure
        -_axes : Axes
        -_canvas : FigureCanvasQTAgg
        -_num_points : int
        +FunctionPlotter()
        +parse_limit(value: str)$ float
        +plot_linear(start: float, end: float) None
        +plot_quadratic(start: float, end: float) None
        +plot_cubic(start: float, end: float) None
        +plot_sin(start: float, end: float) None
        +plot_cos(start: float, end: float) None
        +plot_exponential(start: float, end: float) None
        +plot_ln(start: float, end: float) None
        +draw_graph(x: ndarray, y: ndarray, title: str, zoom_y: str) None
        +get_canvas() FigureCanvasQTAgg
        -_trig_samples(start: float, end: float) ndarray
        -_limit_y_range(y: ndarray) None
        -_show_turning_points(y: ndarray) None
    }

    class CustomFunctionPlotter {
        <<core/custom_plotter.py>>
        +evaluate_custom(expression: str, x: ndarray) ndarray
        +plot_custom(expression: str, start: float, end: float) None
        -_evaluate(expression: str, x: ndarray) tuple
    }

    QMainWindow <|-- ScientificCalculatorGUI : inherits
    FunctionPlotter <|-- CustomFunctionPlotter : inherits

    ScientificCalculatorGUI "1" *-- "1" ScientificCalculator : owns
    ScientificCalculatorGUI "1" *-- "1" EquationSolver : owns
    ScientificCalculatorGUI "1" *-- "1" CustomFunctionPlotter : owns
    ScientificCalculatorGUI "1" *-- "1" InputValidator : owns

    ScientificCalculator ..> InputValidator : uses in evaluate()
    InputValidator ..> FunctionPlotter : uses parse_limit()
```

Notation: a method with the class's own name is the constructor (`__init__` in Python). `-` private (used inside the class), `+` public, `$` static (class-level), `*--` composition, `<|--` inheritance, `..>` dependency (uses an object without owning it).

## Class responsibilities

| Class | File | Responsibility | Important returns |
|---|---|---|---|
| `ScientificCalculatorGUI` | `main.py` | Loads `calculator.ui`, connects signals to slots, switches the three pages, reads inputs and shows results or error messages. It does no math itself. | Slots return `None` and update widgets. |
| `InputValidator` | `core/validator.py` | Checks empty and non-numeric input, division by zero, domains (√, ln, log, sin⁻¹, cos⁻¹, factorial), powers, equation coefficients, plot intervals and custom expressions. | `str`, `float` or `tuple`; raises `ValueError` with a clear message. |
| `ScientificCalculator` | `core/calculator.py` | One method per operation (add, sin, ln ...), DEG/RAD mode, the `Ans` memory, and `evaluate()`, which reads a whole typed expression in the correct order of operations. | `float`. |
| `EquationSolver` | `core/solver.py` | Solves a₁x + b₁y = c₁, a₂x + b₂y = c₂ with `numpy.linalg`. Rejects systems with no unique solution (matrix rank below 2). | `(x, y)` as floats; raises `ValueError` when there is no unique solution. |
| `FunctionPlotter` | `core/plotter.py` | One method per required function (x, x², x³, sin, cos, eˣ, ln) and one shared `draw_graph()` that adds axes, labels, grid, title with the equation and the interval. | `None`; `get_canvas()` returns the canvas placed in the GUI. |
| `CustomFunctionPlotter` | `core/custom_plotter.py` | Inherits everything from `FunctionPlotter` and adds plotting of a user-typed expression with a safe parser (no `eval()`), real odd roots, and gaps at asymptotes. | `evaluate_custom()` returns NumPy values; `plot_custom()` returns `None`. |

Module-level helper functions (not classes): `format_number()` and `error_message()` in `main.py`; `_real_power()` and `_parse_expression()` in `core/custom_plotter.py`.

## Main interaction flows

- **Calculator:** button click or key → `press()` → `equals()` → `ScientificCalculator.evaluate(expression, validator)` → its `add / sin / ln ...` methods (with `InputValidator` checks) → `show_result()`.
- **Equation solver:** Solve → `solve()` → `InputValidator.validate_equation_coeffs()` → `EquationSolver.solve_system()` → x and y in `lblResult`, or a `QMessageBox` warning.
- **Predefined plot:** Plot → `plot()` → `InputValidator.validate_plot_range()` (uses `FunctionPlotter.parse_limit()`) → `plot_sin()` etc. → `draw_graph()`.
- **Custom plot:** Plot → `validate_custom_expression()` and `validate_plot_range()` → `CustomFunctionPlotter.plot_custom()` → inherited `draw_graph()`.

## Changes from Version 1

| Version 1 (proposed) | Version 2 (implemented) | Why |
|---|---|---|
| GUI class `CasioCalculatorGUI` with `init_ui()`, `create_keypad()` | `ScientificCalculatorGUI`; the layout is loaded from `calculator.ui` (Qt Designer) | Designer builds the widgets, so no keypad code is needed. |
| GUI handlers `on_button_clicked()`, `on_solve_clicked()`, `on_plot_clicked()`, `display_result()`, `display_error()` | `press()`, `solve()`, `plot()`, `show_result()`, `show_error()`, plus page and Shift handling | Names in the final code. |
| `EquationSolver` with `determinant()` and `has_unique_solution()` | `EquationSolver.solve_system()` only | `numpy.linalg.matrix_rank()` checks for a unique solution and `numpy.linalg.solve()` finds x and y. |
| `ScientificCalculator.negate()`, `get_angle_mode()`, `factorial()` returning `int` | No `negate()`/`get_angle_mode()`; sign change is in the GUI's `toggle_sign()`; `factorial()` returns `float`; new `evaluate()` and `pi()` | The calculator reads the whole expression instead of one operation per click. |
| `FunctionPlotter` attributes `figure`, `axes`, `canvas` | `_figure`, `_axes`, `_canvas`, `_num_points`; new `parse_limit()`, `_trig_samples()`, `_limit_y_range()`, `_show_turning_points()` | Encapsulation, limits like `2*pi`, smooth sine curves, readable y-axis near asymptotes and around small turning points. |
| `FunctionPlotter.clear_plot()` | Removed | `draw_graph()` already calls `self._axes.clear()` before every new plot, and nothing in the program called `clear_plot()`. |
| `CustomFunctionPlotter` | Same name and the same two public methods, plus private `_evaluate()` | Matches the code. |
| No dependencies between logic classes | `ScientificCalculator` uses `InputValidator`; `InputValidator` uses `FunctionPlotter.parse_limit()` | Shows how the classes really talk to each other. |
