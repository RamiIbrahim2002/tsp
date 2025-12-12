"""
Unit tests for TSP solver algorithms.
"""

import pytest
from tsp_solver.models import City, Vehicle, Problem, Solution
from tsp_solver.solver import TSPSolver


class TestTSPSolver:
    """Tests for TSPSolver class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.cities = [
            City(id=0, x=0.0, y=0.0, demand=0.0),
            City(id=1, x=10.0, y=0.0, demand=10.0),
            City(id=2, x=10.0, y=10.0, demand=15.0),
            City(id=3, x=0.0, y=10.0, demand=12.0)
        ]
        self.vehicle = Vehicle(capacity=50.0, speed=1.0)
        self.problem = Problem(cities=self.cities, vehicle=self.vehicle)
        self.solver = TSPSolver(self.problem)
    
    def test_greedy_solver(self):
        """Test greedy nearest neighbor solver."""
        solution = self.solver.greedy_nearest_neighbor()
        
        assert solution is not None
        assert len(solution.route) == len(self.cities) + 1
        assert solution.route[0] == 0
        assert solution.route[-1] == 0
        assert solution.total_distance > 0
    
    def test_genetic_algorithm(self):
        """Test genetic algorithm solver."""
        solution = self.solver.genetic_algorithm(
            population_size=20,
            generations=50,
            mutation_rate=0.1
        )
        
        assert solution is not None
        assert len(solution.route) == len(self.cities) + 1
        assert solution.route[0] == 0
        assert solution.route[-1] == 0
    
    def test_simulated_annealing(self):
        """Test simulated annealing solver."""
        solution = self.solver.simulated_annealing(
            initial_temp=100.0,
            cooling_rate=0.95,
            iterations=100
        )
        
        assert solution is not None
        assert len(solution.route) == len(self.cities) + 1
        assert solution.route[0] == 0
        assert solution.route[-1] == 0
    
    def test_solve_method(self):
        """Test generic solve method."""
        solution = self.solver.solve(method="greedy")
        assert solution is not None
        
        with pytest.raises(ValueError):
            self.solver.solve(method="invalid_method")
    
    def test_solver_with_impassable_routes(self):
        """Test solver handles impassable routes."""
        self.problem.impassable_routes = {(1, 2)}
        solver = TSPSolver(self.problem)
        
        solution = solver.greedy_nearest_neighbor()
        
        # Check that the impassable route is not used
        route = solution.route
        for i in range(len(route) - 1):
            assert (route[i], route[i+1]) not in self.problem.impassable_routes
    
    def test_initialize_population(self):
        """Test population initialization for genetic algorithm."""
        population = self.solver._initialize_population(10)
        
        assert len(population) == 10
        for route in population:
            assert route[0] == 0
            assert route[-1] == 0
            assert len(route) == len(self.cities) + 1
    
    def test_evaluate_fitness(self):
        """Test fitness evaluation."""
        route = [0, 1, 2, 3, 0]
        fitness = self.solver._evaluate_fitness(route)
        
        assert fitness > 0
        assert isinstance(fitness, float)
    
    def test_crossover(self):
        """Test crossover operation."""
        parent1 = [0, 1, 2, 3, 0]
        parent2 = [0, 3, 2, 1, 0]
        
        child = self.solver._crossover(parent1, parent2)
        
        assert child[0] == 0
        assert child[-1] == 0
        assert len(child) == len(parent1)
        assert set(child[1:-1]) == set(parent1[1:-1])
    
    def test_mutate(self):
        """Test mutation operation."""
        route = [0, 1, 2, 3, 0]
        
        # Test with 100% mutation rate
        mutated = self.solver._mutate(route, mutation_rate=1.0)
        
        assert mutated[0] == 0
        assert mutated[-1] == 0
        assert len(mutated) == len(route)
        assert set(mutated) == set(route)
    
    def test_generate_neighbor(self):
        """Test neighbor generation."""
        route = [0, 1, 2, 3, 0]
        neighbor = self.solver._generate_neighbor(route)
        
        assert neighbor[0] == 0
        assert neighbor[-1] == 0
        assert len(neighbor) == len(route)
        assert set(neighbor) == set(route)


class TestSolverComparison:
    """Test comparing different solver methods."""
    
    def setup_method(self):
        """Set up a simple problem."""
        self.cities = [
            City(id=0, x=0.0, y=0.0),
            City(id=1, x=1.0, y=0.0),
            City(id=2, x=1.0, y=1.0),
            City(id=3, x=0.0, y=1.0)
        ]
        self.vehicle = Vehicle(capacity=100.0)
        self.problem = Problem(cities=self.cities, vehicle=self.vehicle)
    
    def test_all_methods_produce_valid_solutions(self):
        """Test that all methods produce valid solutions."""
        solver = TSPSolver(self.problem)
        
        methods = [
            ("greedy", {}),
            ("genetic", {"population_size": 20, "generations": 30}),
            ("simulated_annealing", {"iterations": 100})
        ]
        
        for method_name, kwargs in methods:
            solution = solver.solve(method=method_name, **kwargs)
            
            assert solution is not None
            assert len(solution.route) == len(self.cities) + 1
            assert solution.route[0] == self.problem.start_city_id
            assert solution.route[-1] == self.problem.start_city_id
            assert solution.total_distance > 0
