"""
Core data models for the TSP solver.

This module defines the fundamental data structures used throughout the solver,
including cities, vehicles, time windows, problems, and solutions.
"""

from dataclasses import dataclass, field
from typing import List, Tuple, Optional, Set
import numpy as np


@dataclass
class TimeWindow:
    """Represents a time window during which a city can be visited.
    
    Attributes:
        start: Opening time (in minutes or hours from start)
        end: Closing time (in minutes or hours from start)
    """
    start: float
    end: float
    
    def is_valid(self, arrival_time: float) -> bool:
        """Check if an arrival time is within the time window."""
        return self.start <= arrival_time <= self.end
    
    def __repr__(self) -> str:
        return f"TimeWindow({self.start:.2f} - {self.end:.2f})"


@dataclass
class City:
    """Represents a city in the TSP problem.
    
    Attributes:
        id: Unique identifier for the city
        x: X coordinate
        y: Y coordinate
        demand: Amount of goods demanded by this city
        time_window: Optional time window for visiting this city
        name: Optional human-readable name
    """
    id: int
    x: float
    y: float
    demand: float = 0.0
    time_window: Optional[TimeWindow] = None
    name: Optional[str] = None
    
    def distance_to(self, other: "City") -> float:
        """Calculate Euclidean distance to another city."""
        return np.sqrt((self.x - other.x) ** 2 + (self.y - other.y) ** 2)
    
    def __repr__(self) -> str:
        name_str = f" ({self.name})" if self.name else ""
        return f"City{name_str}[{self.id}] at ({self.x:.2f}, {self.y:.2f})"
    
    def __hash__(self) -> int:
        return hash(self.id)
    
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, City):
            return False
        return self.id == other.id


@dataclass
class Vehicle:
    """Represents the vehicle used for the TSP tour.
    
    Attributes:
        capacity: Maximum capacity of goods the vehicle can carry
        speed: Average speed of the vehicle (distance per time unit)
        max_distance_before_rest: Maximum distance before requiring a rest stop
        rest_duration: Duration of each rest stop
    """
    capacity: float
    speed: float = 1.0
    max_distance_before_rest: float = float('inf')
    rest_duration: float = 0.0
    
    def travel_time(self, distance: float) -> float:
        """Calculate travel time for a given distance."""
        return distance / self.speed if self.speed > 0 else distance


@dataclass
class Problem:
    """Represents a complete TSP problem instance.
    
    Attributes:
        cities: List of all cities to visit
        vehicle: Vehicle specifications
        distance_matrix: Precomputed distance matrix (optional)
        impassable_routes: Set of tuples (city_i, city_j) representing blocked routes
        start_city_id: ID of the starting city (default 0)
    """
    cities: List[City]
    vehicle: Vehicle
    distance_matrix: Optional[np.ndarray] = None
    impassable_routes: Set[Tuple[int, int]] = field(default_factory=set)
    start_city_id: int = 0
    
    def __post_init__(self) -> None:
        """Initialize the distance matrix if not provided."""
        if self.distance_matrix is None:
            self._compute_distance_matrix()
        
        # Validate start city
        if not any(city.id == self.start_city_id for city in self.cities):
            raise ValueError(f"Start city {self.start_city_id} not found in cities list")
    
    def _compute_distance_matrix(self) -> None:
        """Compute the distance matrix between all cities."""
        n = len(self.cities)
        self.distance_matrix = np.zeros((n, n))
        
        for i, city_i in enumerate(self.cities):
            for j, city_j in enumerate(self.cities):
                if i != j:
                    self.distance_matrix[i][j] = city_i.distance_to(city_j)
    
    def get_distance(self, city_i_id: int, city_j_id: int) -> float:
        """Get distance between two cities by their IDs.
        
        Returns infinity if the route is impassable.
        """
        if (city_i_id, city_j_id) in self.impassable_routes:
            return float('inf')
        
        # Find indices
        idx_i = next(i for i, c in enumerate(self.cities) if c.id == city_i_id)
        idx_j = next(i for i, c in enumerate(self.cities) if c.id == city_j_id)
        
        if self.distance_matrix is not None:
            return self.distance_matrix[idx_i][idx_j]
        
        return self.cities[idx_i].distance_to(self.cities[idx_j])
    
    def get_city(self, city_id: int) -> City:
        """Get a city by its ID."""
        return next(city for city in self.cities if city.id == city_id)
    
    def num_cities(self) -> int:
        """Return the number of cities."""
        return len(self.cities)


@dataclass
class Solution:
    """Represents a solution to the TSP problem.
    
    Attributes:
        route: Ordered list of city IDs representing the tour
        total_distance: Total distance traveled
        total_time: Total time taken (including travel and rest)
        is_feasible: Whether the solution satisfies all constraints
        constraint_violations: List of constraint violations (if any)
        rest_stops: List of city IDs where rest stops were taken
        arrival_times: List of arrival times at each city
        loads: List of vehicle loads after visiting each city
    """
    route: List[int]
    total_distance: float = 0.0
    total_time: float = 0.0
    is_feasible: bool = True
    constraint_violations: List[str] = field(default_factory=list)
    rest_stops: List[int] = field(default_factory=list)
    arrival_times: List[float] = field(default_factory=list)
    loads: List[float] = field(default_factory=list)
    
    def add_violation(self, violation: str) -> None:
        """Add a constraint violation."""
        self.constraint_violations.append(violation)
        self.is_feasible = False
    
    def __repr__(self) -> str:
        feasible_str = "Feasible" if self.is_feasible else "Infeasible"
        return (f"Solution({feasible_str}, route={self.route}, "
                f"distance={self.total_distance:.2f}, time={self.total_time:.2f})")
    
    def get_route_str(self) -> str:
        """Get a string representation of the route."""
        return " -> ".join(str(city_id) for city_id in self.route)
