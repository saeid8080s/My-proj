"""Tests for heuristics and constraint propagation."""

import pytest
from csp.base import CSP, Variable, Domain
from csp.constraints import BinaryConstraint
from csp.heuristics import MRV, DegreeHeuristic, ForwardChecking, AC3


class TestMRV:
    """Test cases for the MRV heuristic."""

    def test_mrv_selects_smallest_domain(self):
        """Test that MRV selects variable with smallest domain."""
        csp = CSP()
        var1 = Variable("X", [1, 2, 3, 4])
        var2 = Variable("Y", [1, 2])
        var3 = Variable("Z", [1, 2, 3])
        
        csp.add_variables([var1, var2, var3])
        
        selected = MRV.select_variable(csp)
        assert selected == var2

    def test_mrv_returns_none_when_all_assigned(self):
        """Test that MRV returns None when all variables are assigned."""
        csp = CSP()
        var1 = Variable("X", [1, 2])
        var2 = Variable("Y", [1, 2])
        
        csp.add_variables([var1, var2])
        var1.value = 1
        var2.value = 2
        
        selected = MRV.select_variable(csp)
        assert selected is None

    def test_mrv_with_domain_reduction(self):
        """Test MRV with reduced domains."""
        csp = CSP()
        var1 = Variable("X", [1, 2, 3])
        var2 = Variable("Y", [1, 2])
        
        csp.add_variables([var1, var2])
        var1.domain.remove(1)
        var1.domain.remove(3)
        
        selected = MRV.select_variable(csp)
        assert selected == var1


class TestDegreeHeuristic:
    """Test cases for the Degree heuristic."""

    def test_degree_selects_most_constrained(self):
        """Test that Degree heuristic selects variable with most constraints."""
        csp = CSP()
        var1 = Variable("X", [1, 2])
        var2 = Variable("Y", [1, 2])
        var3 = Variable("Z", [1, 2])
        var4 = Variable("W", [1, 2])
        
        csp.add_variables([var1, var2, var3, var4])
        
        # var1 has constraints with var2, var3, var4
        csp.add_constraint(BinaryConstraint(var1, var2, lambda x, y: x != y))
        csp.add_constraint(BinaryConstraint(var1, var3, lambda x, y: x != y))
        csp.add_constraint(BinaryConstraint(var1, var4, lambda x, y: x != y))
        # var2 only has constraint with var1
        
        selected = DegreeHeuristic.select_variable(csp)
        assert selected == var1

    def test_degree_with_assigned_neighbors(self):
        """Test degree heuristic ignores assigned neighbors."""
        csp = CSP()
        var1 = Variable("X", [1, 2])
        var2 = Variable("Y", [1, 2])
        var3 = Variable("Z", [1, 2])
        
        csp.add_variables([var1, var2, var3])
        csp.add_constraint(BinaryConstraint(var1, var2, lambda x, y: x != y))
        csp.add_constraint(BinaryConstraint(var2, var3, lambda x, y: x != y))
        
        var1.value = 1  # Assign var1
        
        selected = DegreeHeuristic.select_variable(csp)
        # var2 should be selected as it has highest unassigned neighbors
        assert selected == var2

    def test_degree_mrv_combination(self):
        """Test combining MRV with degree heuristic."""
        csp = CSP()
        var1 = Variable("X", [1, 2])
        var2 = Variable("Y", [1, 2, 3])
        var3 = Variable("Z", [1, 2])
        
        csp.add_variables([var1, var2, var3])
        csp.add_constraint(BinaryConstraint(var1, var2, lambda x, y: x != y))
        csp.add_constraint(BinaryConstraint(var2, var3, lambda x, y: x != y))
        
        selected = DegreeHeuristic.select_with_mrv(csp)
        # var1 and var3 have same domain size (2), but var3 has more unassigned neighbors
        assert selected in [var1, var3]


