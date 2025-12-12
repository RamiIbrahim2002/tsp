"""
Input/Output handling for TSP problems and solutions.

This module provides functions to load problem data from files
and save solutions in various formats.
"""

import json
from typing import Dict, Any, List
from pathlib import Path
from .models import City, Vehicle, TimeWindow, Problem, Solution


def load_problem_from_json(filepath: str) -> Problem:
    """Load a TSP problem from a JSON file.
    
    Args:
        filepath: Path to the JSON file
        
    Returns:
        A Problem instance
        
    Expected JSON format:
    {
        "cities": [
            {"id": 0, "x": 0.0, "y": 0.0, "demand": 0.0, "name": "Depot",
             "time_window": {"start": 0, "end": 100}},
            ...
        ],
        "vehicle": {
            "capacity": 200.0,
            "speed": 1.0,
            "max_distance_before_rest": 50.0,
            "rest_duration": 5.0
        },
        "impassable_routes": [[1, 2], [3, 4]],
        "start_city_id": 0
    }
    """
    with open(filepath, 'r') as f:
        data = json.load(f)
    
    # Parse cities
    cities = []
    for city_data in data["cities"]:
        time_window = None
        if "time_window" in city_data and city_data["time_window"]:
            tw = city_data["time_window"]
            time_window = TimeWindow(start=tw["start"], end=tw["end"])
        
        city = City(
            id=city_data["id"],
            x=city_data["x"],
            y=city_data["y"],
            demand=city_data.get("demand", 0.0),
            time_window=time_window,
            name=city_data.get("name")
        )
        cities.append(city)
    
    # Parse vehicle
    vehicle_data = data["vehicle"]
    vehicle = Vehicle(
        capacity=vehicle_data["capacity"],
        speed=vehicle_data.get("speed", 1.0),
        max_distance_before_rest=vehicle_data.get("max_distance_before_rest", float('inf')),
        rest_duration=vehicle_data.get("rest_duration", 0.0)
    )
    
    # Parse impassable routes
    impassable_routes = set()
    if "impassable_routes" in data:
        for route in data["impassable_routes"]:
            impassable_routes.add(tuple(route))
    
    start_city_id = data.get("start_city_id", 0)
    
    return Problem(
        cities=cities,
        vehicle=vehicle,
        impassable_routes=impassable_routes,
        start_city_id=start_city_id
    )


def save_problem_to_json(problem: Problem, filepath: str) -> None:
    """Save a TSP problem to a JSON file.
    
    Args:
        problem: The problem to save
        filepath: Path to save the JSON file
    """
    data = {
        "cities": [],
        "vehicle": {
            "capacity": problem.vehicle.capacity,
            "speed": problem.vehicle.speed,
            "max_distance_before_rest": problem.vehicle.max_distance_before_rest,
            "rest_duration": problem.vehicle.rest_duration
        },
        "impassable_routes": list(problem.impassable_routes),
        "start_city_id": problem.start_city_id
    }
    
    for city in problem.cities:
        city_data = {
            "id": city.id,
            "x": city.x,
            "y": city.y,
            "demand": city.demand
        }
        
        if city.name:
            city_data["name"] = city.name
        
        if city.time_window:
            city_data["time_window"] = {
                "start": city.time_window.start,
                "end": city.time_window.end
            }
        
        data["cities"].append(city_data)
    
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)


def save_solution_to_json(solution: Solution, filepath: str) -> None:
    """Save a solution to a JSON file.
    
    Args:
        solution: The solution to save
        filepath: Path to save the JSON file
    """
    data = {
        "route": solution.route,
        "total_distance": solution.total_distance,
        "total_time": solution.total_time,
        "is_feasible": solution.is_feasible,
        "constraint_violations": solution.constraint_violations,
        "rest_stops": solution.rest_stops,
        "arrival_times": solution.arrival_times,
        "loads": solution.loads
    }
    
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)


def load_solution_from_json(filepath: str) -> Solution:
    """Load a solution from a JSON file.
    
    Args:
        filepath: Path to the JSON file
        
    Returns:
        A Solution instance
    """
    with open(filepath, 'r') as f:
        data = json.load(f)
    
    return Solution(
        route=data["route"],
        total_distance=data.get("total_distance", 0.0),
        total_time=data.get("total_time", 0.0),
        is_feasible=data.get("is_feasible", True),
        constraint_violations=data.get("constraint_violations", []),
        rest_stops=data.get("rest_stops", []),
        arrival_times=data.get("arrival_times", []),
        loads=data.get("loads", [])
    )


def export_solution_to_csv(problem: Problem, solution: Solution, filepath: str) -> None:
    """Export a solution to a CSV file with detailed route information.
    
    Args:
        problem: The problem instance
        solution: The solution to export
        filepath: Path to save the CSV file
    """
    import csv
    
    with open(filepath, 'w', newline='') as f:
        writer = csv.writer(f)
        
        # Write header
        writer.writerow([
            'Step', 'City ID', 'City Name', 'X', 'Y', 
            'Arrival Time', 'Load', 'Time Window Start', 'Time Window End',
            'Demand', 'Is Rest Stop'
        ])
        
        # Write route data
        for i, city_id in enumerate(solution.route[:-1]):  # Exclude final return
            city = problem.get_city(city_id)
            
            arrival_time = solution.arrival_times[i] if i < len(solution.arrival_times) else 0
            load = solution.loads[i] if i < len(solution.loads) else 0
            is_rest = "Yes" if city_id in solution.rest_stops else "No"
            
            tw_start = city.time_window.start if city.time_window else ""
            tw_end = city.time_window.end if city.time_window else ""
            
            writer.writerow([
                i + 1, city_id, city.name or "", city.x, city.y,
                f"{arrival_time:.2f}", f"{load:.2f}",
                tw_start, tw_end, city.demand, is_rest
            ])
        
        # Write summary
        writer.writerow([])
        writer.writerow(['Summary'])
        writer.writerow(['Total Distance', f"{solution.total_distance:.2f}"])
        writer.writerow(['Total Time', f"{solution.total_time:.2f}"])
        writer.writerow(['Feasible', 'Yes' if solution.is_feasible else 'No'])
        writer.writerow(['Constraint Violations', len(solution.constraint_violations)])
        
        if solution.constraint_violations:
            writer.writerow([])
            writer.writerow(['Violations'])
            for violation in solution.constraint_violations:
                writer.writerow([violation])


def create_problem_template(filepath: str, num_cities: int = 5) -> None:
    """Create a template JSON file for defining a TSP problem.
    
    Args:
        filepath: Path to save the template
        num_cities: Number of cities in the template
    """
    template = {
        "cities": [],
        "vehicle": {
            "capacity": 200.0,
            "speed": 1.0,
            "max_distance_before_rest": 50.0,
            "rest_duration": 5.0
        },
        "impassable_routes": [],
        "start_city_id": 0
    }
    
    for i in range(num_cities):
        city = {
            "id": i,
            "x": 0.0,
            "y": 0.0,
            "demand": 10.0 if i > 0 else 0.0,
            "name": f"City_{i}" if i > 0 else "Depot"
        }
        
        if i > 0:
            city["time_window"] = {
                "start": 0.0,
                "end": 100.0
            }
        
        template["cities"].append(city)
    
    with open(filepath, 'w') as f:
        json.dump(template, f, indent=2)
    
    print(f"Template created at {filepath}")
    print("Edit the file to define your TSP problem.")
