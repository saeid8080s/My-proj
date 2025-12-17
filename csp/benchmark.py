"""Performance benchmarking utilities for CSP solvers."""

import time
from typing import Any, Callable, Dict, List, Optional, Tuple

from .base import CSP
from .solver import BacktrackingSolver


class Benchmark:
    """Utility for benchmarking CSP solver performance."""

    @staticmethod
    def time_solver(
        csp: CSP, solver: BacktrackingSolver, timeout: Optional[float] = None
    ) -> Tuple[Optional[Dict[str, Any]], float, Dict[str, int]]:
        """
        Time how long a solver takes to solve a CSP.

        Args:
            csp: The CSP to solve.
            solver: The solver to use.
            timeout: Maximum time in seconds to allow for solving.

        Returns:
            Tuple of (solution, elapsed_time, stats)
            Returns (None, elapsed_time, stats) if timeout exceeded or no solution found.
        """
        start_time = time.time()
        result = solver.solve(csp)
        elapsed_time = time.time() - start_time
        
        if timeout and elapsed_time > timeout:
            return None, elapsed_time, {}
        
        stats = solver.get_stats()
        return result, elapsed_time, stats

    @staticmethod
    def compare_solvers(
        csp: CSP, solvers: Dict[str, BacktrackingSolver]
    ) -> Dict[str, Dict[str, Any]]:
        """
        Compare performance of multiple solvers on the same CSP.

        Args:
            csp: The CSP to solve.
            solvers: Dictionary mapping solver names to solver instances.

        Returns:
            Dictionary with results for each solver including timing and statistics.
        """
        results = {}
        
        for name, solver in solvers.items():
            csp_copy = csp.copy()
            solution, elapsed_time, stats = Benchmark.time_solver(csp_copy, solver)
            
            results[name] = {
                "solution_found": solution is not None,
                "elapsed_time": elapsed_time,
                "nodes_explored": stats.get("nodes_explored", 0),
                "assignments": stats.get("assignments", 0),
                "failures": stats.get("failures", 0),
                "constraint_checks": stats.get("constraint_checks", 0),
            }
        
        return results

    @staticmethod
    def print_results(
        results: Dict[str, Dict[str, Any]], csp_name: str = "CSP"
    ) -> None:
        """
        Print benchmark results in a formatted table.

        Args:
            results: Results from compare_solvers.
            csp_name: Name of the CSP being solved.
        """
        print(f"\n{'='*80}")
        print(f"Benchmark Results for {csp_name}")
        print(f"{'='*80}")
        
        headers = ["Solver", "Solution", "Time (s)", "Nodes", "Assignments", "Failures"]
        col_widths = [20, 12, 12, 12, 14, 12]
        
        # Print header
        print(" | ".join(
            header.ljust(width) for header, width in zip(headers, col_widths)
        ))
        print("-" * (sum(col_widths) + 7))
        
        # Print rows
        for solver_name, data in sorted(results.items()):
            solution_str = "Yes" if data["solution_found"] else "No"
            row = [
                solver_name[:20],
                solution_str,
                f"{data['elapsed_time']:.4f}",
                str(data["nodes_explored"]),
                str(data["assignments"]),
                str(data["failures"]),
            ]
            print(" | ".join(
                cell.ljust(width) for cell, width in zip(row, col_widths)
            ))
        
        print(f"{'='*80}\n")

    @staticmethod
    def efficiency_ratio(
        baseline_stats: Dict[str, int], optimized_stats: Dict[str, int], metric: str = "nodes_explored"
    ) -> float:
        """
        Calculate efficiency ratio between two solvers.

        Args:
            baseline_stats: Statistics from baseline solver.
            optimized_stats: Statistics from optimized solver.
            metric: Which metric to compare (default: nodes_explored).

        Returns:
            Ratio of baseline metric to optimized metric. Greater than 1.0 means optimization is better.
        """
        baseline_value = baseline_stats.get(metric, 1)
        optimized_value = optimized_stats.get(metric, 1)
        
        if optimized_value == 0:
            return float('inf')
        
        return baseline_value / optimized_value
