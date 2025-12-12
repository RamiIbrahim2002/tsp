"""
Command-line interface for the TSP solver.

This module provides a CLI for solving TSP problems from the command line.
"""

import argparse
import sys
from pathlib import Path
from .models import Problem, Solution
from .solver import TSPSolver
from .io_handler import (
    load_problem_from_json,
    save_solution_to_json,
    export_solution_to_csv,
    create_problem_template
)
from .utils import visualize_solution, print_solution_summary, generate_random_problem


def main() -> None:
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        description="Solve the Traveling Salesman Problem with constraints",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Solve a problem using greedy algorithm
  tsp-solve problem.json --method greedy
  
  # Solve using genetic algorithm with custom parameters
  tsp-solve problem.json --method genetic --population-size 200 --generations 1000
  
  # Solve and save results
  tsp-solve problem.json --output solution.json --export-csv results.csv
  
  # Solve and visualize
  tsp-solve problem.json --visualize --save-plot solution.png
  
  # Generate a random problem
  tsp-solve --generate random_problem.json --num-cities 20
  
  # Create a problem template
  tsp-solve --template template.json --num-cities 10
        """
    )
    
    # Input/output arguments
    parser.add_argument(
        "problem_file",
        nargs="?",
        type=str,
        help="Path to the problem JSON file"
    )
    parser.add_argument(
        "-o", "--output",
        type=str,
        help="Path to save the solution JSON file"
    )
    parser.add_argument(
        "--export-csv",
        type=str,
        help="Path to export solution as CSV"
    )
    
    # Solver method arguments
    parser.add_argument(
        "-m", "--method",
        type=str,
        default="greedy",
        choices=["greedy", "genetic", "simulated_annealing"],
        help="Solving method to use (default: greedy)"
    )
    
    # Genetic algorithm parameters
    parser.add_argument(
        "--population-size",
        type=int,
        default=100,
        help="Population size for genetic algorithm (default: 100)"
    )
    parser.add_argument(
        "--generations",
        type=int,
        default=500,
        help="Number of generations for genetic algorithm (default: 500)"
    )
    parser.add_argument(
        "--mutation-rate",
        type=float,
        default=0.1,
        help="Mutation rate for genetic algorithm (default: 0.1)"
    )
    
    # Simulated annealing parameters
    parser.add_argument(
        "--initial-temp",
        type=float,
        default=1000.0,
        help="Initial temperature for simulated annealing (default: 1000.0)"
    )
    parser.add_argument(
        "--cooling-rate",
        type=float,
        default=0.995,
        help="Cooling rate for simulated annealing (default: 0.995)"
    )
    parser.add_argument(
        "--iterations",
        type=int,
        default=10000,
        help="Number of iterations for simulated annealing (default: 10000)"
    )
    
    # Visualization arguments
    parser.add_argument(
        "-v", "--visualize",
        action="store_true",
        help="Visualize the solution"
    )
    parser.add_argument(
        "--save-plot",
        type=str,
        help="Path to save the visualization"
    )
    parser.add_argument(
        "--no-show",
        action="store_true",
        help="Don't display the plot (useful with --save-plot)"
    )
    
    # Generation arguments
    parser.add_argument(
        "--generate",
        type=str,
        help="Generate a random problem and save to file"
    )
    parser.add_argument(
        "--num-cities",
        type=int,
        default=10,
        help="Number of cities for random generation (default: 10)"
    )
    parser.add_argument(
        "--template",
        type=str,
        help="Create a problem template file"
    )
    
    # Other options
    parser.add_argument(
        "-q", "--quiet",
        action="store_true",
        help="Suppress output"
    )
    
    args = parser.parse_args()
    
    # Handle template creation
    if args.template:
        create_problem_template(args.template, args.num_cities)
        return
    
    # Handle random problem generation
    if args.generate:
        problem = generate_random_problem(
            num_cities=args.num_cities,
            add_time_windows=True,
            add_impassable_routes=True,
            max_distance_before_rest=100.0
        )
        from .io_handler import save_problem_to_json
        save_problem_to_json(problem, args.generate)
        if not args.quiet:
            print(f"Random problem with {args.num_cities} cities generated: {args.generate}")
        return
    
    # Validate input
    if not args.problem_file:
        parser.print_help()
        sys.exit(1)
    
    if not Path(args.problem_file).exists():
        print(f"Error: Problem file not found: {args.problem_file}", file=sys.stderr)
        sys.exit(1)
    
    try:
        # Load problem
        if not args.quiet:
            print(f"Loading problem from {args.problem_file}...")
        problem = load_problem_from_json(args.problem_file)
        
        if not args.quiet:
            print(f"Problem loaded: {problem.num_cities()} cities")
            print(f"Vehicle capacity: {problem.vehicle.capacity}")
            if problem.impassable_routes:
                print(f"Impassable routes: {len(problem.impassable_routes)}")
        
        # Solve problem
        if not args.quiet:
            print(f"\nSolving using {args.method} method...")
        
        solver = TSPSolver(problem)
        
        if args.method == "greedy":
            solution = solver.solve(method="greedy")
        elif args.method == "genetic":
            solution = solver.solve(
                method="genetic",
                population_size=args.population_size,
                generations=args.generations,
                mutation_rate=args.mutation_rate
            )
        elif args.method == "simulated_annealing":
            solution = solver.solve(
                method="simulated_annealing",
                initial_temp=args.initial_temp,
                cooling_rate=args.cooling_rate,
                iterations=args.iterations
            )
        
        # Print summary
        if not args.quiet:
            print_solution_summary(problem, solution)
        
        # Save solution
        if args.output:
            save_solution_to_json(solution, args.output)
            if not args.quiet:
                print(f"Solution saved to {args.output}")
        
        # Export to CSV
        if args.export_csv:
            export_solution_to_csv(problem, solution, args.export_csv)
            if not args.quiet:
                print(f"Solution exported to {args.export_csv}")
        
        # Visualize
        if args.visualize or args.save_plot:
            visualize_solution(
                problem,
                solution,
                save_path=args.save_plot,
                show=not args.no_show
            )
        
        # Exit with appropriate code
        sys.exit(0 if solution.is_feasible else 1)
        
    except Exception as e:
        print(f"Error: {str(e)}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
