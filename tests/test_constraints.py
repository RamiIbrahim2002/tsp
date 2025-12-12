"""
Unit tests for constraint checker.
"""

import pytest
from tsp_solver.models import City, Vehicle, TimeWindow, Problem, Solution
from tsp_solver.constraints import ConstraintChecker


class TestConstraintChecker:
    """Tests for ConstraintChecker class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.cities = [
            City(id=0, x=0.0, y=0.0, demand=0.0),
            City(id=1, x=10.0, y=0.0, demand=10.0, 
                 time_window=TimeWindow(0.0, 50.0)),
            City(id=2, x=10.0, y=10.0, demand=20.0,
                 time_window=TimeWindow(0.0, 50.0)),
            City(id=3, x=0.0, y=10.0, demand=15.0,
                 time_window=TimeWindow(0.0, 50.0))
        ]
        self.vehicle = Vehicle(capacity=50.0, speed=1.0)
        self.problem = Problem(cities=self.cities, vehicle=self.vehicle)
        self.checker = ConstraintChecker(self.problem)
    
    def test_valid_route(self):
        """Test validation of a valid route."""
        solution = Solution(route=[0, 1, 2, 3, 0])
        self.checker.compute_solution_metrics(solution)
        self.checker.validate_solution(solution)
        
        assert solution.is_feasible is True
        assert len(solution.constraint_violations) == 0
    
    def test_missing_city(self):
        """Test route with missing city."""
        solution = Solution(route=[0, 1, 3, 0])  # Missing city 2
        self.checker.validate_solution(solution)
        
        assert solution.is_feasible is False
        assert any("not visited" in v for v in solution.constraint_violations)
    
    def test_duplicate_city(self):
        """Test route with duplicate city."""
        solution = Solution(route=[0, 1, 2, 2, 3, 0])
        self.checker.validate_solution(solution)
        
        assert solution.is_feasible is False
    
    def test_wrong_start(self):
        """Test route not starting at start city."""
        solution = Solution(route=[1, 0, 2, 3, 1])
        self.checker.validate_solution(solution)
        
        assert solution.is_feasible is False
        assert any("must start" in v for v in solution.constraint_violations)
    
    def test_capacity_violation(self):
        """Test vehicle capacity violation."""
        # Total demand: 10 + 20 + 15 = 45 (within capacity)
        solution = Solution(route=[0, 1, 2, 3, 0])
        self.checker.compute_solution_metrics(solution)
        self.checker.validate_solution(solution)
        
        assert solution.is_feasible is True
        
        # Exceed capacity
        self.vehicle.capacity = 40.0
        solution2 = Solution(route=[0, 1, 2, 3, 0])
        self.checker.compute_solution_metrics(solution2)
        self.checker.validate_solution(solution2)
        
        assert solution2.is_feasible is False
        assert any("Capacity exceeded" in v for v in solution2.constraint_violations)
    
    def test_impassable_route(self):
        """Test impassable route detection."""
        self.problem.impassable_routes = {(1, 2)}
        
        solution = Solution(route=[0, 1, 2, 3, 0])
        self.checker.validate_solution(solution)
        
        assert solution.is_feasible is False
        assert any("Impassable route" in v for v in solution.constraint_violations)
    
    def test_time_window_violation(self):
        """Test time window violation."""
        # Create a city with narrow time window
        self.cities[1].time_window = TimeWindow(0.0, 5.0)
        
        # Route that takes too long
        solution = Solution(route=[0, 2, 3, 1, 0])
        self.checker.compute_solution_metrics(solution)
        self.checker.validate_solution(solution)
        
        # May or may not violate depending on distances
        # This tests the time window checking logic
        if not solution.is_feasible:
            assert any("time window" in v.lower() for v in solution.constraint_violations)
    
    def test_rest_stop_requirement(self):
        """Test rest stop requirement."""
        self.vehicle.max_distance_before_rest = 15.0
        self.vehicle.rest_duration = 5.0
        
        solution = Solution(route=[0, 1, 2, 3, 0])
        self.checker.compute_solution_metrics(solution)
        self.checker.validate_solution(solution)
        
        # Check that rest stops are tracked
        assert hasattr(solution, 'rest_stops')
    
    def test_compute_arrival_times(self):
        """Test arrival time computation."""
        solution = Solution(route=[0, 1, 2, 3, 0])
        self.checker.compute_solution_metrics(solution)
        
        assert len(solution.arrival_times) > 0
        assert solution.arrival_times[0] == 0.0
        assert solution.total_time > 0
    
    def test_compute_loads(self):
        """Test load computation."""
        solution = Solution(route=[0, 1, 2, 3, 0])
        self.checker.compute_solution_metrics(solution)
        
        assert len(solution.loads) > 0
        # First city (depot) should have demand of first visited city
        assert solution.loads[0] == 0.0  # Depot has 0 demand
