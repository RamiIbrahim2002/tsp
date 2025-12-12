"""
Utility functions for the TSP solver.

This module provides helper functions for visualization, distance calculations,
and route analysis.
"""

from typing import List, Tuple
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from .models import Problem, Solution, City


def visualize_solution(
    problem: Problem,
    solution: Solution,
    save_path: str = None,
    show: bool = True,
    figsize: Tuple[int, int] = (12, 10)
) -> None:
    """Visualize a TSP solution.
    
    Args:
        problem: The problem instance
        solution: The solution to visualize
        save_path: Optional path to save the figure
        show: Whether to display the figure
        figsize: Figure size (width, height)
    """
    fig, ax = plt.subplots(figsize=figsize)
    
    # Plot cities
    for city in problem.cities:
        color = 'red' if city.id == problem.start_city_id else 'blue'
        marker = 's' if city.id == problem.start_city_id else 'o'
        ax.plot(city.x, city.y, marker, color=color, markersize=10, zorder=3)
        
        # Add city labels
        label = f"{city.id}"
        if city.name:
            label = f"{city.name}\n({city.id})"
        ax.text(city.x, city.y + 0.5, label, ha='center', fontsize=8)
        
        # Show demand if present
        if city.demand > 0:
            ax.text(city.x, city.y - 0.5, f"D:{city.demand:.0f}", 
                   ha='center', fontsize=7, style='italic')
    
    # Plot route
    if solution.route:
        route_cities = [problem.get_city(city_id) for city_id in solution.route]
        x_coords = [city.x for city in route_cities]
        y_coords = [city.y for city in route_cities]
        
        ax.plot(x_coords, y_coords, 'g-', linewidth=2, alpha=0.6, zorder=1)
        
        # Add arrows to show direction
        for i in range(len(route_cities) - 1):
            dx = route_cities[i+1].x - route_cities[i].x
            dy = route_cities[i+1].y - route_cities[i].y
            ax.arrow(route_cities[i].x, route_cities[i].y, 
                    dx * 0.8, dy * 0.8,
                    head_width=0.3, head_length=0.2, 
                    fc='green', ec='green', alpha=0.4, zorder=2)
    
    # Mark rest stops
    if solution.rest_stops:
        for city_id in solution.rest_stops:
            city = problem.get_city(city_id)
            circle = Circle((city.x, city.y), 0.8, color='orange', 
                          fill=False, linewidth=2, zorder=2)
            ax.add_patch(circle)
    
    # Mark impassable routes
    for city_i_id, city_j_id in problem.impassable_routes:
        city_i = problem.get_city(city_i_id)
        city_j = problem.get_city(city_j_id)
        ax.plot([city_i.x, city_j.x], [city_i.y, city_j.y], 
               'rx--', linewidth=1, alpha=0.5, zorder=0)
    
    # Add title and info
    feasible_str = "Feasible" if solution.is_feasible else "Infeasible"
    title = f"TSP Solution - {feasible_str}\n"
    title += f"Distance: {solution.total_distance:.2f}, Time: {solution.total_time:.2f}"
    
    if solution.constraint_violations:
        title += f"\nViolations: {len(solution.constraint_violations)}"
    
    ax.set_title(title, fontsize=12, fontweight='bold')
    ax.set_xlabel('X Coordinate')
    ax.set_ylabel('Y Coordinate')
    ax.grid(True, alpha=0.3)
    ax.set_aspect('equal')
    
    # Add legend
    from matplotlib.lines import Line2D
    legend_elements = [
        Line2D([0], [0], marker='s', color='w', markerfacecolor='r', 
               markersize=10, label='Start City'),
        Line2D([0], [0], marker='o', color='w', markerfacecolor='b', 
               markersize=10, label='Other Cities'),
        Line2D([0], [0], color='g', linewidth=2, label='Route'),
        Line2D([0], [0], marker='o', color='orange', markersize=12, 
               fillstyle='none', linewidth=2, label='Rest Stop'),
    ]
    ax.legend(handles=legend_elements, loc='upper right')
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Figure saved to {save_path}")
    
    if show:
        plt.show()
    else:
        plt.close()


