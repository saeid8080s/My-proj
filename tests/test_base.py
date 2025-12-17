"""Tests for the base CSP class."""

import pytest
from csp.base import CSP, Variable, Domain
from csp.constraints import UnaryConstraint, BinaryConstraint


class TestDomain:
    """Test cases for the Domain class."""

    def test_domain_initialization_with_list(self):
        """Test domain initialization with a list."""
        domain = Domain([1, 2, 3])
        assert len(domain) == 3
        assert 1 in domain
        assert 4 not in domain

    def test_domain_initialization_with_set(self):
        """Test domain initialization with a set."""
        domain = Domain({1, 2, 3})
        assert len(domain) == 3
        assert 1 in domain

    def test_domain_iteration(self):
        """Test iterating over domain values."""
        domain = Domain([1, 2, 3])
        values = list(domain)
        assert set(values) == {1, 2, 3}

    def test_domain_copy(self):
        """Test copying a domain."""
        domain1 = Domain([1, 2, 3])
        domain2 = domain1.copy()
        domain2.remove(1)
        
        assert 1 in domain1
        assert 1 not in domain2

    def test_domain_remove(self):
        """Test removing a value from domain."""
        domain = Domain([1, 2, 3])
        removed = domain.remove(2)
        
        assert removed is True
        assert 2 not in domain
        assert len(domain) == 2

    def test_domain_remove_nonexistent(self):
        """Test removing a value that doesn't exist."""
        domain = Domain([1, 2, 3])
        removed = domain.remove(4)
        
        assert removed is False
        assert len(domain) == 3

    def test_domain_restore(self):
        """Test restoring a value to domain."""
        domain = Domain([1, 2, 3])
        domain.remove(2)
        domain.restore(2)
        
        assert 2 in domain


class TestVariable:
    """Test cases for the Variable class."""

    def test_variable_initialization(self):
        """Test variable initialization."""
        domain = Domain([1, 2, 3])
        var = Variable("X", domain)
        
        assert var.name == "X"
        assert len(var.domain) == 3
        assert not var.is_assigned()

    def test_variable_with_list_domain(self):
        """Test variable initialization with list domain."""
        var = Variable("X", [1, 2, 3])
        
        assert len(var.domain) == 3
        assert 1 in var.domain

    def test_variable_assignment(self):
        """Test assigning a value to a variable."""
        var = Variable("X", [1, 2, 3])
        var.value = 1
        
        assert var.is_assigned()
        assert var.value == 1

    def test_variable_unassign(self):
        """Test unassigning a variable."""
        var = Variable("X", [1, 2, 3])
        var.value = 1
        var.unassign()
        
        assert not var.is_assigned()
        assert var.value is None

    def test_variable_equality(self):
        """Test variable equality based on name."""
        var1 = Variable("X", [1, 2, 3])
        var2 = Variable("X", [1, 2])
        var3 = Variable("Y", [1, 2, 3])
        
        assert var1 == var2
        assert var1 != var3

    def test_variable_hash(self):
        """Test that variables can be used as dict keys."""
        var1 = Variable("X", [1, 2, 3])
        var2 = Variable("Y", [1, 2])
        
        d = {var1: "value1", var2: "value2"}
        assert d[var1] == "value1"


