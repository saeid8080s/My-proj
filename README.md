# CSP Solver Framework

A comprehensive Constraint Satisfaction Problem (CSP) solver framework implementing backtracking search with advanced heuristics and constraint propagation techniques.

## Features

### Core Algorithms

- **Backtracking Search**: Classic depth-first search with constraint satisfaction
- **Minimum Remaining Values (MRV)**: Variable selection heuristic that chooses the variable with the smallest domain
- **Degree Heuristic**: Selects variables with the most constraints on remaining variables
- **Forward Checking**: Constraint propagation that prunes inconsistent values from neighbor domains
- **AC-3 Algorithm**: Arc consistency algorithm for advanced constraint propagation

### Components

- `base.py`: Core CSP data structures (Variable, Domain, CSP)
- `constraints.py`: Constraint classes (UnaryConstraint, BinaryConstraint)
- `solver.py`: Backtracking solver with heuristic support
- `heuristics.py`: Implementation of MRV, Degree, Forward Checking, and AC-3
- `benchmark.py`: Performance benchmarking utilities

## Installation

```bash
pip install -e .
```

## Quick Start

### Simple Example: 4-Queens Problem

```python
from csp import CSP, Variable, BinaryConstraint, BacktrackingSolver

# Create CSP
csp = CSP()

# Add variables (4 queens, each can be placed in 4 rows)
vars = [Variable(f"Q{i}", list(range(4))) for i in range(4)]
csp.add_variables(vars)

# Add constraints (no two queens in same column or diagonal)
for i in range(4):
    for j in range(i + 1, 4):
        # Different columns
        csp.add_constraint(
            BinaryConstraint(vars[i], vars[j], lambda x, y: x != y)
        )
        # Different diagonals
        csp.add_constraint(
            BinaryConstraint(
                vars[i],
                vars[j],
                lambda x, y, i=i, j=j: abs(x - y) != abs(i - j),
            )
        )

# Solve with heuristics
solver = BacktrackingSolver(
    use_mrv=True,
    use_degree=True,
    use_forward_checking=True,
)
solution = solver.solve(csp)

if solution:
    print("Solution found:", solution)
    stats = solver.get_stats()
    print(f"Nodes explored: {stats['nodes_explored']}")
else:
    print("No solution found")
```

### Solver Options

```python
# Basic backtracking (slow)
solver = BacktrackingSolver()

# With MRV heuristic (faster)
solver = BacktrackingSolver(use_mrv=True)

# With degree heuristic (breaks ties in MRV)
solver = BacktrackingSolver(use_degree=True)

# Combined MRV and degree (recommended)
solver = BacktrackingSolver(use_mrv=True, use_degree=True)

# With forward checking (constraint propagation)
solver = BacktrackingSolver(
    use_mrv=True,
    use_forward_checking=True,
)

# With AC-3 (more aggressive constraint propagation)
solver = BacktrackingSolver(
    use_mrv=True,
    use_ac3=True,
)

# Maximum optimization
solver = BacktrackingSolver(
    use_mrv=True,
    use_degree=True,
    use_forward_checking=True,
)
```

### Graph Coloring Example

```python
from csp import CSP, Variable, BinaryConstraint, BacktrackingSolver

# Create CSP with 3 colors
csp = CSP()
colors = [1, 2, 3]
nodes = ["A", "B", "C", "D"]

vars_dict = {node: Variable(node, colors) for node in nodes}
for var in vars_dict.values():
    csp.add_variable(var)

# Add edges (constraints)
edges = [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A"), ("A", "C")]

for node1, node2 in edges:
    csp.add_constraint(
        BinaryConstraint(
            vars_dict[node1],
            vars_dict[node2],
            lambda x, y: x != y,  # Different colors
        )
    )

# Solve
solver = BacktrackingSolver(use_mrv=True, use_forward_checking=True)
solution = solver.solve(csp)
```

### Benchmarking

