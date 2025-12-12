"""
TSP Solver - Advanced Traveling Salesman Problem solver with constraints.

This package provides tools to solve the Traveling Salesman Problem with
various real-world constraints including time windows, vehicle capacity,
impassable routes, and mandatory rest stops.
"""

__version__ = "0.1.0"
__author__ = "Your Name"

from .models import City, Vehicle, TimeWindow, Problem, Solution
from .solver import TSPSolver
from .constraints import ConstraintChecker

__all__ = [
    "City",
    "Vehicle",
    "TimeWindow",
    "Problem",
    "Solution",
    "TSPSolver",
    "ConstraintChecker",
]
