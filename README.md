# TSP Solver - Travelling Salesman Problem with Constraints

[![Python Version](https://img.shields.io/badge/python-3.9%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Advanced Traveling Salesman Problem (TSP) solver with support for real-world constraints including time windows, vehicle capacity limitations, impassable routes, and mandatory rest stops.

## 🎯 Features

- **Multiple Solving Algorithms**:
  - Greedy Nearest Neighbor (fast heuristic)
  - Genetic Algorithm (evolutionary optimization)
  - Simulated Annealing (metaheuristic)

- **Real-World Constraints**:
  - ✅ Time windows for city visits
  - ✅ Vehicle capacity limitations
  - ✅ Impassable routes
  - ✅ Mandatory rest stops after distance thresholds

- **Comprehensive Tools**:
  - JSON-based problem definition
  - Solution visualization with matplotlib
  - CSV export for detailed route analysis
  - Command-line interface
  - Extensive test coverage

## 📋 Requirements

- Python 3.9+
- Poetry for dependency management

## 🚀 Installation

### Using Poetry (Recommended)

```bash
# Clone or navigate to the project directory
cd TSP

# Install dependencies
poetry install

# Activate the virtual environment
poetry shell
```

### Manual Installation

```bash
pip install numpy matplotlib scipy pytest pytest-cov
```

## 💻 Usage

### Command Line Interface

```bash
# Basic usage - solve a problem
tsp-solve examples/simple_problem.json --method greedy

# Solve and visualize
tsp-solve examples/simple_problem.json --method greedy --visualize

# Solve with genetic algorithm and save results
tsp-solve examples/complex_problem.json \
  --method genetic \
  --population-size 200 \
  --generations 1000 \
  --output solution.json \
  --export-csv results.csv \
  --save-plot visualization.png

# Solve with simulated annealing
tsp-solve examples/complex_problem.json \
  --method simulated_annealing \
  --initial-temp 1000 \
  --cooling-rate 0.995 \
  --iterations 10000

# Generate a random problem
tsp-solve --generate random_problem.json --num-cities 20

# Create a problem template
tsp-solve --template my_template.json --num-cities 10
```

### Python API

```python
from tsp_solver import TSPSolver, Problem, City, Vehicle, TimeWindow
from tsp_solver.io_handler import load_problem_from_json
from tsp_solver.utils import visualize_solution, print_solution_summary

# Load problem from JSON
problem = load_problem_from_json("examples/simple_problem.json")

# Create solver
solver = TSPSolver(problem)

# Solve with different methods
solution_greedy = solver.solve(method="greedy")
solution_genetic = solver.solve(
    method="genetic",
    population_size=100,
    generations=500,
    mutation_rate=0.1
)

# Display results
print_solution_summary(problem, solution_greedy)

# Visualize solution
visualize_solution(problem, solution_greedy, show=True)
```

### Creating a Problem Programmatically

```python
from tsp_solver import City, Vehicle, TimeWindow, Problem, TSPSolver

# Define cities
cities = [
    City(id=0, x=0.0, y=0.0, demand=0.0, name="Depot"),
    City(id=1, x=10.0, y=0.0, demand=15.0, name="Store A",
         time_window=TimeWindow(0.0, 50.0)),
    City(id=2, x=10.0, y=10.0, demand=20.0, name="Store B",
         time_window=TimeWindow(10.0, 60.0)),
    City(id=3, x=0.0, y=10.0, demand=18.0, name="Store C",
         time_window=TimeWindow(20.0, 70.0))
]

# Define vehicle
vehicle = Vehicle(
    capacity=80.0,
    speed=1.0,
    max_distance_before_rest=100.0,
    rest_duration=5.0
)

# Define impassable routes
impassable_routes = {(1, 3)}  # Can't go directly from city 1 to 3

# Create problem
problem = Problem(
    cities=cities,
    vehicle=vehicle,
    impassable_routes=impassable_routes,
    start_city_id=0
)

# Solve
solver = TSPSolver(problem)
solution = solver.solve(method="genetic", generations=500)

# Check results
print(f"Total distance: {solution.total_distance:.2f}")
print(f"Feasible: {solution.is_feasible}")
print(f"Route: {solution.get_route_str()}")
```

## 📁 Project Structure

```
TSP/
├── src/
│   └── tsp_solver/
│       ├── __init__.py          # Package initialization
│       ├── models.py            # Data models (City, Vehicle, Problem, Solution)
│       ├── constraints.py       # Constraint validation logic
│       ├── solver.py            # Solver algorithms
│       ├── utils.py             # Utility functions (visualization, etc.)
│       ├── io_handler.py        # I/O operations (JSON, CSV)
│       └── cli.py               # Command-line interface
├── tests/
│   ├── test_models.py           # Model tests
│   ├── test_constraints.py      # Constraint tests
│   ├── test_solver.py           # Solver algorithm tests
│   └── test_io.py               # I/O tests
├── examples/
│   ├── simple_problem.json      # Basic example
│   ├── complex_problem.json     # Complex example with all constraints
│   ├── capacity_constrained.json # Capacity-focused example
│   ├── example_basic.py         # Basic usage script
│   ├── example_comparison.py    # Algorithm comparison
│   └── example_random.py        # Random problem generator
├── pyproject.toml               # Poetry configuration
├── README.md                    # This file
└── .gitignore
```

## 🔧 Problem Definition Format

Problems are defined in JSON format:

```json
{
  "cities": [
    {
      "id": 0,
      "x": 0.0,
      "y": 0.0,
      "demand": 0.0,
      "name": "Depot",
      "time_window": {
        "start": 0.0,
        "end": 100.0
      }
    }
  ],
  "vehicle": {
    "capacity": 100.0,
    "speed": 1.0,
    "max_distance_before_rest": 50.0,
    "rest_duration": 5.0
  },
  "impassable_routes": [[1, 2], [3, 4]],
  "start_city_id": 0
}
```

## 🧪 Testing

Run the test suite:

```bash
# Run all tests
poetry run pytest

# Run with coverage report
poetry run pytest --cov=tsp_solver --cov-report=html

# Run specific test file
poetry run pytest tests/test_solver.py

# Run with verbose output
poetry run pytest -v
```

## 📊 Algorithm Comparison

| Algorithm | Speed | Solution Quality | Best For |
|-----------|-------|-----------------|----------|
| Greedy | ⚡⚡⚡ Fast | ⭐ Good | Quick solutions, initialization |
| Genetic Algorithm | ⚡⚡ Medium | ⭐⭐⭐ Excellent | Finding near-optimal solutions |
| Simulated Annealing | ⚡ Slow | ⭐⭐ Very Good | Escaping local optima |

## 🎓 Constraints Explained

### 1. Time Windows
Each city has an opening and closing time. The vehicle must arrive within this window.

```python
time_window = TimeWindow(start=10.0, end=50.0)
```

### 2. Vehicle Capacity
The vehicle has a maximum capacity. Total demand of visited cities cannot exceed this.

```python
vehicle = Vehicle(capacity=100.0)
city = City(demand=25.0)
```

### 3. Impassable Routes
Certain routes between cities are blocked and cannot be used.

```python
impassable_routes = {(1, 2), (3, 4)}  # Can't go 1→2 or 3→4
```

### 4. Rest Stops
After traveling a certain distance, the driver must take a rest.

```python
vehicle = Vehicle(
    max_distance_before_rest=50.0,
    rest_duration=5.0
)
```

## 📈 Performance Tips

1. **For small problems (<10 cities)**: Use greedy or simulated annealing
2. **For medium problems (10-30 cities)**: Use genetic algorithm with moderate parameters
3. **For large problems (>30 cities)**: Use genetic algorithm with large population and generations
4. **For quick approximations**: Use greedy, then refine with other methods

## 🤝 Contributing

Contributions are welcome! Please ensure all tests pass before submitting:

```bash
poetry run pytest
poetry run black src/
poetry run flake8 src/
```

## 📝 Version Management

This project follows [Semantic Versioning](https://semver.org/):
- **MAJOR**: Incompatible API changes
- **MINOR**: New functionality (backwards-compatible)
- **PATCH**: Bug fixes (backwards-compatible)

Current version: **0.1.0**

## 📄 License

This project is licensed under the MIT License.

## 👥 Authors

- Your Name <your.email@example.com>

## 🙏 Acknowledgments

This project was developed as part of TP3: Optimisation du problème de voyageur de commerce.

## 📚 References

- Traveling Salesman Problem (Wikipedia)
- Vehicle Routing Problem with Time Windows
- Genetic Algorithms in Combinatorial Optimization
- Simulated Annealing for TSP

## 🐛 Known Issues

- For very large problems (>50 cities), genetic algorithm may require significant time
- Visualization can be cluttered with many cities

## 🔮 Future Enhancements

- [ ] Multiple vehicle support (Vehicle Routing Problem)
- [ ] Dynamic time-dependent travel times
- [ ] Integration with real-world mapping APIs
- [ ] Parallel genetic algorithm implementation
- [ ] Web interface for visualization
- [ ] Additional optimization algorithms (Ant Colony, Branch and Bound)

---

**Happy Routing! 🚚📦**
