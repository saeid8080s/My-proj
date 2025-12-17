"""Heuristics for CSP solving: MRV, Degree, Forward Checking, and AC-3."""

from typing import Any, Dict, List, Optional, Set, Tuple
from copy import deepcopy

from .base import CSP, Variable, Domain
from .constraints import Constraint, BinaryConstraint


class MRV:
    """Minimum Remaining Values (MRV) heuristic for variable selection."""

    @staticmethod
    def select_variable(csp: CSP) -> Optional[Variable]:
        """
        Select the unassigned variable with the minimum remaining values in its domain.

        Args:
            csp: The CSP instance.

        Returns:
            Variable with minimum remaining values, or None if no unassigned variables.
        """
        unassigned = csp.get_unassigned_variables()
        if not unassigned:
            return None
        
        # Return variable with smallest domain
        return min(unassigned, key=lambda var: len(var.domain))


class DegreeHeuristic:
    """Degree heuristic for breaking ties in variable selection."""

    @staticmethod
    def select_variable(csp: CSP) -> Optional[Variable]:
        """
        Select the unassigned variable with the highest degree (most constraints).

        Args:
            csp: The CSP instance.

        Returns:
            Variable with highest degree among unassigned variables.
        """
        unassigned = csp.get_unassigned_variables()
        if not unassigned:
            return None
        
        # Return variable with most unassigned neighbors
        def count_unassigned_neighbors(var: Variable) -> int:
            neighbors = csp.get_neighbors(var)
            return sum(1 for n in neighbors if not n.is_assigned())
        
        return max(unassigned, key=count_unassigned_neighbors)

    @staticmethod
    def select_with_mrv(csp: CSP) -> Optional[Variable]:
        """
        Select variable using MRV as primary heuristic and degree as tiebreaker.

        Args:
            csp: The CSP instance.

        Returns:
            Selected variable based on combined heuristics.
        """
        unassigned = csp.get_unassigned_variables()
        if not unassigned:
            return None
        
        # Find minimum domain size
        min_domain_size = min(len(var.domain) for var in unassigned)
        candidates = [var for var in unassigned if len(var.domain) == min_domain_size]
        
        if len(candidates) == 1:
            return candidates[0]
        
        # Break ties using degree heuristic
        def count_unassigned_neighbors(var: Variable) -> int:
            neighbors = csp.get_neighbors(var)
            return sum(1 for n in neighbors if not n.is_assigned())
        
        return max(candidates, key=count_unassigned_neighbors)


class ForwardChecking:
    """Forward Checking constraint propagation."""

    @staticmethod
    def propagate(
        csp: CSP, variable: Variable, value: Any
    ) -> Tuple[bool, Dict[Variable, Set[Any]]]:
        """
        Apply forward checking constraint propagation.

        Check if assigning value to variable causes any domain wipeout
        and remove inconsistent values from neighbor domains.

        Args:
            csp: The CSP instance.
            variable: Variable being assigned.
            value: Value being assigned to the variable.

        Returns:
            Tuple of (success: bool, removed_values: Dict[Variable, Set[removed_values]])
            success is False if any domain becomes empty (wipeout).
            removed_values tracks which values were removed for backtracking.
        """
        removed_values: Dict[Variable, Set[Any]] = {}
        
        # Save current domain states before modification
        neighbors = csp.get_neighbors(variable)
        
        for neighbor in neighbors:
            if neighbor.is_assigned():
                continue
            
            removed_values[neighbor] = set()
            
            # Check each value in neighbor's domain
            for neighbor_value in list(neighbor.domain.values):
                # Check if this value is consistent with the assignment
                if not ForwardChecking._is_consistent_with_neighbors(
                    variable, value, neighbor, neighbor_value, csp
                ):
                    neighbor.domain.remove(neighbor_value)
                    removed_values[neighbor].add(neighbor_value)
            
            # Check for domain wipeout
            if len(neighbor.domain) == 0:
                return False, removed_values
        
        return True, removed_values

    @staticmethod
    def _is_consistent_with_neighbors(
        var1: Variable, val1: Any, var2: Variable, val2: Any, csp: CSP
    ) -> bool:
        """
        Check if assigning val1 to var1 is consistent with assigning val2 to var2.

        Args:
            var1: First variable.
            val1: Value for first variable.
            var2: Second variable.
            val2: Value for second variable.
            csp: The CSP instance.

        Returns:
            True if the assignment is consistent, False otherwise.
        """
        # Check all binary constraints between var1 and var2
        for constraint in csp.constraints:
            if not isinstance(constraint, BinaryConstraint):
                continue
            
            vars_in_constraint = constraint.get_variables()
            if var1 not in vars_in_constraint or var2 not in vars_in_constraint:
                continue
            
            # Check the constraint with the proposed values
            if constraint.var1 == var1 and constraint.var2 == var2:
                if not constraint.predicate(val1, val2):
                    return False
            elif constraint.var1 == var2 and constraint.var2 == var1:
                if not constraint.predicate(val2, val1):
                    return False
        
        return True

    @staticmethod
    def restore(csp: CSP, removed_values: Dict[Variable, Set[Any]]) -> None:
        """
        Restore removed values to variable domains during backtracking.

        Args:
            csp: The CSP instance.
            removed_values: Dictionary of removed values to restore.
        """
        for variable, values in removed_values.items():
            for value in values:
                variable.domain.restore(value)


