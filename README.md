<div align="center">

# EE202 Scientific Calculator

**A desktop scientific calculator, two-equation solver and function plotter, written in Python with PyQt6, NumPy and Matplotlib.**

Final project for EE202 (Object-Oriented Computer Programming) · King Abdulaziz University · Fall 2026 · Team A, Section CA

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![PyQt6](https://img.shields.io/badge/GUI-PyQt6-41CD52?logo=qt&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-013243?logo=numpy&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-11557C)
![Course](https://img.shields.io/badge/Course-EE202%20Fall%202026-orange)

[Features](#features) · [Getting started](#getting-started) · [Usage](#usage) · [Architecture](#architecture) · [Team](#team)

<img src="docs/images/overview.png" alt="The three pages of the app: calculator, equation solver and function plotter" width="900">

</div>

## Table of contents

- [About the project](#about-the-project)
- [Features](#features)
- [Built with](#built-with)
- [Getting started](#getting-started)
- [Usage](#usage)
- [Architecture](#architecture)
- [Project structure](#project-structure)
- [Testing](#testing)
- [Known limitations](#known-limitations)
- [Team](#team)
- [Acknowledgments](#acknowledgments)

## About the project

This application puts three tools in one window: a scientific calculator, a solver for two linear equations, and a function plotter. You switch between them from the **≡** menu at the top left of each page.

The goal of the project is to practise object-oriented design. The user interface (`main.py` and `calculator.ui`) only reads input and shows results. Every calculation is done by a separate class in the `core/` folder, and every input is checked by the `InputValidator` class before it is used.

## Features

### Scientific calculator

<img src="docs/images/calculator.png" alt="Calculator page showing 2×sin(30)+√(16) = 5" align="right" width="260">

- Basic operations `+ − × ÷`, powers `xʸ`, square root `√`, factorial `x!`, `π` and `±`.
- Trigonometry `sin`, `cos`, `tan` and their inverses, with a **DEG / RAD** switch.
- `ln`, `log` (base 10) and `eˣ`.
- **Shift** turns six keys into their second function: `√ → ln`, `xʸ → log`, `x! → eˣ`, `sin → sin⁻¹`, `cos → cos⁻¹`, `tan → tan⁻¹`.
- The whole expression is typed first and then evaluated, with the correct order of operations (brackets, then `!`, then powers, then `× ÷`, then `+ −`). For example `2+3×4^2 = 50`.
- **Ans** reuses the last result. Pressing an operator right after `=` continues from the answer.
- A missing `)` at the end closes by itself, so `sin(30` gives `0.5`.
- Clear error messages instead of crashes, such as *Cannot divide by zero* or *tan is undefined for this angle*.
- Works from the keyboard too (see [Keyboard shortcuts](#keyboard-shortcuts)).

<br clear="right">

### Two-equation solver

<img src="docs/images/solver.png" alt="Solver page showing x = 1, y = 2" align="right" width="260">

Solves the system

```
a₁x + b₁y = c₁
a₂x + b₂y = c₂
```

using `numpy.linalg.solve`. Before solving, it checks the rank of the coefficient matrix with `numpy.linalg.matrix_rank`. If the rank is below 2, the two lines are parallel or the same line, and the app shows *No unique solution* instead of a wrong answer.

<br clear="right">

### Function plotter

| Built-in function | Custom function |
| :---: | :---: |
| <img src="docs/images/plot_sin.png" alt="sin(x) from -2π to 2π" width="400"> | <img src="docs/images/plot_custom_cuberoot.png" alt="x^(1/3) from -8 to 8" width="400"> |

- Seven built-in functions: `x`, `x²`, `x³`, `sin(x)`, `cos(x)`, `eˣ`, `ln(x)`.
- **Custom function** mode plots any expression you type, for example `x^2 - 3x + 2`, `sin(2pi*x)` or `1/x`.
- Plot limits accept numbers or multiples of π: `-2pi`, `pi/2`, `3*pi/4`.
- The title shows the equation and the interval, and the x- and y-axes are drawn as black lines.
- Near an asymptote such as `tan(x)` or `1/x`, the curve is broken at the asymptote and the y-axis zooms in so the rest of the graph is still readable.
- Odd roots of negative numbers are real: `x^(1/3)` at `x = -8` gives `-2`.
- Custom expressions are read with Python's `ast` module and a fixed list of allowed functions, never with `eval()`. Typing something like `__import__('os')` only gives *Unknown function*.

## Built with

| Library | Used for |
| --- | --- |
| [PyQt6](https://www.riverbankcomputing.com/software/pyqt/) | The window, buttons and pages. The layout is designed in Qt Designer (`calculator.ui`) and loaded with `uic.loadUi`. |
| [NumPy](https://numpy.org/) | Arrays of x values for plotting and the linear algebra in the solver. |
| [Matplotlib](https://matplotlib.org/) | Drawing the graphs inside the PyQt window (`FigureCanvasQTAgg`). |
| Python standard library | `math` for the calculator, `ast`, `tokenize` and `operator` for the custom-function parser, `re` for plot limits. |

## Getting started

### Prerequisites

- **Python 3.10 or newer.** Check with `python --version`. On Windows, install it from [python.org](https://www.python.org/downloads/) and tick *Add python.exe to PATH*.
- **Git** (optional, only to clone the repository). You can also use **Code → Download ZIP** on GitHub.

### Installation (Windows)

Open PowerShell and run:

```powershell
git clone https://github.com/KAU-EE202-Projects/Scientific-Calculator.git
cd Scientific-Calculator

# Optional: keep the libraries inside the project folder
python -m venv .venv
.venv\Scripts\activate

pip install -r requirements.txt
```

On macOS or Linux the steps are the same, but activate the virtual environment with `source .venv/bin/activate`.

### Run

```powershell
python main.py
```

The calculator page opens first, in degree mode.

## Usage

### Switching pages

Click **≡** at the top left of any page and choose *Scientific Calculator*, *Equation Solver* or *Function Plotting*.

### Keyboard shortcuts

On the calculator page you can type instead of clicking:

| Key | Action |
| --- | --- |
| `0`–`9`, `.`, `(`, `)` | Type the digit or bracket |
| `+` `-` `*` `/` | Add, subtract, multiply, divide |
| `^` | Power (`xʸ`) |
| `!` | Factorial |
| `Enter` or `=` | Evaluate |
| `Backspace` | Delete the last part (a whole function name such as `sin(` at once) |
| `Esc` or `Delete` | Clear everything |

### Custom function syntax

| You can use | Examples |
| --- | --- |
| Variable `x` and constants `pi`, `e` (or `π`) | `pi*x`, `e^x` |
| Operators `+ - * / ^` (`**` also works) | `x^3 - 2x` |
| Functions `sin cos tan exp ln log sqrt abs` | `sqrt(abs(x))`, `log(x)` is base 10 |
| Implicit multiplication | `2x`, `2pi`, `(x+1)(x-1)` |

`sin`, `cos` and `tan` on the plot page use **radians**.

## Architecture

The GUI class owns one object of each logic class and calls their methods. The logic classes do not know about the window, so they can be reused or tested on their own.

| Class | File | Responsibility |
| --- | --- | --- |
| `ScientificCalculatorGUI` | `main.py` | Loads `calculator.ui`, connects buttons and keys, switches pages, shows results and error messages. |
| `ScientificCalculator` | `core/calculator.py` | Splits the expression into tokens and evaluates it with the correct order of operations. Holds the DEG / RAD mode. |
| `EquationSolver` | `core/solver.py` | Solves the 2 × 2 linear system with NumPy. |
| `InputValidator` | `core/validator.py` | Checks inputs (empty, not a number, domain errors, plot range, brackets) and raises clear `ValueError` messages. |
| `FunctionPlotter` | `core/plotter.py` | Plots the seven built-in functions on a Matplotlib canvas inside PyQt. |
| `CustomFunctionPlotter` | `core/custom_plotter.py` | Inherits `FunctionPlotter` and adds parsing and plotting of user-typed expressions. |

### UML class diagram

<details>
<summary>Click to show the full UML class diagram</summary>

![UML class diagram](docs/UML_v2.png)

</details>

`docs/UML_v1.md` is the design the team proposed at the start. `docs/UML_v2.md` matches the code as it is now.

## Project structure

```text
Scientific-Calculator/
├── main.py                  # Entry point and GUI class (ScientificCalculatorGUI)
├── calculator.ui            # Window layout made in Qt Designer
├── requirements.txt         # PyQt6, matplotlib, numpy
├── core/
│   ├── calculator.py        # ScientificCalculator: expression evaluation, DEG/RAD
│   ├── solver.py            # EquationSolver: 2x2 linear system
│   ├── validator.py         # InputValidator: input and domain checks
│   ├── plotter.py           # FunctionPlotter: built-in functions
│   └── custom_plotter.py    # CustomFunctionPlotter: user-typed expressions
└── docs/
    ├── UML_v1.md            # Proposed design
    ├── UML_v2.md / .png     # Design that matches the code
    └── images/              # Screenshots used in this README
```

## Testing

The team tested the app throughout development, by hand and with test scripts kept outside this repository. There is no automated test suite in the repository yet. You can check the main features yourself with these inputs:

| Page | Input | Expected result |
| --- | --- | --- |
| Calculator (DEG) | `sin(90)` | `1` |
| Calculator (DEG) | `2×sin(30)+√(16)` | `5` |
| Calculator | `2+3×4^2` | `50` (order of operations) |
| Calculator | `-2^2` | `-4` |
| Calculator | `5!` | `120` |
| Calculator (RAD) | `sin(π÷2)` | `1` |
| Calculator | `1÷0` | *Cannot divide by zero* |
| Calculator (DEG) | `tan(90)` | *tan is undefined for this angle* |
| Solver | `2x + 3y = 8`, `x − y = −1` | `x = 1`, `y = 2` |
| Solver | `x + y = 2`, `2x + 2y = 4` | *No unique solution* |
| Plotter | `ln(x)` from `0` to `5` | *For ln(x), the interval must start above 0* |
| Plotter (custom) | `sqrt(x)` from `-10` to `0` | *Not enough real values in this interval* |
| Plotter (custom) | `x^(1/3)` from `-8` to `8` | Curve from `-2` to `2` through the origin |

## Known limitations

- The solver handles two equations with two unknowns only.
- Trigonometric functions on the plot page always use radians; the DEG / RAD switch only affects the calculator page.
- The built-in plots use 200 points (more for long `sin` and `cos` intervals), so a very wide interval can look jagged. Custom plots use 16,385 points.

## Team

| Member | Part of the project |
| --- | --- |
| Hamzah Adel Abu-Askar (team leader) | Function plotter, custom function plotter, project files |
| Fahad Abdullah Alosaimi | GUI and connecting the buttons to the logic |
| Abdulelah Mohammed Fatani | Scientific calculator engine |
| Naif Adel Alghaith | Equation solver and order of operations |
| Abdulrahman Basurrah | Input validation |

## Acknowledgments

- Dr. Ayman I. Madbouly, EE202 instructor, Faculty of Engineering, King Abdulaziz University.
- README layout based on the [Best-README-Template](https://github.com/othneildrew/Best-README-Template), the [Standard Readme](https://github.com/RichardLitt/standard-readme) spec and the examples in [Awesome README](https://github.com/matiassingers/awesome-readme).
