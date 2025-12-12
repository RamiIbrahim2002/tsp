"""
Example script showing how to get FEASIBLE solutions.
"""

import sys
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from tsp_solver import TSPSolver
from tsp_solver.io_handler import load_problem_from_json
from tsp_solver.utils import print_solution_summary, visualize_solution


def main():
    """Run example to find feasible solutions."""
    print("="*70)
    print("TSP Solver - Finding Feasible Solutions")
    print("="*70)
    
    # Load problem
    print("\n1. Loading problem from file...")
    problem = load_problem_from_json("examples/simple_problem.json")
    print(f"   Loaded {problem.num_cities()} cities")
    print(f"   Vehicle capacity: {problem.vehicle.capacity}")
    
    # Test all three algorithms
    algorithms = [
        ("Greedy Nearest Neighbor", "greedy", {}),
        ("Genetic Algorithm", "genetic", {
            "population_size": 100,
            "generations": 500,
            "mutation_rate": 0.1
        }),
        ("Simulated Annealing", "simulated_annealing", {
            "initial_temp": 1000.0,
            "cooling_rate": 0.995,
            "iterations": 5000
        })
    ]
    
    best_solution = None
    best_algorithm = None
    best_distance = float('inf')
    
    for name, method, params in algorithms:
        print(f"\n{'='*70}")
        print(f"2. Trying: {name}")
        print(f"{'='*70}")
        
        solver = TSPSolver(problem)
        solution = solver.solve(method=method, **params)
        
        # Quick summary
        status = "✓ FEASIBLE" if solution.is_feasible else "✗ INFEASIBLE"
        print(f"   Status: {status}")
        print(f"   Distance: {solution.total_distance:.2f}")
        print(f"   Time: {solution.total_time:.2f}")
        print(f"   Violations: {len(solution.constraint_violations)}")
        
        if solution.constraint_violations:
            print(f"\n   Constraint violations:")
            for violation in solution.constraint_violations[:3]:
                print(f"   - {violation}")
        
        # Track best feasible solution
        if solution.is_feasible and solution.total_distance < best_distance:
            best_solution = solution
            best_algorithm = name
            best_distance = solution.total_distance
    
    # Show results
    print("\n" + "="*70)
    print("RESULTS")
    print("="*70)
    
    if best_solution:
        print(f"\n✓ Found feasible solution using: {best_algorithm}")
        print(f"   Distance: {best_distance:.2f}")
        print_solution_summary(problem, best_solution)
        
        # Visualize best solution
        print("\n3. Generating visualization of best solution...")
        visualize_solution(
            problem,
            best_solution,
            save_path="examples/feasible_solution.png",
            show=False
        )
        print("   Visualization saved to: examples/feasible_solution.png")
    else:
        print("\n✗ No feasible solution found with current algorithms.")
        print("   Suggestions:")
        print("   - Increase generations for genetic algorithm")
        print("   - Increase iterations for simulated annealing")
        print("   - Relax time window constraints in the problem")
        print("   - Adjust vehicle speed or capacity")
    
    print("\n" + "="*70)
    print("Example completed!")
    print("="*70)


if __name__ == "__main__":
    main()
