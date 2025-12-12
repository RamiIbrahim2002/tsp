"""
Unit tests for I/O operations.
"""

import pytest
import json
import tempfile
import os
from pathlib import Path
from tsp_solver.models import City, Vehicle, TimeWindow, Problem, Solution
from tsp_solver.io_handler import (
    load_problem_from_json,
    save_problem_to_json,
    save_solution_to_json,
    load_solution_from_json,
    export_solution_to_csv,
    create_problem_template
)


class TestIOHandler:
    """Tests for I/O operations."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
    
    def test_save_and_load_problem(self):
        """Test saving and loading a problem."""
        # Create a problem
        cities = [
            City(id=0, x=0.0, y=0.0, demand=0.0, name="Depot"),
            City(id=1, x=10.0, y=0.0, demand=15.0, name="City1",
                 time_window=TimeWindow(0.0, 50.0)),
            City(id=2, x=10.0, y=10.0, demand=20.0, name="City2",
                 time_window=TimeWindow(10.0, 60.0))
        ]
        vehicle = Vehicle(capacity=100.0, speed=2.0, 
                         max_distance_before_rest=50.0, rest_duration=5.0)
        impassable = {(1, 2)}
        
        problem = Problem(
            cities=cities,
            vehicle=vehicle,
            impassable_routes=impassable,
            start_city_id=0
        )
        
        # Save to file
        filepath = os.path.join(self.temp_dir, "test_problem.json")
        save_problem_to_json(problem, filepath)
        
        # Load from file
        loaded_problem = load_problem_from_json(filepath)
        
        # Verify
        assert len(loaded_problem.cities) == len(cities)
        assert loaded_problem.vehicle.capacity == vehicle.capacity
        assert loaded_problem.vehicle.speed == vehicle.speed
        assert len(loaded_problem.impassable_routes) == len(impassable)
        assert loaded_problem.start_city_id == 0
        
        # Check city details
        city0 = loaded_problem.get_city(0)
        assert city0.name == "Depot"
        assert city0.demand == 0.0
        
        city1 = loaded_problem.get_city(1)
        assert city1.time_window is not None
        assert city1.time_window.start == 0.0
        assert city1.time_window.end == 50.0
    
    def test_save_and_load_solution(self):
        """Test saving and loading a solution."""
        solution = Solution(
            route=[0, 1, 2, 3, 0],
            total_distance=45.5,
            total_time=50.0,
            is_feasible=True,
            constraint_violations=[],
            rest_stops=[2],
            arrival_times=[0.0, 10.0, 25.0, 35.0, 50.0],
            loads=[0.0, 10.0, 30.0, 45.0, 45.0]
        )
        
        # Save to file
        filepath = os.path.join(self.temp_dir, "test_solution.json")
        save_solution_to_json(solution, filepath)
        
        # Load from file
        loaded_solution = load_solution_from_json(filepath)
        
        # Verify
        assert loaded_solution.route == solution.route
        assert loaded_solution.total_distance == solution.total_distance
        assert loaded_solution.total_time == solution.total_time
        assert loaded_solution.is_feasible == solution.is_feasible
        assert loaded_solution.rest_stops == solution.rest_stops
        assert loaded_solution.arrival_times == solution.arrival_times
        assert loaded_solution.loads == solution.loads
    
    def test_export_solution_to_csv(self):
        """Test exporting solution to CSV."""
        cities = [
            City(id=0, x=0.0, y=0.0, demand=0.0, name="Depot"),
            City(id=1, x=10.0, y=0.0, demand=10.0, name="City1"),
            City(id=2, x=10.0, y=10.0, demand=15.0, name="City2")
        ]
        vehicle = Vehicle(capacity=50.0)
        problem = Problem(cities=cities, vehicle=vehicle)
        
        solution = Solution(
            route=[0, 1, 2, 0],
            total_distance=34.14,
            total_time=34.14,
            is_feasible=True,
            arrival_times=[0.0, 10.0, 24.14, 34.14],
            loads=[0.0, 10.0, 25.0, 25.0]
        )
        
        filepath = os.path.join(self.temp_dir, "test_solution.csv")
        export_solution_to_csv(problem, solution, filepath)
        
        # Check file exists
        assert os.path.exists(filepath)
        
        # Read and verify content
        with open(filepath, 'r') as f:
            content = f.read()
            assert "City ID" in content
            assert "Depot" in content
            assert "34.14" in content
    
    def test_create_problem_template(self):
        """Test creating a problem template."""
        filepath = os.path.join(self.temp_dir, "template.json")
        create_problem_template(filepath, num_cities=5)
        
        # Check file exists
        assert os.path.exists(filepath)
        
        # Load and verify
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        assert len(data["cities"]) == 5
        assert "vehicle" in data
        assert "impassable_routes" in data
        assert data["start_city_id"] == 0
    
    def test_load_invalid_file(self):
        """Test loading from non-existent file."""
        with pytest.raises(FileNotFoundError):
            load_problem_from_json("nonexistent.json")
