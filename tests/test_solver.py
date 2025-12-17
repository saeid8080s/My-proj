"""Tests for the backtracking solver."""

import pytest
from csp.base import CSP, Variable
from csp.constraints import BinaryConstraint, UnaryConstraint
from csp.solver import BacktrackingSolver


class TestBacktrackingSolver:
    """Test cases for the BacktrackingSolver."""

    def test_simple_csp_solution(self):
        """Test solving a simple CSP."""
        csp = CSP()
        var1 = Variable("X", [1, 2])
        var2 = Variable("Y", [1, 2])
        
        csp.add_variables([var1, var2])
        csp.add_constraint(BinaryConstraint(var1, var2, lambda x, y: x != y))
        
        solver = BacktrackingSolver()
        result = solver.solve(csp)
        
        assert result is not None
        assert result["X"] != result["Y"]

    def test_no_solution(self):
        """Test CSP with no solution."""
        csp = CSP()
        var1 = Variable("X", [1])
        var2 = Variable("Y", [2])
        
        csp.add_variables([var1, var2])
        csp.add_constraint(BinaryConstraint(var1, var2, lambda x, y: x == y))
        
        solver = BacktrackingSolver()
        result = solver.solve(csp)
        
        assert result is None

    def test_single_variable_csp(self):
        """Test CSP with single variable."""
        csp = CSP()
        var = Variable("X", [1, 2, 3])
        csp.add_variable(var)
        csp.add_constraint(UnaryConstraint(var, lambda x: x > 1))
        
        solver = BacktrackingSolver()
        result = solver.solve(csp)
        
        assert result is not None
        assert result["X"] > 1

    def test_solver_with_mrv_heuristic(self):
        """Test solver using MRV heuristic."""
        csp = CSP()
        var1 = Variable("X", [1, 2, 3, 4])
        var2 = Variable("Y", [1, 2])
        var3 = Variable("Z", [1, 2, 3])
        
        csp.add_variables([var1, var2, var3])
        csp.add_constraint(BinaryConstraint(var1, var2, lambda x, y: x != y))
        csp.add_constraint(BinaryConstraint(var2, var3, lambda x, y: x != y))
        
        solver = BacktrackingSolver(use_mrv=True)
        result = solver.solve(csp)
        
        assert result is not None

    def test_solver_with_degree_heuristic(self):
        """Test solver using degree heuristic."""
        csp = CSP()
        var1 = Variable("X", [1, 2, 3])
        var2 = Variable("Y", [1, 2, 3])
        var3 = Variable("Z", [1, 2, 3])
        
        csp.add_variables([var1, var2, var3])
        csp.add_constraint(BinaryConstraint(var1, var2, lambda x, y: x != y))
        csp.add_constraint(BinaryConstraint(var1, var3, lambda x, y: x != y))
        
        solver = BacktrackingSolver(use_degree=True)
        result = solver.solve(csp)
        
        assert result is not None

    def test_solver_with_mrv_and_degree(self):
        """Test solver using combined MRV and degree heuristics."""
        csp = CSP()
        var1 = Variable("X", [1, 2, 3])
        var2 = Variable("Y", [1, 2])
        var3 = Variable("Z", [1, 2, 3])
        
        csp.add_variables([var1, var2, var3])
        csp.add_constraint(BinaryConstraint(var1, var2, lambda x, y: x != y))
        csp.add_constraint(BinaryConstraint(var2, var3, lambda x, y: x != y))
        
        solver = BacktrackingSolver(use_mrv=True, use_degree=True)
        result = solver.solve(csp)
        
        assert result is not None

    def test_solver_with_forward_checking(self):
        """Test solver using forward checking."""
        csp = CSP()
        var1 = Variable("X", [1, 2])
        var2 = Variable("Y", [1, 2])
        var3 = Variable("Z", [1, 2])
        
        csp.add_variables([var1, var2, var3])
        csp.add_constraint(BinaryConstraint(var1, var2, lambda x, y: x != y))
        csp.add_constraint(BinaryConstraint(var2, var3, lambda x, y: x != y))
        
        solver = BacktrackingSolver(use_forward_checking=True)
        result = solver.solve(csp)
        
        assert result is not None
        assert result["X"] != result["Y"]
        assert result["Y"] != result["Z"]

    def test_solver_with_ac3(self):
        """Test solver using AC-3 constraint propagation."""
        csp = CSP()
        var1 = Variable("X", [1, 2, 3])
        var2 = Variable("Y", [1, 2, 3])
        var3 = Variable("Z", [1, 2, 3])
        
        csp.add_variables([var1, var2, var3])
        csp.add_constraint(BinaryConstraint(var1, var2, lambda x, y: x != y))
        csp.add_constraint(BinaryConstraint(var2, var3, lambda x, y: x != y))
        
        solver = BacktrackingSolver(use_ac3=True)
        result = solver.solve(csp)
        
        assert result is not None

    def test_solver_statistics(self):
        """Test that solver collects statistics."""
        csp = CSP()
        var1 = Variable("X", [1, 2])
        var2 = Variable("Y", [1, 2])
        
        csp.add_variables([var1, var2])
        csp.add_constraint(BinaryConstraint(var1, var2, lambda x, y: x != y))
        
        solver = BacktrackingSolver()
        result = solver.solve(csp)
        
        stats = solver.get_stats()
        assert "nodes_explored" in stats
        assert "assignments" in stats
        assert "failures" in stats
        assert "constraint_checks" in stats
        assert stats["nodes_explored"] > 0

    def test_solver_reset_statistics(self):
        """Test resetting solver statistics."""
        csp = CSP()
        var1 = Variable("X", [1, 2])
        var2 = Variable("Y", [1, 2])
        
        csp.add_variables([var1, var2])
        csp.add_constraint(BinaryConstraint(var1, var2, lambda x, y: x != y))
        
        solver = BacktrackingSolver()
        solver.solve(csp)
        
        first_stats = solver.get_stats()
        solver.reset_stats()
        second_stats = solver.get_stats()
        
        assert second_stats["nodes_explored"] == 0

    def test_four_queens_problem(self):
        """Test solving the 4-queens problem."""
        csp = CSP()
        vars = [Variable(f"Q{i}", list(range(4))) for i in range(4)]
        csp.add_variables(vars)
        
        # All queens must be in different rows (guaranteed by domain)
        # Add constraints for columns and diagonals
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
        
        solver = BacktrackingSolver(use_mrv=True, use_forward_checking=True)
        result = solver.solve(csp)
        
        assert result is not None
        # Verify all queens are in different columns
        columns = [result[f"Q{i}"] for i in range(4)]
        assert len(set(columns)) == 4

    def test_graph_coloring_three_colors(self):
        """Test graph coloring with three colors."""
        csp = CSP()
        colors = [1, 2, 3]
        nodes = ["A", "B", "C", "D"]
        
        vars_dict = {node: Variable(node, colors) for node in nodes}
        for var in vars_dict.values():
            csp.add_variable(var)
        
        # Create a bipartite graph that can be colored with 2 colors (hence 3 is enough)
        # A-B, B-C, C-D, D-A (cycle of 4, which is bipartite)
        edges = [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A")]
        
        for node1, node2 in edges:
            csp.add_constraint(
                BinaryConstraint(
                    vars_dict[node1], vars_dict[node2], lambda x, y: x != y
                )
            )
        
        solver = BacktrackingSolver(use_mrv=True)
        result = solver.solve(csp)
        
        assert result is not None

    def test_original_not_modified(self):
        """Test that original CSP is not modified by solver."""
        csp = CSP()
        var1 = Variable("X", [1, 2])
        var2 = Variable("Y", [1, 2])
        
        csp.add_variables([var1, var2])
        csp.add_constraint(BinaryConstraint(var1, var2, lambda x, y: x != y))
        
        original_var1_domain_size = len(var1.domain)
        
        solver = BacktrackingSolver(use_forward_checking=True)
        result = solver.solve(csp)
        
        # Original CSP should be unmodified
        assert var1.value is None
        assert len(var1.domain) == original_var1_domain_size
