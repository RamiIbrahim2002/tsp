"""
Example script demonstrating basic TSP solver usage.
"""

import sys
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from tsp_solver import TSPSolver
from tsp_solver.io_handler import load_problem_from_json
from tsp_solver.utils import print_solution_summary, visualize_solution


def main():
    """Run example solver."""
    print("="*70)
    print("TSP Solver - Simple Example")
    print("="*70)
    
    # Load problem
    print("\n1. Loading problem from file...")
    problem = load_problem_from_json("examples/simple_problem.json")
    print(f"   Loaded {problem.num_cities()} cities")
    print(f"   Vehicle capacity: {problem.vehicle.capacity}")
    
    # Solve with greedy algorithm
    print("\n2. Solving with Greedy Nearest Neighbor...")
    solver = TSPSolver(problem)
    solution = solver.solve(method="greedy")
    
    # Print results
    print_solution_summary(problem, solution)
    
    # Visualize
    print("\n3. Generating visualization...")
    visualize_solution(
        problem,
        solution,
        save_path="examples/simple_solution.png",
        show=False
    )
    print("   Visualization saved to: examples/simple_solution.png")
    
    print("\n" + "="*70)
    print("Example completed successfully!")
    print("="*70)


if __name__ == "__main__":
    main()