class TestForwardChecking:
    """Test cases for Forward Checking."""

    def test_forward_checking_removes_inconsistent_values(self):
        """Test that forward checking removes inconsistent values."""
        csp = CSP()
        var1 = Variable("X", [1, 2])
        var2 = Variable("Y", [1, 2])
        
        csp.add_variables([var1, var2])
        csp.add_constraint(BinaryConstraint(var1, var2, lambda x, y: x != y))
        
        success, removed = ForwardChecking.propagate(csp, var1, 1)
        
        assert success
        assert 1 not in var2.domain
        assert var2 in removed
        assert 1 in removed[var2]

    def test_forward_checking_detects_wipeout(self):
        """Test that forward checking detects domain wipeout."""
        csp = CSP()
        var1 = Variable("X", [1, 2])
        var2 = Variable("Y", [1])
        
        csp.add_variables([var1, var2])
        csp.add_constraint(BinaryConstraint(var1, var2, lambda x, y: x != y))
        
        success, removed = ForwardChecking.propagate(csp, var1, 1)
        
        assert not success
        assert len(var2.domain) == 0

    def test_forward_checking_restore(self):
        """Test restoring values after forward checking."""
        csp = CSP()
        var1 = Variable("X", [1, 2])
        var2 = Variable("Y", [1, 2])
        
        csp.add_variables([var1, var2])
        csp.add_constraint(BinaryConstraint(var1, var2, lambda x, y: x != y))
        
        original_domain_size = len(var2.domain)
        success, removed = ForwardChecking.propagate(csp, var1, 1)
        
        assert len(var2.domain) < original_domain_size
        
        ForwardChecking.restore(csp, removed)
        assert len(var2.domain) == original_domain_size

    def test_forward_checking_no_neighbors(self):
        """Test forward checking with variable that has no neighbors."""
        csp = CSP()
        var1 = Variable("X", [1, 2])
        var2 = Variable("Y", [1, 2])
        
        csp.add_variables([var1, var2])
        # No constraints added
        
        success, removed = ForwardChecking.propagate(csp, var1, 1)
        
        assert success
        assert len(removed) == 0


class TestAC3:
    """Test cases for AC-3 constraint propagation."""

    def test_ac3_removes_inconsistent_values(self):
        """Test that AC-3 removes inconsistent values."""
        csp = CSP()
        var1 = Variable("X", [1, 2, 3])
        var2 = Variable("Y", [1, 2, 3])
        
        csp.add_variables([var1, var2])
        csp.add_constraint(BinaryConstraint(var1, var2, lambda x, y: x < y))
        
        success, removed = AC3.propagate(csp)
        
        assert success
        # var1 should not have value 3 (since 3 < y is impossible for any y in domain)
        assert 3 not in var1.domain

    def test_ac3_detects_inconsistency(self):
        """Test that AC-3 detects when CSP is unsolvable."""
        csp = CSP()
        var1 = Variable("X", [1])
        var2 = Variable("Y", [2])
        
        csp.add_variables([var1, var2])
        csp.add_constraint(BinaryConstraint(var1, var2, lambda x, y: x == y))
        
        success, removed = AC3.propagate(csp)
        
        assert not success

    def test_ac3_restore(self):
        """Test restoring values after AC-3."""
        csp = CSP()
        var1 = Variable("X", [1, 2, 3])
        var2 = Variable("Y", [1, 2, 3])
        
        csp.add_variables([var1, var2])
        csp.add_constraint(BinaryConstraint(var1, var2, lambda x, y: x < y))
        
        original_var1_size = len(var1.domain)
        original_var2_size = len(var2.domain)
        
        success, removed = AC3.propagate(csp)
        
        AC3.restore(csp, removed)
        
        assert len(var1.domain) == original_var1_size
        assert len(var2.domain) == original_var2_size

    def test_ac3_with_three_variables(self):
        """Test AC-3 with three variables and multiple constraints."""
        csp = CSP()
        var1 = Variable("X", [1, 2, 3])
        var2 = Variable("Y", [1, 2, 3])
        var3 = Variable("Z", [1, 2, 3])
        
        csp.add_variables([var1, var2, var3])
        csp.add_constraint(BinaryConstraint(var1, var2, lambda x, y: x != y))
        csp.add_constraint(BinaryConstraint(var2, var3, lambda x, y: x != y))
        csp.add_constraint(BinaryConstraint(var1, var3, lambda x, y: x != y))
        
        success, removed = AC3.propagate(csp)
        
        assert success
        # All variables should still have all values (inequality constraints)
        assert len(var1.domain) == 3
        assert len(var2.domain) == 3
        assert len(var3.domain) == 3

    def test_ac3_empty_csp(self):
        """Test AC-3 on empty CSP."""
        csp = CSP()
        success, removed = AC3.propagate(csp)
        
        assert success
        assert len(removed) == 0
