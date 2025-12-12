"""
Constraint validation module.

This module implements all constraint checking logic for the TSP problem,
including time windows, vehicle capacity, impassable routes, and rest stops.
"""

from typing import List, Tuple
from .models import Problem, Solution, City


class ConstraintChecker:
    """Validates solutions against all problem constraints."""
    
    def __init__(self, problem: Problem):
        """Initialize the constraint checker with a problem instance.
        
        Args:
            problem: The TSP problem instance to validate against
        """
        self.problem = problem
    
    def validate_solution(self, solution: Solution) -> Solution:
        """Validate a solution against all constraints.
        
        Args:
            solution: The solution to validate
            
        Returns:
            The solution with updated feasibility status and violations
        """
        solution.is_feasible = True
        solution.constraint_violations = []
        
        # Check all constraints
        self._check_route_completeness(solution)
        self._check_time_windows(solution)
        self._check_vehicle_capacity(solution)
        self._check_impassable_routes(solution)
        self._check_rest_stops(solution)
        
        return solution
    
    def _check_route_completeness(self, solution: Solution) -> None:
        """Verify that all cities are visited exactly once and route returns to start."""
        route = solution.route
        
        if len(route) == 0:
            solution.add_violation("Route is empty")
            return
        
        # Check start and end
        if route[0] != self.problem.start_city_id:
            solution.add_violation(
                f"Route must start at city {self.problem.start_city_id}, "
                f"but starts at {route[0]}"
            )
        
        if route[-1] != self.problem.start_city_id:
            solution.add_violation(
                f"Route must return to start city {self.problem.start_city_id}, "
                f"but ends at {route[-1]}"
            )
        
        # Check all cities visited exactly once (excluding return to start)
        visited = set(route[:-1])  # Exclude the final return to start
        all_city_ids = {city.id for city in self.problem.cities}
        
        if visited != all_city_ids:
            missing = all_city_ids - visited
            extra = visited - all_city_ids
            
            if missing:
                solution.add_violation(f"Cities not visited: {missing}")
            if extra:
                solution.add_violation(f"Unknown cities in route: {extra}")
        
        # Check for duplicates (excluding the final return)
        if len(route[:-1]) != len(visited):
            solution.add_violation("Some cities are visited multiple times")
    
    def _check_time_windows(self, solution: Solution) -> None:
        """Verify that all cities are visited within their time windows."""
        if not solution.arrival_times:
            self._compute_arrival_times(solution)
        
        for i, city_id in enumerate(solution.route[:-1]):  # Exclude return to start
            city = self.problem.get_city(city_id)
            
            if city.time_window is not None:
                arrival_time = solution.arrival_times[i]
                
                if not city.time_window.is_valid(arrival_time):
                    solution.add_violation(
                        f"City {city_id} visited at {arrival_time:.2f}, "
                        f"outside time window {city.time_window}"
                    )
    
    def _compute_arrival_times(self, solution: Solution) -> None:
        """Compute arrival times at each city in the route."""
        solution.arrival_times = []
        current_time = 0.0
        distance_since_rest = 0.0
        
        for i in range(len(solution.route) - 1):
            solution.arrival_times.append(current_time)
            
            current_city_id = solution.route[i]
            next_city_id = solution.route[i + 1]
            
            distance = self.problem.get_distance(current_city_id, next_city_id)
            travel_time = self.problem.vehicle.travel_time(distance)
            
            distance_since_rest += distance
            
            # Check if rest stop needed
            if distance_since_rest >= self.problem.vehicle.max_distance_before_rest:
                current_time += self.problem.vehicle.rest_duration
                distance_since_rest = 0.0
                if current_city_id not in solution.rest_stops:
                    solution.rest_stops.append(current_city_id)
            
            current_time += travel_time
        
        # Add final arrival time (return to start)
        solution.arrival_times.append(current_time)
        solution.total_time = current_time
    
    def _check_vehicle_capacity(self, solution: Solution) -> None:
        """Verify that vehicle capacity is never exceeded."""
        if not solution.loads:
            self._compute_loads(solution)
        
        for i, load in enumerate(solution.loads):
            if load > self.problem.vehicle.capacity:
                city_id = solution.route[i]
                solution.add_violation(
                    f"Capacity exceeded at city {city_id}: "
                    f"load={load:.2f}, capacity={self.problem.vehicle.capacity:.2f}"
                )
    
    def _compute_loads(self, solution: Solution) -> None:
        """Compute vehicle load after visiting each city."""
        solution.loads = []
        current_load = 0.0
        
        for city_id in solution.route[:-1]:  # Exclude return to start
            city = self.problem.get_city(city_id)
            
            # At start city, reset load (assuming we can reload)
            if city_id == self.problem.start_city_id and current_load > 0:
                current_load = 0.0
            
            current_load += city.demand
            solution.loads.append(current_load)
        
        # Add final load (should be same as last)
        if solution.loads:
            solution.loads.append(solution.loads[-1])
    
    def _check_impassable_routes(self, solution: Solution) -> None:
        """Verify that no impassable routes are used."""
        for i in range(len(solution.route) - 1):
            city_i = solution.route[i]
            city_j = solution.route[i + 1]
            
            if (city_i, city_j) in self.problem.impassable_routes:
                solution.add_violation(
                    f"Impassable route used: {city_i} -> {city_j}"
                )
    
    def _check_rest_stops(self, solution: Solution) -> None:
        """Verify that rest stops are taken when required."""
        distance_since_rest = 0.0
        max_distance = self.problem.vehicle.max_distance_before_rest
        
        if max_distance == float('inf'):
            return  # No rest stops required
        
        for i in range(len(solution.route) - 1):
            city_i = solution.route[i]
            city_j = solution.route[i + 1]
            
            distance = self.problem.get_distance(city_i, city_j)
            distance_since_rest += distance
            
            # If we've taken a rest at this city, reset
            if city_i in solution.rest_stops:
                distance_since_rest = distance
            
            # Check if we exceeded max distance
            if distance_since_rest > max_distance * 1.1:  # 10% tolerance
                solution.add_violation(
                    f"Traveled {distance_since_rest:.2f} without rest, "
                    f"exceeds maximum {max_distance:.2f}"
                )
    
    def compute_solution_metrics(self, solution: Solution) -> None:
        """Compute all metrics for a solution (distance, time, loads, etc.)."""
        # Compute total distance
        total_distance = 0.0
        for i in range(len(solution.route) - 1):
            city_i = solution.route[i]
            city_j = solution.route[i + 1]
            total_distance += self.problem.get_distance(city_i, city_j)
        
        solution.total_distance = total_distance
        
        # Compute arrival times and loads
        self._compute_arrival_times(solution)
        self._compute_loads(solution)