def print_solution_summary(problem: Problem, solution: Solution) -> None:
    """Print a detailed summary of a solution.
    
    Args:
        problem: The problem instance
        solution: The solution to summarize
    """
    print("\n" + "="*70)
    print("TSP SOLUTION SUMMARY")
    print("="*70)
    
    print(f"\nFeasibility: {'✓ FEASIBLE' if solution.is_feasible else '✗ INFEASIBLE'}")
    print(f"Total Distance: {solution.total_distance:.2f}")
    print(f"Total Time: {solution.total_time:.2f}")
    
    print(f"\nRoute ({len(solution.route)} cities):")
    print(solution.get_route_str())
    
    if solution.rest_stops:
        print(f"\nRest Stops ({len(solution.rest_stops)}):")
        print(", ".join(str(city_id) for city_id in solution.rest_stops))
    
    if solution.constraint_violations:
        print(f"\nConstraint Violations ({len(solution.constraint_violations)}):")
        for i, violation in enumerate(solution.constraint_violations, 1):
            print(f"  {i}. {violation}")
    
    if solution.arrival_times:
        print("\nDetailed Route Information:")
        print(f"{'City':<8} {'Arrival':<10} {'Load':<10} {'Time Window':<20}")
        print("-" * 50)
        
        for i, city_id in enumerate(solution.route[:-1]):  # Exclude return
            city = problem.get_city(city_id)
            arrival = solution.arrival_times[i] if i < len(solution.arrival_times) else 0
            load = solution.loads[i] if i < len(solution.loads) else 0
            tw = str(city.time_window) if city.time_window else "None"
            
            rest_marker = " *REST*" if city_id in solution.rest_stops else ""
            print(f"{city_id:<8} {arrival:<10.2f} {load:<10.2f} {tw:<20} {rest_marker}")
    
    print("\n" + "="*70 + "\n")


def calculate_route_distance(problem: Problem, route: List[int]) -> float:
    """Calculate total distance of a route.
    
    Args:
        problem: The problem instance
        route: List of city IDs
        
    Returns:
        Total distance
    """
    total = 0.0
    for i in range(len(route) - 1):
        total += problem.get_distance(route[i], route[i + 1])
    return total


def is_route_valid(problem: Problem, route: List[int]) -> bool:
    """Check if a route visits all cities exactly once.
    
    Args:
        problem: The problem instance
        route: List of city IDs
        
    Returns:
        True if route is structurally valid
    """
    if not route:
        return False
    
    if route[0] != problem.start_city_id or route[-1] != problem.start_city_id:
        return False
    
    visited = set(route[:-1])
    all_cities = {city.id for city in problem.cities}
    
    return visited == all_cities and len(route[:-1]) == len(visited)


def generate_random_problem(
    num_cities: int,
    grid_size: float = 100.0,
    max_demand: float = 50.0,
    vehicle_capacity: float = 200.0,
    add_time_windows: bool = True,
    add_impassable_routes: bool = True,
    impassable_ratio: float = 0.05,
    max_distance_before_rest: float = None
) -> Problem:
    """Generate a random TSP problem for testing.
    
    Args:
        num_cities: Number of cities to generate
        grid_size: Size of the coordinate grid
        max_demand: Maximum demand per city
        vehicle_capacity: Vehicle capacity
        add_time_windows: Whether to add time window constraints
        add_impassable_routes: Whether to add impassable routes
        impassable_ratio: Ratio of routes to make impassable
        max_distance_before_rest: Maximum distance before rest (None = no limit)
        
    Returns:
        A randomly generated Problem instance
    """
    from .models import City, Vehicle, TimeWindow, Problem
    
    # Generate cities
    cities = []
    for i in range(num_cities):
        x = np.random.uniform(0, grid_size)
        y = np.random.uniform(0, grid_size)
        demand = np.random.uniform(0, max_demand) if i > 0 else 0.0  # Start has no demand
        
        time_window = None
        if add_time_windows and i > 0:
            start = np.random.uniform(0, 50)
            duration = np.random.uniform(20, 100)
            time_window = TimeWindow(start, start + duration)
        
        cities.append(City(id=i, x=x, y=y, demand=demand, time_window=time_window))
    
    # Create vehicle
    vehicle = Vehicle(
        capacity=vehicle_capacity,
        speed=1.0,
        max_distance_before_rest=max_distance_before_rest if max_distance_before_rest else float('inf'),
        rest_duration=5.0
    )
    
    # Generate impassable routes
    impassable_routes = set()
    if add_impassable_routes:
        num_impassable = int(num_cities * (num_cities - 1) * impassable_ratio / 2)
        all_pairs = [(i, j) for i in range(num_cities) for j in range(num_cities) if i != j]
        impassable_routes = set(random.sample(all_pairs, min(num_impassable, len(all_pairs))))
    
    return Problem(
        cities=cities,
        vehicle=vehicle,
        impassable_routes=impassable_routes,
        start_city_id=0
    )
