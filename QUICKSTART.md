# Quick Start Guide

## Installation

### Option 1: Using Poetry (Recommended)

```bash
# Install Poetry if you don't have it
curl -sSL https://install.python-poetry.org | python3 -

# Install dependencies
poetry install

# Activate virtual environment
poetry shell
```

### Option 2: Using pip and venv

```bash
# Run the setup script
chmod +x setup.sh
./setup.sh

# Activate the virtual environment
source venv/bin/activate
```

### Option 3: Manual Installation

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install numpy matplotlib scipy pytest pytest-cov

# Install package
pip install -e .
```

## Quick Test

```bash
# Activate virtual environment
source venv/bin/activate  # or: poetry shell

# Run tests
pytest

# Run an example
python examples/example_basic.py

# Use the CLI
tsp-solve examples/simple_problem.json --method greedy --visualize
```

## Basic Usage

### Generate a random problem
```bash
tsp-solve --generate my_problem.json --num-cities 10
```

### Solve the problem
```bash
tsp-solve my_problem.json --method genetic --visualize
```

### Compare algorithms
```bash
python examples/example_comparison.py
```

## Troubleshooting

### Poetry not found
```bash
# Install Poetry
curl -sSL https://install.python-poetry.org | python3 -
# or
sudo apt install python3-poetry
```

### Permission denied on setup.sh
```bash
chmod +x setup.sh
```

### Module not found errors
Make sure you've activated the virtual environment:
```bash
source venv/bin/activate  # or: poetry shell
```

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check out examples in the `examples/` directory
- Run `tsp-solve --help` for CLI options
