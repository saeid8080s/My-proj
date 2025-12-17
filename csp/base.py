"""Base CSP (Constraint Satisfaction Problem) class."""

from typing import Any, Dict, List, Optional, Set, Tuple, Union


class Domain:
    """Represents the domain of possible values for a variable."""

    def __init__(self, values: Union[List[Any], Set[Any]]):
        """
        Initialize a domain with possible values.

        Args:
            values: List or set of possible values for the domain.
        """
        self.values = set(values) if isinstance(values, list) else values.copy()

    def __contains__(self, value: Any) -> bool:
        """Check if a value is in the domain."""
        return value in self.values

    def __len__(self) -> int:
        """Return the number of values in the domain."""
        return len(self.values)

    def __iter__(self):
        """Iterate over domain values."""
        return iter(self.values)

    def __repr__(self) -> str:
        """String representation of the domain."""
        return f"Domain({sorted(self.values)})"

    def copy(self) -> "Domain":
        """Create a copy of this domain."""
        return Domain(self.values.copy())

    def remove(self, value: Any) -> bool:
        """
        Remove a value from the domain.

        Returns:
            True if value was removed, False if it wasn't in the domain.
        """
        if value in self.values:
            self.values.remove(value)
            return True
        return False

    def restore(self, value: Any) -> None:
        """Add a value back to the domain."""
        self.values.add(value)


class Variable:
    """Represents a variable in a CSP."""

    def __init__(self, name: str, domain: Union[Domain, List[Any], Set[Any]]):
        """
        Initialize a variable.

        Args:
            name: Name of the variable.
            domain: Domain of possible values or initial values.
        """
        self.name = name
        if isinstance(domain, Domain):
            self.domain = domain
        else:
            self.domain = Domain(domain)
        self.value: Optional[Any] = None

    def __repr__(self) -> str:
        """String representation of the variable."""
        if self.value is not None:
            return f"Variable({self.name}={self.value})"
        return f"Variable({self.name})"

    def __hash__(self) -> int:
        """Hash based on variable name."""
        return hash(self.name)

    def __eq__(self, other) -> bool:
        """Equality based on variable name."""
        if isinstance(other, Variable):
            return self.name == other.name
        return False

    def is_assigned(self) -> bool:
        """Check if the variable has been assigned a value."""
        return self.value is not None

    def unassign(self) -> None:
        """Remove the current assignment."""
        self.value = None


class CSP:
    """Base Constraint Satisfaction Problem class."""

    def __init__(self):
        """Initialize an empty CSP."""
        self.variables: Dict[str, Variable] = {}
        self.constraints: List["Constraint"] = []
        self._neighbors: Dict[Variable, Set[Variable]] = {}

    def add_variable(self, variable: Variable) -> None:
        """
        Add a variable to the CSP.

        Args:
            variable: Variable to add.
        """
        if variable.name not in self.variables:
            self.variables[variable.name] = variable
            self._neighbors[variable] = set()

    def add_variables(self, variables: List[Variable]) -> None:
        """
        Add multiple variables to the CSP.

        Args:
            variables: List of variables to add.
        """
        for variable in variables:
            self.add_variable(variable)

    def add_constraint(self, constraint: "Constraint") -> None:
        """
        Add a constraint to the CSP.

        Args:
            constraint: Constraint to add.
        """
        self.constraints.append(constraint)
        
        # Register neighbors
        variables = constraint.get_variables()
        for i, var1 in enumerate(variables):
            for var2 in variables[i + 1 :]:
                if var2 not in self._neighbors[var1]:
                    self._neighbors[var1].add(var2)
                if var1 not in self._neighbors[var2]:
                    self._neighbors[var2].add(var1)

    def get_neighbors(self, variable: Variable) -> Set[Variable]:
        """
        Get the neighbors of a variable (variables involved in constraints with it).

        Args:
            variable: Variable to get neighbors for.

        Returns:
            Set of neighboring variables.
        """
        return self._neighbors.get(variable, set())

    def get_unassigned_variables(self) -> List[Variable]:
        """
        Get all unassigned variables.

        Returns:
            List of unassigned variables.
        """
        return [var for var in self.variables.values() if not var.is_assigned()]

    def is_consistent(self, variable: Variable, value: Any) -> bool:
        """
        Check if assigning a value to a variable is consistent with current assignments.

        Args:
            variable: Variable to check.
            value: Value to assign.

        Returns:
            True if the assignment is consistent, False otherwise.
        """
        # Temporarily assign the value
        variable.value = value
        
        # Check all constraints
        for constraint in self.constraints:
            if variable in constraint.get_variables():
                if not constraint.is_satisfied(self):
                    variable.value = None
                    return False
        
        variable.value = None
        return True

    def is_complete(self) -> bool:
        """
        Check if all variables are assigned.

        Returns:
            True if all variables are assigned, False otherwise.
        """
        return all(var.is_assigned() for var in self.variables.values())

    def goal_test(self) -> bool:
        """
        Check if the CSP is solved (complete and consistent).

        Returns:
            True if the CSP is solved, False otherwise.
        """
        if not self.is_complete():
            return False
        
        for constraint in self.constraints:
            if not constraint.is_satisfied(self):
                return False
        
        return True

    def get_assignment(self) -> Dict[str, Any]:
        """
        Get the current assignment of all variables.

        Returns:
            Dictionary mapping variable names to their assigned values.
        """
        return {var.name: var.value for var in self.variables.values() if var.is_assigned()}

    def copy(self) -> "CSP":
        """Create a copy of the CSP with deep copies of variables and their domains."""
        new_csp = CSP()
        
        # Copy variables with their domains
        var_mapping = {}
        for var_name, var in self.variables.items():
            new_var = Variable(var.name, var.domain.copy())
            new_var.value = var.value
            new_csp.add_variable(new_var)
            var_mapping[var] = new_var
        
        # Copy constraints (mapping variables)
        for constraint in self.constraints:
            new_csp.add_constraint(constraint.copy(var_mapping))
        
        return new_csp

    def reset(self) -> None:
        """Reset all variable assignments."""
        for var in self.variables.values():
            var.unassign()


# Import at the end to avoid circular imports
from .constraints import Constraint