```python
from csp.benchmark import Benchmark
from csp import BacktrackingSolver

# Compare different solver strategies
solvers = {
    "Basic": BacktrackingSolver(),
    "With MRV": BacktrackingSolver(use_mrv=True),
    "MRV + Forward Checking": BacktrackingSolver(
        use_mrv=True,
        use_forward_checking=True,
    ),
}

results = Benchmark.compare_solvers(csp, solvers)
Benchmark.print_results(results, "N-Queens")
```

## API Reference

### CSP Class

```python
csp = CSP()

# Add variables
var = Variable("X", [1, 2, 3])  # name, domain
csp.add_variable(var)
csp.add_variables([var1, var2, var3])

# Add constraints
from csp import UnaryConstraint, BinaryConstraint

# Unary constraint
csp.add_constraint(UnaryConstraint(var, lambda x: x > 1))

# Binary constraint
csp.add_constraint(
    BinaryConstraint(var1, var2, lambda x, y: x != y)
)

# Query CSP
neighbors = csp.get_neighbors(var)
unassigned = csp.get_unassigned_variables()
assignment = csp.get_assignment()
is_complete = csp.is_complete()
is_satisfied = csp.goal_test()
```

### BacktrackingSolver Class

```python
solver = BacktrackingSolver(
    use_mrv=False,
    use_degree=False,
    use_forward_checking=False,
    use_ac3=False,
)

# Solve CSP
solution = solver.solve(csp)  # Returns dict or None

# Get statistics
stats = solver.get_stats()
# stats includes: nodes_explored, assignments, failures, constraint_checks
```

### Heuristics

#### MRV (Minimum Remaining Values)
Selects the unassigned variable with the smallest domain. This reduces the branching factor significantly.

#### Degree Heuristic
Among variables with the same domain size, selects the one with the most constraints on remaining unassigned variables.

#### Forward Checking
During assignment, removes from neighboring variables' domains all values that are inconsistent with the new assignment.

#### AC-3
Arc consistency algorithm that iteratively enforces that for each arc (Xi, Xj), every value of Xi has a consistent value in Xj.

## Performance

The framework is optimized for CSP problems up to 50+ variables:

- **Basic backtracking**: Explores many nodes, slow on larger problems
- **With MRV**: 2-10x fewer nodes than basic backtracking
- **With Forward Checking**: Additional 5-50% reduction in nodes
- **With AC-3**: Best propagation but higher per-node overhead

## Testing

Run the test suite:

```bash
pytest tests/
```

Run with coverage:

```bash
pytest --cov=csp tests/
```

## Architecture

### Domain
Manages the set of possible values for a variable.

### Variable
Represents a decision variable with a name, domain, and current assignment.

### Constraint
Abstract base for constraints. Concrete implementations:
- **UnaryConstraint**: Involves one variable
- **BinaryConstraint**: Involves two variables

### CSP
Central class managing variables, constraints, and solving logic.

### Heuristics Module
Implements variable selection and value ordering heuristics, plus constraint propagation.

### Solver
Implements backtracking search with configurable heuristics.

## Design Decisions

1. **Immutable Domain Values**: Domains are represented as sets for efficient removal and restoration.

2. **Copy-on-Solve**: The solver works on a copy of the CSP to preserve the original.

3. **State Management**: The solver maintains state for backtracking through explicit save/restore.

4. **Modular Heuristics**: Each heuristic is independently selectable for flexibility.

5. **Extensibility**: Easy to add new constraints and heuristics.

## Limitations

- Currently limited to binary and unary constraints (n-ary constraints can be decomposed)
- No dynamic variable/constraint addition during solving
- No support for optimization (finding best solution rather than any solution)

## Future Enhancements

- Support for n-ary constraints
- Local search algorithms (GSAT, WalkSAT)
- Constraint optimization (branch and bound)
- Parallel solving strategies
- More advanced value ordering heuristics

## License

MIT License
