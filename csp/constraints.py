"""Constraint classes for CSP."""

from abc import ABC, abstractmethod
from typing import Any, Callable, Dict, List, Optional, Tuple


class Constraint(ABC):
    """Base class for constraints."""

    @abstractmethod
    def get_variables(self) -> List[Any]:
        """Get the variables involved in this constraint."""
        pass

    @abstractmethod
    def is_satisfied(self, csp: "CSP") -> bool:
        """
        Check if the constraint is satisfied.

        Args:
            csp: The CSP instance to check against.

        Returns:
            True if the constraint is satisfied, False otherwise.
        """
        pass

    @abstractmethod
    def copy(self, var_mapping: Dict[Any, Any]) -> "Constraint":
        """
        Create a copy of the constraint with remapped variables.

        Args:
            var_mapping: Dictionary mapping old variables to new variables.

        Returns:
            New constraint instance with remapped variables.
        """
        pass


class UnaryConstraint(Constraint):
    """A constraint involving a single variable."""

    def __init__(self, variable: "Variable", predicate: Callable[[Any], bool]):
        """
        Initialize a unary constraint.

        Args:
            variable: Variable involved in the constraint.
            predicate: Function that returns True if the constraint is satisfied.
        """
        self.variable = variable
        self.predicate = predicate

    def get_variables(self) -> List["Variable"]:
        """Get the variables involved in this constraint."""
        return [self.variable]

    def is_satisfied(self, csp: "CSP") -> bool:
        """
        Check if the constraint is satisfied.

        Args:
            csp: The CSP instance to check against.

        Returns:
            True if the constraint is satisfied, False otherwise.
        """
        if not self.variable.is_assigned():
            return True
        return self.predicate(self.variable.value)

    def copy(self, var_mapping: Dict["Variable", "Variable"]) -> "UnaryConstraint":
        """
        Create a copy of the constraint with remapped variables.

        Args:
            var_mapping: Dictionary mapping old variables to new variables.

        Returns:
            New UnaryConstraint instance with remapped variables.
        """
        new_var = var_mapping.get(self.variable, self.variable)
        return UnaryConstraint(new_var, self.predicate)


class BinaryConstraint(Constraint):
    """A constraint involving two variables."""

    def __init__(
        self,
        var1: "Variable",
        var2: "Variable",
        predicate: Callable[[Any, Any], bool],
    ):
        """
        Initialize a binary constraint.

        Args:
            var1: First variable involved in the constraint.
            var2: Second variable involved in the constraint.
            predicate: Function that returns True if the constraint is satisfied for (var1, var2).
        """
        self.var1 = var1
        self.var2 = var2
        self.predicate = predicate

    def get_variables(self) -> List["Variable"]:
        """Get the variables involved in this constraint."""
        return [self.var1, self.var2]

    def is_satisfied(self, csp: "CSP") -> bool:
        """
        Check if the constraint is satisfied.

        Args:
            csp: The CSP instance to check against.

        Returns:
            True if the constraint is satisfied, False otherwise.
        """
        # If either variable is not assigned, we can't check the constraint yet
        if not self.var1.is_assigned() or not self.var2.is_assigned():
            return True
        
        return self.predicate(self.var1.value, self.var2.value)

    def copy(self, var_mapping: Dict["Variable", "Variable"]) -> "BinaryConstraint":
        """
        Create a copy of the constraint with remapped variables.

        Args:
            var_mapping: Dictionary mapping old variables to new variables.

        Returns:
            New BinaryConstraint instance with remapped variables.
        """
        new_var1 = var_mapping.get(self.var1, self.var1)
        new_var2 = var_mapping.get(self.var2, self.var2)
        return BinaryConstraint(new_var1, new_var2, self.predicate)


# Import at the end to avoid circular imports
from .base import CSP, Variable
