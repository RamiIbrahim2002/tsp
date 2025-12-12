# TSP Solver - Common Commands Reference

## 🚀 Quick Start

```bash
# Setup (choose one method)
./setup.sh              # Automated setup
poetry install          # Using Poetry
pip install -e .        # Using pip (in venv)
```

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run with coverage
pytest --cov=tsp_solver

# Run with HTML coverage report
pytest --cov=tsp_solver --cov-report=html

# Run specific test file
pytest tests/test_solver.py

# Run specific test
pytest tests/test_solver.py::TestTSPSolver::test_greedy_solver
```

## 💻 CLI Usage

### Basic Commands

```bash
# Show help
tsp-solve --help

# Solve a problem
tsp-solve examples/simple_problem.json

# Choose algorithm
tsp-solve examples/simple_problem.json --method greedy
tsp-solve examples/simple_problem.json --method genetic
tsp-solve examples/simple_problem.json --method simulated_annealing
```

### With Output

```bash
# Save solution
tsp-solve problem.json --output solution.json

# Export to CSV
tsp-solve problem.json --export-csv results.csv

# Visualize
tsp-solve problem.json --visualize

# Save plot
tsp-solve problem.json --save-plot route.png

# Save without displaying
tsp-solve problem.json --save-plot route.png --no-show

# Complete workflow
tsp-solve problem.json \
  --method genetic \
  --output solution.json \
  --export-csv results.csv \
  --save-plot route.png
```

### Algorithm Parameters

```bash
# Genetic Algorithm
tsp-solve problem.json \
  --method genetic \
  --population-size 200 \
  --generations 1000 \
  --mutation-rate 0.15

# Simulated Annealing
tsp-solve problem.json \
  --method simulated_annealing \
  --initial-temp 2000 \
  --cooling-rate 0.99 \
  --iterations 20000
```

### Problem Generation

```bash
# Generate random problem
tsp-solve --generate my_problem.json --num-cities 15

# Create template
tsp-solve --template template.json --num-cities 10

# Generate and solve
tsp-solve --generate test.json --num-cities 20
tsp-solve test.json --method genetic --visualize
```

## 🐍 Python API

### Basic Usage

```python
from tsp_solver import TSPSolver
from tsp_solver.io_handler import load_problem_from_json

# Load and solve
problem = load_problem_from_json("problem.json")
solver = TSPSolver(problem)
solution = solver.solve(method="greedy")

# Check results
print(f"Distance: {solution.total_distance}")
print(f"Feasible: {solution.is_feasible}")
```

### Creating Problems

```python
from tsp_solver import City, Vehicle, TimeWindow, Problem

cities = [
    City(id=0, x=0.0, y=0.0, demand=0.0),
    City(id=1, x=10.0, y=0.0, demand=15.0,
         time_window=TimeWindow(0, 50)),
]

vehicle = Vehicle(capacity=100.0, speed=1.0)
problem = Problem(cities=cities, vehicle=vehicle)
```

### Different Algorithms

```python
# Greedy
solution = solver.solve(method="greedy")

# Genetic Algorithm
solution = solver.solve(
    method="genetic",
    population_size=100,
    generations=500,
    mutation_rate=0.1
)

# Simulated Annealing
solution = solver.solve(
    method="simulated_annealing",
    initial_temp=1000.0,
    cooling_rate=0.995,
    iterations=10000
)
```

### Visualization

```python
from tsp_solver.utils import visualize_solution, print_solution_summary

# Print summary
print_solution_summary(problem, solution)

# Visualize
visualize_solution(problem, solution, show=True)

# Save visualization
visualize_solution(
    problem,
    solution,
    save_path="route.png",
    show=False
)
```

### Saving Results

```python
from tsp_solver.io_handler import (
    save_solution_to_json,
    export_solution_to_csv,
    save_problem_to_json
)

# Save solution
save_solution_to_json(solution, "solution.json")

# Export to CSV
export_solution_to_csv(problem, solution, "results.csv")

# Save problem
save_problem_to_json(problem, "problem.json")
```

### Random Generation

```python
from tsp_solver.utils import generate_random_problem

problem = generate_random_problem(
    num_cities=15,
    grid_size=100.0,
    max_demand=30.0,
    vehicle_capacity=120.0,
    add_time_windows=True,
    add_impassable_routes=True,
    max_distance_before_rest=150.0
)
```

## 📝 Examples

### Run Example Scripts

```bash
# Basic example
python examples/example_basic.py

# Compare algorithms
python examples/example_comparison.py

# Random generation
python examples/example_random.py
```

## 🔧 Development

### Code Formatting

```bash
# Format with Black
black src/ tests/

# Check with Flake8
flake8 src/ tests/

# Type check with MyPy
mypy src/
```

### Poetry Commands

```bash
# Install dependencies
poetry install

# Add dependency
poetry add numpy

# Add dev dependency
poetry add --group dev pytest

# Update dependencies
poetry update

# Show dependencies
poetry show

# Build package
poetry build

# Publish (after configuration)
poetry publish
```

### Virtual Environment

```bash
# Activate Poetry venv
poetry shell

# Or with standard venv
source venv/bin/activate

# Deactivate
deactivate
```

## 📊 Benchmarking

```python
import time

# Benchmark algorithm
start = time.time()
solution = solver.solve(method="genetic", generations=1000)
elapsed = time.time() - start

print(f"Time: {elapsed:.2f}s")
print(f"Distance: {solution.total_distance:.2f}")
```

## 🐛 Debugging

```python
# Enable detailed output
solution = solver.solve(method="genetic")

# Check violations
if not solution.is_feasible:
    for violation in solution.constraint_violations:
        print(f"Violation: {violation}")

# Inspect route details
print(f"Route: {solution.route}")
print(f"Arrival times: {solution.arrival_times}")
print(f"Loads: {solution.loads}")
print(f"Rest stops: {solution.rest_stops}")
```

## 📚 Help

```bash
# CLI help
tsp-solve --help

# Python help
python -c "from tsp_solver import TSPSolver; help(TSPSolver)"

# View documentation
cat README.md
cat QUICKSTART.md
```

## 🎯 Common Workflows

### 1. Quick Test
```bash
tsp-solve examples/simple_problem.json --method greedy --visualize
```

### 2. Production Run
```bash
tsp-solve data/problem.json \
  --method genetic \
  --population-size 200 \
  --generations 1000 \
  --output results/solution.json \
  --export-csv results/route.csv \
  --save-plot results/visualization.png \
  --quiet
```

### 3. Algorithm Comparison
```bash
for method in greedy genetic simulated_annealing; do
  echo "Testing $method..."
  tsp-solve problem.json --method $method --output "sol_$method.json"
done
```

### 4. Batch Processing
```python
import glob
from tsp_solver import TSPSolver
from tsp_solver.io_handler import load_problem_from_json

for problem_file in glob.glob("problems/*.json"):
    problem = load_problem_from_json(problem_file)
    solver = TSPSolver(problem)
    solution = solver.solve(method="genetic")
    print(f"{problem_file}: {solution.total_distance:.2f}")
```

---

**For more details, see README.md and QUICKSTART.md**