class AC3:
    """AC-3 (Arc Consistency) constraint propagation algorithm."""

    @staticmethod
    def propagate(csp: CSP) -> Tuple[bool, Dict[Variable, Set[Any]]]:
        """
        Apply AC-3 constraint propagation to the entire CSP.

        Args:
            csp: The CSP instance.

        Returns:
            Tuple of (success: bool, removed_values: Dict[Variable, Set[removed_values]])
            success is False if any domain becomes empty.
        """
        removed_values: Dict[Variable, Set[Any]] = {}
        
        # Initialize queue with all arcs (Xi, Xj) where i != j
        queue: List[Tuple[Variable, Variable]] = []
        for var1 in csp.variables.values():
            for var2 in csp.get_neighbors(var1):
                queue.append((var1, var2))
        
        while queue:
            xi, xj = queue.pop(0)
            
            # Track removed values for backtracking
            if xi not in removed_values:
                removed_values[xi] = set()
            
            # Revise the domain of Xi
            if AC3._revise(csp, xi, xj, removed_values[xi]):
                # If domain of Xi became empty, no solution exists
                if len(xi.domain) == 0:
                    return False, removed_values
                
                # Add all neighboring arcs (Xk, Xi) to queue
                for xk in csp.get_neighbors(xi):
                    if xk != xj:
                        queue.append((xk, xi))
        
        return True, removed_values

    @staticmethod
    def _revise(
        csp: CSP, xi: Variable, xj: Variable, removed: Set[Any]
    ) -> bool:
        """
        Revise the domain of variable Xi to remove values inconsistent with Xj.

        Args:
            csp: The CSP instance.
            xi: Variable to revise.
            xj: Variable to check against.
            removed: Set to track removed values.

        Returns:
            True if any value was removed, False otherwise.
        """
        revised = False
        
        # Get constraint between xi and xj
        constraint = AC3._get_constraint(csp, xi, xj)
        
        # Check each value in Xi's domain
        for xi_value in list(xi.domain.values):
            # Check if there exists a value in Xj's domain consistent with this value
            found_consistent = False
            for xj_value in xj.domain.values:
                if AC3._is_consistent_with_constraint(
                    constraint, xi, xi_value, xj, xj_value
                ):
                    found_consistent = True
                    break
            
            # If no consistent value found in Xj, remove from Xi
            if not found_consistent:
                xi.domain.remove(xi_value)
                removed.add(xi_value)
                revised = True
        
        return revised

    @staticmethod
    def _get_constraint(csp: CSP, var1: Variable, var2: Variable) -> Optional[Constraint]:
        """
        Get the constraint between two variables.

        Args:
            csp: The CSP instance.
            var1: First variable.
            var2: Second variable.

        Returns:
            The constraint between the variables, or None if no constraint exists.
        """
        for constraint in csp.constraints:
            vars_in_constraint = constraint.get_variables()
            if var1 in vars_in_constraint and var2 in vars_in_constraint:
                return constraint
        return None

    @staticmethod
    def _is_consistent_with_constraint(
        constraint: Optional[Constraint],
        var1: Variable,
        val1: Any,
        var2: Variable,
        val2: Any,
    ) -> bool:
        """
        Check if values are consistent with a constraint.

        Args:
            constraint: The constraint to check.
            var1: First variable.
            val1: Value for first variable.
            var2: Second variable.
            val2: Value for second variable.

        Returns:
            True if consistent, False otherwise.
        """
        if constraint is None:
            return True
        
        if not isinstance(constraint, BinaryConstraint):
            return True
        
        if constraint.var1 == var1 and constraint.var2 == var2:
            return constraint.predicate(val1, val2)
        elif constraint.var1 == var2 and constraint.var2 == var1:
            return constraint.predicate(val2, val1)
        
        return True

    @staticmethod
    def restore(csp: CSP, removed_values: Dict[Variable, Set[Any]]) -> None:
        """
        Restore removed values to variable domains during backtracking.

        Args:
            csp: The CSP instance.
            removed_values: Dictionary of removed values to restore.
        """
        for variable, values in removed_values.items():
            for value in values:
                variable.domain.restore(value)
