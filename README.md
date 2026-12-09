# EE202: Object-Oriented Scientific Calculator & Tools

![Python Version](https://img.shields.io/badge/Python-3.x-blue.svg)
![GUI Framework](https://img.shields.io/badge/GUI-PyQt5%2FPyQt6-green.svg)
![License](https://img.shields.io/badge/Course-EE202--Fall%202026-orange)

## 📌 Project Overview
This project is a desktop application developed for the **EE202 (Object-Oriented Computer Programming)** course (Fall 2026). It combines a Scientific Calculator, a Two-Linear-Equation Solver, and a Function Plotter into a single PyQt interface.

The main focus of this software is to demonstrate proper Object-Oriented Programming (OOP) design, encapsulation, clean architecture, input validation, and testing.

---

## 🎯 Core Application Components
1. **Scientific Calculator:** Supports basic operations, trigonometric functions, logarithms, exponentials, and a toggle for **Degree / Radian** modes.
2. **Equation Solver:** Solves systems of two linear equations ($a_1x + b_1y = c_1$ and $a_2x + b_2y = c_2$) with error handling for non-unique solutions.
3. **Function Plotter:** Integrates Matplotlib within PyQt to plot mathematical functions ($x, x^2, x^3, \sin(x), \cos(x), e^x, \ln(x)$) over user-defined ranges.

---

## 🏗️ Software Architecture (OOP Design)
The project strictly separates the Graphical User Interface (GUI) from the underlying calculation logic.

- `ScientificCalculatorGUI` (`main.py`): Loads `calculator.ui`, handles the three pages (calculator, equation solver, plotter), reads inputs and shows results. It calls the classes below for all calculations.
- `ScientificCalculator` (`core/calculator.py`): Scientific calculation routines, expression evaluation and Degree / Radian modes.
- `EquationSolver` (`core/solver.py`): Solves the 2x2 linear system with `numpy.linalg` and detects systems with no unique solution.
- `FunctionPlotter` (`core/plotter.py`): Draws the seven built-in functions with Matplotlib inside PyQt.
- `CustomFunctionPlotter` (`core/custom_plotter.py`): Inherits `FunctionPlotter` and plots user-typed expressions with a safe parser (no `eval()`).
- `InputValidator` (`core/validator.py`): Validates inputs and catches runtime errors (e.g., division by zero, invalid log ranges).

---

## 📁 Repository Structure
```text
Scientific-Calculator/
│── main.py                    # Main application entry point (GUI logic)
│── calculator.ui              # Qt Designer layout of the window
│── core/                      # Business logic and OOP engines
│   ├── calculator.py          # Scientific calculation engine
│   ├── solver.py              # Two-linear-equation solver
│   ├── plotter.py             # Matplotlib plotting engine (built-in functions)
│   ├── custom_plotter.py      # User-defined function parser & plotter
│   └── validator.py           # Input validation & error handling
│── docs/                      # UML diagrams: UML_v1 (proposed), UML_v2 (matches the code)
└── README.md                  # Project overview
```
