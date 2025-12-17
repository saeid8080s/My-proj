#!/usr/bin/env python3
"""
Example usage of the CSP Solver Framework.

This script demonstrates:
1. Solving N-Queens problem
2. Graph coloring problem
3. Comparing solver strategies and their performance
"""

from csp import CSP, Variable, BinaryConstraint, BacktrackingSolver
from csp.benchmark import Benchmark


def solve_nqueens(n: int) -> None:
    """Solve the N-Queens problem."""
    print(f"\n{'='*60}")
    print(f"Solving {n}-Queens Problem")
    print(f"{'='*60}")
    
    csp = CSP()
    vars = [Variable(f"Q{i}", list(range(n))) for i in range(n)]
    csp.add_variables(vars)
    
    # Add constraints: no two queens in same column or diagonal
    for i in range(n):
        for j in range(i + 1, n):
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
    
    # Test different solver strategies
    solvers = {
        "Basic Backtracking": BacktrackingSolver(),
        "With MRV": BacktrackingSolver(use_mrv=True),
        "With Degree": BacktrackingSolver(use_degree=True),
        "MRV + Degree": BacktrackingSolver(use_mrv=True, use_degree=True),
        "MRV + Forward Checking": BacktrackingSolver(
            use_mrv=True, use_forward_checking=True
        ),
        "MRV + AC-3": BacktrackingSolver(use_mrv=True, use_ac3=True),
    }
    
    results = Benchmark.compare_solvers(csp, solvers)
    Benchmark.print_results(results, f"{n}-Queens Problem")
    
    # Show the solution from the best solver
    print("\nExample solution from MRV + Forward Checking:")
    best_solver = BacktrackingSolver(use_mrv=True, use_forward_checking=True)
    csp_for_solution = csp.copy()
    solution = best_solver.solve(csp_for_solution)
    
    if solution:
        for i in range(n):
            print(f"  Queen {i}: row {solution[f'Q{i}']}")
        print(f"  Nodes explored: {best_solver.get_stats()['nodes_explored']}")
    
    print()


def solve_graph_coloring() -> None:
    """Solve graph coloring problem."""
    print(f"{'='*60}")
    print("Graph Coloring Problem (Bipartite Graph)")
    print(f"{'='*60}")
    
    csp = CSP()
    colors = [1, 2, 3]
    nodes = ["A", "B", "C", "D", "E"]
    
    vars_dict = {node: Variable(node, colors) for node in nodes}
    for var in vars_dict.values():
        csp.add_variable(var)
    
    # Create edges for a bipartite graph
    # Set 1: A, C, E
    # Set 2: B, D
    # Edges connect between sets
    edges = [
        ("A", "B"), ("A", "D"),
        ("C", "B"), ("C", "D"),
        ("E", "B"), ("E", "D"),
    ]
    
    for node1, node2 in edges:
        csp.add_constraint(
            BinaryConstraint(
                vars_dict[node1], vars_dict[node2], lambda x, y: x != y
            )
        )
    
    # Solve
    solvers = {
        "Basic": BacktrackingSolver(),
        "MRV + Forward Checking": BacktrackingSolver(
            use_mrv=True, use_forward_checking=True
        ),
    }
    
    results = Benchmark.compare_solvers(csp, solvers)
    Benchmark.print_results(results, "Graph Coloring (5 nodes)")
    
    # Show the solution
    print("\nExample solution from MRV + Forward Checking:")
    best_solver = BacktrackingSolver(use_mrv=True, use_forward_checking=True)
    csp_for_solution = csp.copy()
    solution = best_solver.solve(csp_for_solution)
    
    if solution:
        for node in nodes:
            color_name = {1: "Red", 2: "Green", 3: "Blue"}[solution[node]]
            print(f"  Node {node}: {color_name}")
        print(f"  Nodes explored: {best_solver.get_stats()['nodes_explored']}")
    
    print()


def demonstrate_constraint_propagation() -> None:
    """Demonstrate the effect of constraint propagation."""
    print(f"{'='*60}")
    print("Constraint Propagation Comparison")
    print(f"{'='*60}")
    
    print("\nThis demonstrates how constraint propagation reduces the search space.")
    print("\nProblem: 8-Queens")
    
    csp = CSP()
    n = 8
    vars = [Variable(f"Q{i}", list(range(n))) for i in range(n)]
    csp.add_variables(vars)
    
    for i in range(n):
        for j in range(i + 1, n):
            csp.add_constraint(
                BinaryConstraint(vars[i], vars[j], lambda x, y: x != y)
            )
            csp.add_constraint(
                BinaryConstraint(
                    vars[i],
                    vars[j],
                    lambda x, y, i=i, j=j: abs(x - y) != abs(i - j),
                )
            )
    
    solvers = {
        "Basic Backtracking": BacktrackingSolver(),
        "With Forward Checking": BacktrackingSolver(use_mrv=True, use_forward_checking=True),
        "With AC-3": BacktrackingSolver(use_mrv=True, use_ac3=True),
    }
    
    results = Benchmark.compare_solvers(csp, solvers)
    
    print("\nResults:")
    print(f"{'Solver':<30} {'Nodes':<10} {'Time (s)':<12}")
    print("-" * 52)
    for solver_name in ["Basic Backtracking", "With Forward Checking", "With AC-3"]:
        nodes = results[solver_name]["nodes_explored"]
        time_taken = results[solver_name]["elapsed_time"]
        print(f"{solver_name:<30} {nodes:<10} {time_taken:<12.6f}")
    
    print()


if __name__ == "__main__":
    print("\n" + "="*60)
    print("CSP SOLVER FRAMEWORK - EXAMPLES")
    print("="*60)
    
    solve_nqueens(4)
    solve_nqueens(8)
    solve_graph_coloring()
    demonstrate_constraint_propagation()
    
    print("="*60)
    print("All examples completed!")
    print("="*60)
