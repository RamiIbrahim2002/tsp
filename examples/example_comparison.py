"""
Example script comparing different solver algorithms.
"""

import sys
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from tsp_solver import TSPSolver
from tsp_solver.io_handler import load_problem_from_json
from tsp_solver.utils import print_solution_summary


def main():
    """Compare different solver algorithms."""
    print("="*70)
    print("TSP Solver - Algorithm Comparison")
    print("="*70)
    
    # Load problem
    problem = load_problem_from_json("examples/complex_problem.json")
    print(f"\nProblem: {problem.num_cities()} cities")
    print(f"Vehicle capacity: {problem.vehicle.capacity}")
    print(f"Impassable routes: {len(problem.impassable_routes)}")
    
    solver = TSPSolver(problem)
    
    # Test different algorithms
    algorithms = [
        ("Greedy Nearest Neighbor", "greedy", {}),
        ("Genetic Algorithm", "genetic", {
            "population_size": 50,
            "generations": 200,
            "mutation_rate": 0.1
        }),
        ("Simulated Annealing", "simulated_annealing", {
            "initial_temp": 1000.0,
            "cooling_rate": 0.995,
            "iterations": 5000
        })
    ]
    
    results = []
    
    for name, method, params in algorithms:
        print(f"\n{'='*70}")
        print(f"Testing: {name}")
        print(f"{'='*70}")
        
        solution = solver.solve(method=method, **params)
        
        results.append({
            "name": name,
            "distance": solution.total_distance,
            "time": solution.total_time,
            "feasible": solution.is_feasible,
            "violations": len(solution.constraint_violations)
        })
        
        print(f"\nResults:")
        print(f"  Distance: {solution.total_distance:.2f}")
        print(f"  Time: {solution.total_time:.2f}")
        print(f"  Feasible: {solution.is_feasible}")
        print(f"  Violations: {len(solution.constraint_violations)}")
    
    # Summary comparison
    print("\n" + "="*70)
    print("COMPARISON SUMMARY")
    print("="*70)
    print(f"{'Algorithm':<30} {'Distance':<12} {'Time':<12} {'Feasible':<10}")
    print("-"*70)
    
    for result in results:
        print(f"{result['name']:<30} {result['distance']:<12.2f} "
              f"{result['time']:<12.2f} {str(result['feasible']):<10}")
    
    # Find best solution
    feasible_results = [r for r in results if r['feasible']]
    if feasible_results:
        best = min(feasible_results, key=lambda x: x['distance'])
        print(f"\nBest feasible solution: {best['name']}")
        print(f"Distance: {best['distance']:.2f}")
    
    print("\n" + "="*70)


if __name__ == "__main__":
    main()
