"""
TSP Solver algorithms.

This module implements various algorithms to solve the constrained TSP problem,
including greedy nearest neighbor, genetic algorithm, and simulated annealing.
"""

import random
import math
from typing import List, Optional, Tuple
import numpy as np
from .models import Problem, Solution, City
from .constraints import ConstraintChecker


class TSPSolver:
    """Main solver class for the constrained TSP problem."""
    
    def __init__(self, problem: Problem):
        """Initialize the solver with a problem instance.
        
        Args:
            problem: The TSP problem to solve
        """
        self.problem = problem
        self.constraint_checker = ConstraintChecker(problem)
    
    def solve(self, method: str = "greedy", **kwargs) -> Solution:
        """Solve the TSP problem using the specified method.
        
        Args:
            method: Solution method ("greedy", "genetic", "simulated_annealing")
            **kwargs: Additional parameters for the solver
            
        Returns:
            A solution to the problem
        """
        if method == "greedy":
            return self.greedy_nearest_neighbor()
        elif method == "genetic":
            return self.genetic_algorithm(
                population_size=kwargs.get("population_size", 100),
                generations=kwargs.get("generations", 500),
                mutation_rate=kwargs.get("mutation_rate", 0.1)
            )
        elif method == "simulated_annealing":
            return self.simulated_annealing(
                initial_temp=kwargs.get("initial_temp", 1000.0),
                cooling_rate=kwargs.get("cooling_rate", 0.995),
                iterations=kwargs.get("iterations", 10000)
            )
        else:
            raise ValueError(f"Unknown method: {method}")
    
    def greedy_nearest_neighbor(self) -> Solution:
        """Solve using greedy nearest neighbor heuristic.
        
        Returns:
            A solution constructed by always visiting the nearest unvisited city
        """
        start_id = self.problem.start_city_id
        unvisited = {city.id for city in self.problem.cities} - {start_id}
        route = [start_id]
        current_id = start_id
        
        while unvisited:
            # Find nearest unvisited city
            nearest_id = None
            min_distance = float('inf')
            
            for city_id in unvisited:
                distance = self.problem.get_distance(current_id, city_id)
                
                # Check if route is passable
                if distance < min_distance and distance != float('inf'):
                    min_distance = distance
                    nearest_id = city_id
            
            if nearest_id is None:
                # No reachable city found, try to find any valid route
                for city_id in unvisited:
                    nearest_id = city_id
                    break
            
            if nearest_id is None:
                break  # No more cities can be reached
            
            route.append(nearest_id)
            unvisited.remove(nearest_id)
            current_id = nearest_id
        
        # Return to start
        route.append(start_id)
        
        solution = Solution(route=route)
        self.constraint_checker.compute_solution_metrics(solution)
        self.constraint_checker.validate_solution(solution)
        
        return solution
    
    def genetic_algorithm(
        self,
        population_size: int = 100,
        generations: int = 500,
        mutation_rate: float = 0.1,
        elite_size: int = 20
    ) -> Solution:
        """Solve using genetic algorithm.
        
        Args:
            population_size: Number of individuals in population
            generations: Number of generations to evolve
            mutation_rate: Probability of mutation
            elite_size: Number of best individuals to keep unchanged
            
        Returns:
            Best solution found
        """
        # Initialize population
        population = self._initialize_population(population_size)
        
        best_solution = None
        best_fitness = float('inf')
        
        for generation in range(generations):
            # Evaluate fitness
            fitness_scores = [self._evaluate_fitness(route) for route in population]
            
            # Track best solution
            min_fitness_idx = np.argmin(fitness_scores)
            if fitness_scores[min_fitness_idx] < best_fitness:
                best_fitness = fitness_scores[min_fitness_idx]
                best_solution = population[min_fitness_idx][:]
            
            # Selection
            selected = self._selection(population, fitness_scores, elite_size)
            
            # Crossover
            offspring = []
            while len(offspring) < population_size - elite_size:
                parent1, parent2 = random.sample(selected, 2)
                child = self._crossover(parent1, parent2)
                offspring.append(child)
            
            # Mutation
            offspring = [self._mutate(route, mutation_rate) for route in offspring]
            
            # Create new population (elite + offspring)
            elite_indices = np.argsort(fitness_scores)[:elite_size]
            elite = [population[i] for i in elite_indices]
            population = elite + offspring
        
        # Create solution from best route
        solution = Solution(route=best_solution)
        self.constraint_checker.compute_solution_metrics(solution)
        self.constraint_checker.validate_solution(solution)
        
        return solution
    
    def simulated_annealing(
        self,
        initial_temp: float = 1000.0,
        cooling_rate: float = 0.995,
        iterations: int = 10000
    ) -> Solution:
        """Solve using simulated annealing.
        
        Args:
            initial_temp: Initial temperature
            cooling_rate: Rate at which temperature decreases
            iterations: Number of iterations
            
        Returns:
            Best solution found
        """
        # Start with greedy solution
        current_solution = self.greedy_nearest_neighbor()
        current_route = current_solution.route[:]
        current_cost = current_solution.total_distance
        
        best_route = current_route[:]
        best_cost = current_cost
        
        temperature = initial_temp
        
        for iteration in range(iterations):
            # Generate neighbor solution
            new_route = self._generate_neighbor(current_route)
            
            # Evaluate new solution
            new_solution = Solution(route=new_route)
            self.constraint_checker.compute_solution_metrics(new_solution)
            new_cost = new_solution.total_distance
            
            # Add penalty for infeasible solutions
            if not new_solution.is_feasible:
                new_cost += 1000 * len(new_solution.constraint_violations)
            
            # Acceptance probability
            delta = new_cost - current_cost
            if delta < 0 or random.random() < math.exp(-delta / temperature):
                current_route = new_route
                current_cost = new_cost
                
                # Update best solution
                if new_cost < best_cost and new_solution.is_feasible:
                    best_route = new_route
                    best_cost = new_cost
            
            # Cool down
            temperature *= cooling_rate
        
        # Create final solution
        solution = Solution(route=best_route)
        self.constraint_checker.compute_solution_metrics(solution)
        self.constraint_checker.validate_solution(solution)
        
        return solution
    
    def _initialize_population(self, size: int) -> List[List[int]]:
        """Initialize a random population of routes."""
        start_id = self.problem.start_city_id
        other_cities = [city.id for city in self.problem.cities if city.id != start_id]
        
        population = []
        for _ in range(size):
            shuffled = other_cities[:]
            random.shuffle(shuffled)
            route = [start_id] + shuffled + [start_id]
            population.append(route)
        
        return population
    
    def _evaluate_fitness(self, route: List[int]) -> float:
        """Evaluate fitness of a route (lower is better).
        
        Fitness is based on total distance plus penalties for constraint violations.
        """
        solution = Solution(route=route)
        self.constraint_checker.compute_solution_metrics(solution)
        self.constraint_checker.validate_solution(solution)
        
        fitness = solution.total_distance
        
        # Add penalties for violations
        if not solution.is_feasible:
            fitness += 10000 * len(solution.constraint_violations)
        
        return fitness
    
    def _selection(
        self,
        population: List[List[int]],
        fitness_scores: List[float],
        elite_size: int
    ) -> List[List[int]]:
        """Select individuals for reproduction using tournament selection."""
        selected = []
        
        # Get elite individuals
        elite_indices = np.argsort(fitness_scores)[:elite_size]
        selected = [population[i] for i in elite_indices]
        
        # Tournament selection for the rest
        tournament_size = 5
        while len(selected) < len(population) // 2:
            tournament_indices = random.sample(range(len(population)), tournament_size)
            tournament_fitness = [fitness_scores[i] for i in tournament_indices]
            winner_idx = tournament_indices[np.argmin(tournament_fitness)]
            selected.append(population[winner_idx])
        
        return selected
    
    def _crossover(self, parent1: List[int], parent2: List[int]) -> List[int]:
        """Perform ordered crossover (OX) between two parents."""
        start_id = self.problem.start_city_id
        
        # Extract the middle part (excluding start/end)
        p1_middle = parent1[1:-1]
        p2_middle = parent2[1:-1]
        
        if len(p1_middle) <= 2:
            return parent1[:]
        
        # Select crossover points
        point1, point2 = sorted(random.sample(range(len(p1_middle)), 2))
        
        # Create child
        child_middle = [None] * len(p1_middle)
        child_middle[point1:point2] = p1_middle[point1:point2]
        
        # Fill remaining positions from parent2
        p2_filtered = [city for city in p2_middle if city not in child_middle]
        
        j = 0
        for i in range(len(child_middle)):
            if child_middle[i] is None:
                child_middle[i] = p2_filtered[j]
                j += 1
        
        return [start_id] + child_middle + [start_id]
    
    def _mutate(self, route: List[int], mutation_rate: float) -> List[int]:
        """Mutate a route by swapping two cities."""
        if random.random() > mutation_rate:
            return route
        
        mutated = route[:]
        
        # Only mutate the middle part (exclude start/end)
        if len(mutated) <= 3:
            return mutated
        
        # Swap two random cities
        i, j = random.sample(range(1, len(mutated) - 1), 2)
        mutated[i], mutated[j] = mutated[j], mutated[i]
        
        return mutated
    
    def _generate_neighbor(self, route: List[int]) -> List[int]:
        """Generate a neighbor solution using 2-opt swap."""
        neighbor = route[:]
        
        if len(neighbor) <= 3:
            return neighbor
        
        # 2-opt swap: reverse a segment of the route
        i, j = sorted(random.sample(range(1, len(neighbor) - 1), 2))
        neighbor[i:j+1] = reversed(neighbor[i:j+1])
        
        return neighbor
