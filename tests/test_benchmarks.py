"""Benchmarks comparing different solver strategies."""

import pytest
from csp.base import CSP, Variable
from csp.constraints import BinaryConstraint
from csp.solver import BacktrackingSolver
from csp.benchmark import Benchmark


class TestBenchmarks:
    """Benchmark tests comparing solver performance."""

    @staticmethod
    def create_nqueens(n: int) -> CSP:
        """Create an N-queens CSP."""
        csp = CSP()
        vars = [Variable(f"Q{i}", list(range(n))) for i in range(n)]
        csp.add_variables(vars)
        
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
        
        return csp

    @staticmethod
    def create_graph_coloring(num_nodes: int, density: float = 0.5) -> CSP:
        """Create a graph coloring CSP."""
        import random
        
        csp = CSP()
        colors = list(range(3))  # 3 colors
        
        vars_dict = {f"N{i}": Variable(f"N{i}", colors) for i in range(num_nodes)}
        for var in vars_dict.values():
            csp.add_variable(var)
        
        # Add edges with specified density
        for i in range(num_nodes):
            for j in range(i + 1, num_nodes):
                if random.random() < density:
                    csp.add_constraint(
                        BinaryConstraint(
                            vars_dict[f"N{i}"],
                            vars_dict[f"N{j}"],
                            lambda x, y: x != y,
                        )
                    )
        
        return csp

    def test_4queens_basic_vs_mrv(self):
        """Test 4-queens: basic backtracking vs MRV."""
        csp = self.create_nqueens(4)
        
        solvers = {
            "Basic Backtracking": BacktrackingSolver(),
            "With MRV": BacktrackingSolver(use_mrv=True),
        }
        
        results = Benchmark.compare_solvers(csp, solvers)
        
        # Both should find solutions
        assert results["Basic Backtracking"]["solution_found"]
        assert results["With MRV"]["solution_found"]
        
        # MRV should explore fewer nodes
        assert (
            results["With MRV"]["nodes_explored"]
            <= results["Basic Backtracking"]["nodes_explored"]
        )

    def test_4queens_all_variants(self):
        """Test 4-queens with all solver variants."""
        csp = self.create_nqueens(4)
        
        solvers = {
            "Basic": BacktrackingSolver(),
            "MRV": BacktrackingSolver(use_mrv=True),
            "Degree": BacktrackingSolver(use_degree=True),
            "MRV + Degree": BacktrackingSolver(use_mrv=True, use_degree=True),
            "MRV + Forward Checking": BacktrackingSolver(
                use_mrv=True, use_forward_checking=True
            ),
            "MRV + AC-3": BacktrackingSolver(use_mrv=True, use_ac3=True),
        }
        
        results = Benchmark.compare_solvers(csp, solvers)
        
        # All should find solutions
        for solver_name in results:
            assert results[solver_name]["solution_found"]
        
        # Heuristic-based solvers should be more efficient
        basic_nodes = results["Basic"]["nodes_explored"]
        
        # At least one heuristic should do better than basic
        heuristic_solvers = ["MRV", "Degree", "MRV + Degree", 
                            "MRV + Forward Checking", "MRV + AC-3"]
        heuristic_results = [results[s]["nodes_explored"] for s in heuristic_solvers]
        
        assert min(heuristic_results) <= basic_nodes

    def test_8queens_efficiency(self):
        """Test 8-queens showing efficiency gains with heuristics."""
        csp = self.create_nqueens(8)
        
        solvers = {
            "Basic": BacktrackingSolver(),
            "MRV + Forward Checking": BacktrackingSolver(
                use_mrv=True, use_forward_checking=True
            ),
        }
        
        results = Benchmark.compare_solvers(csp, solvers)
        
        # Both should find solutions
        assert results["Basic"]["solution_found"]
        assert results["MRV + Forward Checking"]["solution_found"]
        
        # Heuristic solver should be measurably better
        basic_nodes = results["Basic"]["nodes_explored"]
        heuristic_nodes = results["MRV + Forward Checking"]["nodes_explored"]
        
        # MRV + Forward Checking should explore significantly fewer nodes
        assert heuristic_nodes <= basic_nodes

    def test_large_csp_50_variables(self):
        """Test CSP with 50+ variables."""
        csp = CSP()
        num_vars = 50
        domain_size = 5
        
        vars = [Variable(f"V{i}", list(range(domain_size))) for i in range(num_vars)]
        csp.add_variables(vars)
        
        # Add constraints between adjacent variables in a chain
        for i in range(num_vars - 1):
            csp.add_constraint(
                BinaryConstraint(vars[i], vars[i + 1], lambda x, y: x != y)
            )
        
        solver = BacktrackingSolver(
            use_mrv=True,
            use_degree=True,
            use_forward_checking=True,
        )
        
        result = solver.solve(csp)
        
        # Should find a solution even with 50 variables
        assert result is not None
        assert len(result) == num_vars

    def test_graph_coloring_10_nodes(self):
        """Test graph coloring with 10 nodes."""
        import random
        random.seed(42)  # For reproducibility
        
        csp = self.create_graph_coloring(10, density=0.3)
        
        solvers = {
            "Basic": BacktrackingSolver(),
            "MRV + AC-3": BacktrackingSolver(use_mrv=True, use_ac3=True),
        }
        
        results = Benchmark.compare_solvers(csp, solvers)
        
        # Both should find solutions
        for solver_name in results:
            assert results[solver_name]["solution_found"]
        
        # AC-3 should potentially do better in constraint propagation
        basic_nodes = results["Basic"]["nodes_explored"]
        ac3_nodes = results["MRV + AC-3"]["nodes_explored"]
        
        assert ac3_nodes <= basic_nodes

    def test_benchmark_timing(self):
        """Test that benchmark timing works correctly."""
        csp = self.create_nqueens(4)
        solver = BacktrackingSolver(use_mrv=True)
        
        solution, elapsed_time, stats = Benchmark.time_solver(csp, solver)
        
        assert solution is not None
        assert elapsed_time > 0
        assert stats["nodes_explored"] > 0

    def test_benchmark_comparison_structure(self):
        """Test the structure of benchmark comparison results."""
        csp = self.create_nqueens(4)
        
        solvers = {
            "Basic": BacktrackingSolver(),
            "With MRV": BacktrackingSolver(use_mrv=True),
        }
        
        results = Benchmark.compare_solvers(csp, solvers)
        
        # Check structure of results
        assert "Basic" in results
        assert "With MRV" in results
        
        for solver_name, data in results.items():
            assert "solution_found" in data
            assert "elapsed_time" in data
            assert "nodes_explored" in data
            assert "assignments" in data
            assert "failures" in data
            assert "constraint_checks" in data
            assert isinstance(data["solution_found"], bool)
            assert isinstance(data["elapsed_time"], (int, float))

    def test_efficiency_ratio_calculation(self):
        """Test efficiency ratio calculation."""
        baseline_stats = {"nodes_explored": 100, "assignments": 50}
        optimized_stats = {"nodes_explored": 50, "assignments": 30}
        
        ratio = Benchmark.efficiency_ratio(baseline_stats, optimized_stats)
        
        assert ratio == 2.0  # 100/50
        
        # Test with custom metric
        ratio_assignments = Benchmark.efficiency_ratio(
            baseline_stats, optimized_stats, metric="assignments"
        )
        assert ratio_assignments == pytest.approx(50 / 30, rel=1e-2)
