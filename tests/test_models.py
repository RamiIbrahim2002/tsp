"""
Unit tests for TSP solver models.
"""

import pytest
import numpy as np
from tsp_solver.models import City, Vehicle, TimeWindow, Problem, Solution


class TestCity:
    """Tests for City class."""
    
    def test_city_creation(self):
        """Test creating a city."""
        city = City(id=1, x=10.0, y=20.0, demand=5.0, name="Test City")
        assert city.id == 1
        assert city.x == 10.0
        assert city.y == 20.0
        assert city.demand == 5.0
        assert city.name == "Test City"
    
    def test_city_distance(self):
        """Test distance calculation between cities."""
        city1 = City(id=1, x=0.0, y=0.0)
        city2 = City(id=2, x=3.0, y=4.0)
        
        distance = city1.distance_to(city2)
        assert distance == pytest.approx(5.0)
    
    def test_city_equality(self):
        """Test city equality based on ID."""
        city1 = City(id=1, x=0.0, y=0.0)
        city2 = City(id=1, x=10.0, y=10.0)
        city3 = City(id=2, x=0.0, y=0.0)
        
        assert city1 == city2
        assert city1 != city3


class TestTimeWindow:
    """Tests for TimeWindow class."""
    
    def test_time_window_valid(self):
        """Test time window validation."""
        tw = TimeWindow(start=10.0, end=20.0)
        
        assert tw.is_valid(10.0)
        assert tw.is_valid(15.0)
        assert tw.is_valid(20.0)
        assert not tw.is_valid(9.0)
        assert not tw.is_valid(21.0)


class TestVehicle:
    """Tests for Vehicle class."""
    
    def test_vehicle_creation(self):
        """Test creating a vehicle."""
        vehicle = Vehicle(
            capacity=100.0,
            speed=2.0,
            max_distance_before_rest=50.0,
            rest_duration=5.0
        )
        
        assert vehicle.capacity == 100.0
        assert vehicle.speed == 2.0
        assert vehicle.max_distance_before_rest == 50.0
        assert vehicle.rest_duration == 5.0
    
    def test_vehicle_travel_time(self):
        """Test travel time calculation."""
        vehicle = Vehicle(capacity=100.0, speed=2.0)
        
        travel_time = vehicle.travel_time(10.0)
        assert travel_time == 5.0


class TestProblem:
    """Tests for Problem class."""
    
    def test_problem_creation(self):
        """Test creating a problem."""
        cities = [
            City(id=0, x=0.0, y=0.0),
            City(id=1, x=10.0, y=0.0),
            City(id=2, x=0.0, y=10.0)
        ]
        vehicle = Vehicle(capacity=100.0)
        
        problem = Problem(cities=cities, vehicle=vehicle)
        
        assert len(problem.cities) == 3
        assert problem.vehicle.capacity == 100.0
        assert problem.start_city_id == 0
    
    def test_problem_distance_matrix(self):
        """Test automatic distance matrix computation."""
        cities = [
            City(id=0, x=0.0, y=0.0),
            City(id=1, x=3.0, y=0.0),
            City(id=2, x=0.0, y=4.0)
        ]
        vehicle = Vehicle(capacity=100.0)
        
        problem = Problem(cities=cities, vehicle=vehicle)
        
        assert problem.distance_matrix is not None
        assert problem.distance_matrix.shape == (3, 3)
        assert problem.get_distance(0, 1) == pytest.approx(3.0)
        assert problem.get_distance(0, 2) == pytest.approx(4.0)
    
    def test_problem_impassable_routes(self):
        """Test impassable routes."""
        cities = [
            City(id=0, x=0.0, y=0.0),
            City(id=1, x=10.0, y=0.0)
        ]
        vehicle = Vehicle(capacity=100.0)
        impassable = {(0, 1)}
        
        problem = Problem(
            cities=cities,
            vehicle=vehicle,
            impassable_routes=impassable
        )
        
        assert problem.get_distance(0, 1) == float('inf')
        assert problem.get_distance(1, 0) != float('inf')


class TestSolution:
    """Tests for Solution class."""
    
    def test_solution_creation(self):
        """Test creating a solution."""
        solution = Solution(
            route=[0, 1, 2, 0],
            total_distance=30.0,
            total_time=30.0
        )
        
        assert solution.route == [0, 1, 2, 0]
        assert solution.total_distance == 30.0
        assert solution.is_feasible is True
    
    def test_solution_violations(self):
        """Test adding constraint violations."""
        solution = Solution(route=[0, 1, 0])
        
        assert solution.is_feasible is True
        
        solution.add_violation("Test violation")
        
        assert solution.is_feasible is False
        assert len(solution.constraint_violations) == 1
        assert "Test violation" in solution.constraint_violations
