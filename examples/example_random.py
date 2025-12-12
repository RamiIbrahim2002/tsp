"""
Example script demonstrating random problem generation and solving.
"""

import sys
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from tsp_solver import TSPSolver
from tsp_solver.utils import generate_random_problem, visualize_solution
from tsp_solver.io_handler import save_problem_to_json, save_solution_to_json


def main():
    """Generate and solve a random TSP problem."""
    print("="*70)
    print("TSP Solver - Random Problem Generator")
    print("="*70)
    
    # Generate random problem
    print("\nGenerating random problem...")
    problem = generate_random_problem(
        num_cities=15,
        grid_size=100.0,
        max_demand=30.0,
        vehicle_capacity=120.0,
        add_time_windows=True,
        add_impassable_routes=True,
        impassable_ratio=0.05,
        max_distance_before_rest=150.0
    )
    
    print(f"Generated problem with {problem.num_cities()} cities")
    print(f"Vehicle capacity: {problem.vehicle.capacity}")
    print(f"Impassable routes: {len(problem.impassable_routes)}")
    print(f"Max distance before rest: {problem.vehicle.max_distance_before_rest}")
    
    # Save problem
    save_problem_to_json(problem, "examples/random_problem.json")
    print("\nProblem saved to: examples/random_problem.json")
    
    # Solve with genetic algorithm
    print("\nSolving with Genetic Algorithm...")
    solver = TSPSolver(problem)
    solution = solver.solve(
        method="genetic",
        population_size=100,
        generations=300,
        mutation_rate=0.15
    )
    
    # Display results
    print(f"\nSolution found:")
    print(f"  Total distance: {solution.total_distance:.2f}")
    print(f"  Total time: {solution.total_time:.2f}")
    print(f"  Feasible: {solution.is_feasible}")
    print(f"  Rest stops: {len(solution.rest_stops)}")
    
    if solution.constraint_violations:
        print(f"\nConstraint violations ({len(solution.constraint_violations)}):")
        for violation in solution.constraint_violations[:5]:  # Show first 5
            print(f"  - {violation}")
    
    # Save solution
    save_solution_to_json(solution, "examples/random_solution.json")
    print("\nSolution saved to: examples/random_solution.json")
    
    # Visualize
    print("\nGenerating visualization...")
    visualize_solution(
        problem,
        solution,
        save_path="examples/random_solution.png",
        show=False
    )
    print("Visualization saved to: examples/random_solution.png")
    
    print("\n" + "="*70)
    print("Example completed!")
    print("="*70)


if __name__ == "__main__":
    main()
