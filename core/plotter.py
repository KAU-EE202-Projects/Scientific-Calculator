# Matplotlib Plotting Engine Integrated with PyQt

# Install the libraries once, in the terminal:
#   pip install matplotlib PyQt6

#Importing Libraries
import math
import re
import numpy as np #Import numpy to convert numbers into arrays
from matplotlib.figure import Figure #importing figure class from matplotlib.figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas #Importing FigureCanvasQTAgg class to display the plot in the UI


class FunctionPlotter:

    def __init__(self):
        self._figure = Figure(tight_layout=True)  # keep the axis labels and title inside the window
        self._axes = self._figure.add_subplot(111)  # one graph: 1 row, 1 column, plot number 1
        self._canvas = FigureCanvas(self._figure)
        self._num_points = 200

    @staticmethod
    def parse_limit(value):
        text = str(value).strip().lower().replace("π", "pi").replace("−", "-")

        try:
            # Ordinary numbers, such as -2, 0.5, or 10
            result = float(text)
        except ValueError:
            # Examples: pi, -pi, 2pi, 2*pi, pi/2, 3*pi/4
            number = r"(?:\d+(?:\.\d*)?|\.\d+)"
            pattern = rf"([+-]?)\s*(?:({number})\s*\*?\s*)?pi(?:\s*/\s*({number}))?"
            match = re.fullmatch(pattern, text)

            if match is None:
                raise ValueError("Enter a number or use pi, 2*pi, or pi/2")

            sign, coefficient, denominator = match.groups()
            coefficient = float(coefficient or 1)
            denominator = float(denominator or 1)

            if denominator == 0:
                raise ValueError("The denominator of the plot limit cannot be zero")

            result = coefficient * math.pi / denominator

            if sign == "-":
                result = -result

        if not math.isfinite(result):
            raise ValueError("Plot limits must be finite numbers")

        return result

    #Setting x,y values for each type of function
    def plot_linear(self, start: float, end: float): #Setting X,Y Values for the Linear Function
        x_axes = np.linspace(start,end, self._num_points)
        y_axes = x_axes
        self.draw_graph(x_axes, y_axes, "f(x) = x")

    def plot_quadratic(self, start: float, end: float): #Setting X,Y Values for the Quadratic Function
        x_axes = np.linspace(start,end, self._num_points)
        y_axes = x_axes ** 2
        self.draw_graph(x_axes, y_axes, "f(x) = x^2")

    def plot_cubic(self, start: float, end: float): #Setting X,Y Values for the Cubic Function
        x_axes = np.linspace(start,end, self._num_points)
        y_axes = x_axes ** 3
        self.draw_graph(x_axes, y_axes, "f(x) = x^3")

    def _trig_samples(self, start, end):
        segments = (end - start) / math.tau * 32
        if not math.isfinite(segments) or segments > 65536:
            raise ValueError("Too many oscillations. Choose a narrower interval.")

        count = max(self._num_points, math.ceil(segments) + 1)
        return np.linspace(start, end, count)

    def plot_sin(self, start: float, end: float): #Setting x,y values for the sin function
        x_axes = self._trig_samples(start, end)
        y_axes = np.sin(x_axes) #Using Radian, if the User Enters in degree it must be converted to radian
        self.draw_graph(x_axes, y_axes, "f(x) = sin(x)")

    def plot_cos(self, start: float, end: float): #Setting x,y values for the cos function
        x_axes = self._trig_samples(start, end)
        y_axes = np.cos(x_axes) #Using Radian, if the User Enters in degree it must be converted to radian
        self.draw_graph(x_axes, y_axes , "f(x) = cos(x)")

    def plot_exponential(self, start: float, end: float): #Setting x,y values for the exponential function
        x_axes = np.linspace(start,end, self._num_points)
        y_axes = np.exp(x_axes)
        self.draw_graph(x_axes, y_axes, "f(x) = e^x")

    # ln(x) needs x > 0 (InputValidator.validate_plot_range checks the start)
    def plot_ln(self, start: float, end: float): #Setting x,y values for ln Function
        x_axes = np.linspace(start,end, self._num_points)
        y_axes = np.log(x_axes)
        self.draw_graph(x_axes, y_axes , "f(x) = ln(x)")

    #Setting the graph data and setting
    def draw_graph(self, x, y, title: str, zoom_y=None):
        if not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)):
            raise ValueError("Cannot plot these values. Try another interval")
        # Matplotlib adds a small margin above and below the curve. Values close to
        # the largest float (about 1.8e308) make that margin overflow and the graph
        # comes out empty, so stop with the same message instead.
        if np.max(np.abs(y)) > 1e306:
            raise ValueError("Cannot plot these values. Try another interval")

        self._axes.clear()
        self._axes.plot(x, y)
        self._axes.set_xlim(x[0], x[-1])
        # Only custom plots ask for a zoom; the built-in plots keep the full curve.
        if zoom_y == "asymptote":
            self._limit_y_range(y)
        elif zoom_y == "turning points":
            self._show_turning_points(y)

        # Draw the x-axis (y = 0) and y-axis (x = 0) as black lines.
        # Save the y-limits first so these lines do not rescale the graph.
        y_limits = self._axes.get_ylim()
        self._axes.axhline(0, color="black", linewidth=0.8)
        self._axes.axvline(0, color="black", linewidth=0.8)
        self._axes.set_ylim(y_limits)

        # Title shows the equation and the plotting interval, e.g.
        # "f(x) = sin(x),  0 ≤ x ≤ 6.28319"  (:g removes extra zeros)
        self._axes.set_title(f"{title},  {x[0]:g} ≤ x ≤ {x[-1]:g}")
        self._axes.set_xlabel("X")
        self._axes.set_ylabel("Y")
        self._axes.grid(True)
        self._canvas.draw()

    def _limit_y_range(self, y):
        # Near an asymptote (tan(x), 1/x) a few huge values make the rest of
        # the curve look flat. If the extreme 5% at each end stretch the
        # y-axis more than 10 times, zoom the y-axis onto the middle 90%.
        finite_y = np.ma.masked_invalid(y).compressed()
        low, high = np.percentile(finite_y, [5, 95])
        full_range = finite_y.max() - finite_y.min()
        if high > low and full_range > 10 * (high - low):
            margin = 0.2 * (high - low)
            self._axes.set_ylim(low - margin, high + margin)

    def _show_turning_points(self, y):
        # A curve that grows very fast, like x^2*e^x, can hide its small hills
        # and valleys: they become less than 1% of the y-axis and look flat.
        # A turning point is where the slope changes sign. If the turning
        # points are that small, zoom the y-axis onto them (2 times their
        # height above and below), so the steep part leaves the graph like Desmos.
        y = np.ma.filled(y, np.nan)
        slope = np.diff(y)
        is_turning = slope[:-1] * slope[1:] < 0
        turning_y = y[1:-1][is_turning]
        if turning_y.size < 2:
            return
        low, high = turning_y.min(), turning_y.max()
        height = high - low
        full_range = np.nanmax(y) - np.nanmin(y)
        if height > 0 and full_range > 100 * height:
            self._axes.set_ylim(low - 2 * height, high + 2 * height)

    def get_canvas(self):
        return self._canvas

    def clear_plot(self):
        self._axes.clear()
        self._canvas.draw()
