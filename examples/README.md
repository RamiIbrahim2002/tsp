# TSP Solver Examples

This directory contains example problems and scripts demonstrating the TSP solver.

## Example Files

### Problem Files (JSON)

1. **simple_problem.json** - A basic 5-city problem with time windows
2. **complex_problem.json** - A 7-city problem with time windows, capacity constraints, and impassable routes
3. **capacity_constrained.json** - A problem emphasizing vehicle capacity constraints

### Example Scripts

1. **example_basic.py** - Basic usage of the solver
2. **example_comparison.py** - Compare different solving algorithms
3. **example_random.py** - Generate and solve random problems

## Running Examples

### Using Python directly:

```bash
# Run basic example
python examples/example_basic.py

# Compare algorithms
python examples/example_comparison.py

# Generate random problem
python examples/example_random.py
```

### Using CLI:

```bash
# Solve simple problem
tsp-solve examples/simple_problem.json --method greedy --visualize

# Solve with genetic algorithm
tsp-solve examples/complex_problem.json --method genetic \
  --population-size 200 --generations 500 \
  --output solution.json --save-plot result.png

# Generate a random problem
tsp-solve --generate examples/my_problem.json --num-cities 20

# Create a template
tsp-solve --template examples/my_template.json --num-cities 10
```

## Example Output

Each example generates:
- Console output with solution details
- JSON files with solution data
- PNG visualizations of the routes
- CSV exports (when specified)
