# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2025-12-12

### Added
- Initial release of TSP Solver
- Core data models (City, Vehicle, TimeWindow, Problem, Solution)
- Three solving algorithms:
  - Greedy Nearest Neighbor
  - Genetic Algorithm
  - Simulated Annealing
- Constraint validation system:
  - Time window constraints
  - Vehicle capacity constraints
  - Impassable route constraints
  - Rest stop requirements
- JSON-based problem definition and solution storage
- CSV export functionality
- Visualization using matplotlib
- Command-line interface (CLI)
- Comprehensive test suite
- Example problems and scripts
- Complete documentation

### Features
- Solve TSP with multiple real-world constraints
- Compare different solving algorithms
- Generate random problem instances
- Create problem templates
- Detailed solution metrics and validation
- Route visualization with city labels and constraints

[0.1.0]: https://github.com/yourusername/tsp-solver/releases/tag/v0.1.0