class TestCSP:
    """Test cases for the CSP class."""

    def test_csp_initialization(self):
        """Test CSP initialization."""
        csp = CSP()
        assert len(csp.variables) == 0
        assert len(csp.constraints) == 0

    def test_add_variable(self):
        """Test adding a variable to CSP."""
        csp = CSP()
        var = Variable("X", [1, 2, 3])
        csp.add_variable(var)
        
        assert "X" in csp.variables
        assert csp.variables["X"] == var

    def test_add_multiple_variables(self):
        """Test adding multiple variables."""
        csp = CSP()
        vars = [Variable("X", [1, 2]), Variable("Y", [1, 2]), Variable("Z", [1, 2])]
        csp.add_variables(vars)
        
        assert len(csp.variables) == 3

    def test_add_constraint(self):
        """Test adding a constraint."""
        csp = CSP()
        var1 = Variable("X", [1, 2, 3])
        var2 = Variable("Y", [1, 2, 3])
        csp.add_variable(var1)
        csp.add_variable(var2)
        
        constraint = BinaryConstraint(var1, var2, lambda x, y: x != y)
        csp.add_constraint(constraint)
        
        assert len(csp.constraints) == 1

    def test_get_neighbors(self):
        """Test getting neighbors of a variable."""
        csp = CSP()
        var1 = Variable("X", [1, 2])
        var2 = Variable("Y", [1, 2])
        var3 = Variable("Z", [1, 2])
        
        csp.add_variables([var1, var2, var3])
        csp.add_constraint(BinaryConstraint(var1, var2, lambda x, y: x != y))
        
        neighbors = csp.get_neighbors(var1)
        assert var2 in neighbors
        assert var3 not in neighbors

    def test_get_unassigned_variables(self):
        """Test getting unassigned variables."""
        csp = CSP()
        var1 = Variable("X", [1, 2])
        var2 = Variable("Y", [1, 2])
        var3 = Variable("Z", [1, 2])
        
        csp.add_variables([var1, var2, var3])
        var1.value = 1
        
        unassigned = csp.get_unassigned_variables()
        assert len(unassigned) == 2
        assert var1 not in unassigned
        assert var2 in unassigned

    def test_is_consistent_simple(self):
        """Test consistency checking."""
        csp = CSP()
        var1 = Variable("X", [1, 2, 3])
        var2 = Variable("Y", [1, 2, 3])
        
        csp.add_variables([var1, var2])
        csp.add_constraint(BinaryConstraint(var1, var2, lambda x, y: x != y))
        
        assert csp.is_consistent(var1, 1)

    def test_is_consistent_with_conflict(self):
        """Test consistency checking with conflict."""
        csp = CSP()
        var1 = Variable("X", [1, 2])
        var2 = Variable("Y", [1, 2])
        
        csp.add_variables([var1, var2])
        csp.add_constraint(BinaryConstraint(var1, var2, lambda x, y: x != y))
        
        var2.value = 1
        assert not csp.is_consistent(var1, 1)

    def test_is_complete(self):
        """Test checking if CSP is complete."""
        csp = CSP()
        var1 = Variable("X", [1, 2])
        var2 = Variable("Y", [1, 2])
        
        csp.add_variables([var1, var2])
        assert not csp.is_complete()
        
        var1.value = 1
        assert not csp.is_complete()
        
        var2.value = 2
        assert csp.is_complete()

    def test_goal_test(self):
        """Test goal test."""
        csp = CSP()
        var1 = Variable("X", [1, 2])
        var2 = Variable("Y", [1, 2])
        
        csp.add_variables([var1, var2])
        csp.add_constraint(BinaryConstraint(var1, var2, lambda x, y: x != y))
        
        var1.value = 1
        var2.value = 2
        assert csp.goal_test()
        
        var2.value = 1
        assert not csp.goal_test()

    def test_get_assignment(self):
        """Test getting current assignment."""
        csp = CSP()
        var1 = Variable("X", [1, 2])
        var2 = Variable("Y", [1, 2])
        
        csp.add_variables([var1, var2])
        var1.value = 1
        var2.value = 2
        
        assignment = csp.get_assignment()
        assert assignment == {"X": 1, "Y": 2}

    def test_csp_copy(self):
        """Test copying a CSP."""
        csp1 = CSP()
        var1 = Variable("X", [1, 2, 3])
        var2 = Variable("Y", [1, 2, 3])
        
        csp1.add_variables([var1, var2])
        csp1.add_constraint(BinaryConstraint(var1, var2, lambda x, y: x != y))
        var1.value = 1
        
        csp2 = csp1.copy()
        
        # Modify original
        var1.value = 2
        csp1.variables["X"].domain.remove(3)
        
        # Check copy is independent
        assert csp2.variables["X"].value == 1
        assert 3 in csp2.variables["X"].domain

    def test_reset(self):
        """Test resetting all assignments."""
        csp = CSP()
        var1 = Variable("X", [1, 2])
        var2 = Variable("Y", [1, 2])
        
        csp.add_variables([var1, var2])
        var1.value = 1
        var2.value = 2
        
        csp.reset()
        
        assert not var1.is_assigned()
        assert not var2.is_assigned()


class TestUnaryConstraint:
    """Test cases for UnaryConstraint."""

    def test_unary_constraint_creation(self):
        """Test creating a unary constraint."""
        var = Variable("X", [1, 2, 3])
        constraint = UnaryConstraint(var, lambda x: x > 1)
        
        assert var in constraint.get_variables()

    def test_unary_constraint_satisfaction(self):
        """Test unary constraint satisfaction."""
        csp = CSP()
        var = Variable("X", [1, 2, 3])
        csp.add_variable(var)
        
        constraint = UnaryConstraint(var, lambda x: x > 1)
        csp.add_constraint(constraint)
        
        var.value = 1
        assert not constraint.is_satisfied(csp)
        
        var.value = 2
        assert constraint.is_satisfied(csp)

    def test_unary_constraint_unassigned(self):
        """Test unary constraint with unassigned variable."""
        csp = CSP()
        var = Variable("X", [1, 2, 3])
        csp.add_variable(var)
        
        constraint = UnaryConstraint(var, lambda x: x > 1)
        assert constraint.is_satisfied(csp)


class TestBinaryConstraint:
    """Test cases for BinaryConstraint."""

    def test_binary_constraint_creation(self):
        """Test creating a binary constraint."""
        var1 = Variable("X", [1, 2])
        var2 = Variable("Y", [1, 2])
        constraint = BinaryConstraint(var1, var2, lambda x, y: x != y)
        
        assert var1 in constraint.get_variables()
        assert var2 in constraint.get_variables()

    def test_binary_constraint_satisfaction(self):
        """Test binary constraint satisfaction."""
        csp = CSP()
        var1 = Variable("X", [1, 2])
        var2 = Variable("Y", [1, 2])
        csp.add_variables([var1, var2])
        
        constraint = BinaryConstraint(var1, var2, lambda x, y: x != y)
        csp.add_constraint(constraint)
        
        var1.value = 1
        var2.value = 2
        assert constraint.is_satisfied(csp)
        
        var2.value = 1
        assert not constraint.is_satisfied(csp)

    def test_binary_constraint_partial_assignment(self):
        """Test binary constraint with partial assignment."""
        csp = CSP()
        var1 = Variable("X", [1, 2])
        var2 = Variable("Y", [1, 2])
        csp.add_variables([var1, var2])
        
        constraint = BinaryConstraint(var1, var2, lambda x, y: x != y)
        csp.add_constraint(constraint)
        
        var1.value = 1
        assert constraint.is_satisfied(csp)
