"""Backtracking solver with various heuristics and constraint propagation."""

from typing import Any, Dict, List, Optional, Tuple

from .base import CSP, Variable
from .heuristics import MRV, DegreeHeuristic, ForwardChecking, AC3


class BacktrackingSolver:
    """Backtracking solver for CSP with support for various heuristics."""

    def __init__(
        self,
        use_mrv: bool = False,
        use_degree: bool = False,
        use_forward_checking: bool = False,
        use_ac3: bool = False,
    ):
        """
        Initialize the backtracking solver.

        Args:
            use_mrv: Use Minimum Remaining Values heuristic for variable selection.
            use_degree: Use Degree heuristic (automatically combined with MRV if both True).
            use_forward_checking: Use Forward Checking constraint propagation.
            use_ac3: Use AC-3 constraint propagation.
        """
        self.use_mrv = use_mrv
        self.use_degree = use_degree
        self.use_forward_checking = use_forward_checking
        self.use_ac3 = use_ac3
        
        self.stats = {
            "nodes_explored": 0,
            "assignments": 0,
            "failures": 0,
            "constraint_checks": 0,
        }

    def solve(self, csp: CSP) -> Optional[Dict[str, Any]]:
        """
        Solve the CSP using backtracking.

        Args:
            csp: The CSP instance to solve.

        Returns:
            Dictionary mapping variable names to values if solution found, None otherwise.
        """
        # Reset statistics
        self.stats = {
            "nodes_explored": 0,
            "assignments": 0,
            "failures": 0,
            "constraint_checks": 0,
        }
        
        # Create a copy to avoid modifying the original
        csp_copy = csp.copy()
        
        # Apply initial constraint propagation if AC-3 is enabled
        if self.use_ac3:
            success, _ = AC3.propagate(csp_copy)
            if not success:
                return None
        
        # Perform backtracking search
        result = self._backtrack(csp_copy)
        return result

    def _backtrack(self, csp: CSP) -> Optional[Dict[str, Any]]:
        """
        Recursive backtracking search.

        Args:
            csp: The CSP instance.

        Returns:
            Dictionary mapping variable names to values if solution found, None otherwise.
        """
        self.stats["nodes_explored"] += 1
        
        # Check if we've reached a complete assignment
        if csp.is_complete():
            if csp.goal_test():
                return csp.get_assignment()
            else:
                self.stats["failures"] += 1
                return None
        
        # Select an unassigned variable
        var = self._select_variable(csp)
        if var is None:
            return None
        
        # Try each value in the variable's domain
        for value in list(var.domain.values):
            self.stats["constraint_checks"] += 1
            
            # Check if this assignment is consistent
            if csp.is_consistent(var, value):
                # Save state for backtracking
                csp_state = self._save_state(csp)
                
                # Make the assignment
                var.value = value
                self.stats["assignments"] += 1
                
                # Apply constraint propagation if enabled
                propagation_success = True
                propagation_state = None
                
                if self.use_forward_checking:
                    propagation_success, propagation_state = ForwardChecking.propagate(
                        csp, var, value
                    )
                elif self.use_ac3:
                    propagation_success, propagation_state = AC3.propagate(csp)
                
                # If constraint propagation was successful, continue backtracking
                if propagation_success:
                    result = self._backtrack(csp)
                    if result is not None:
                        return result
                
                # Backtrack: restore state
                self._restore_state(csp, csp_state)
                if propagation_state is not None:
                    if self.use_forward_checking:
                        ForwardChecking.restore(csp, propagation_state)
                    elif self.use_ac3:
                        AC3.restore(csp, propagation_state)
                
                self.stats["failures"] += 1
        
        return None

    def _select_variable(self, csp: CSP) -> Optional[Variable]:
        """
        Select the next variable to assign.

        Args:
            csp: The CSP instance.

        Returns:
            Selected variable or None if no unassigned variables.
        """
        if self.use_mrv and self.use_degree:
            return DegreeHeuristic.select_with_mrv(csp)
        elif self.use_mrv:
            return MRV.select_variable(csp)
        elif self.use_degree:
            return DegreeHeuristic.select_variable(csp)
        else:
            # Simple selection: first unassigned variable
            unassigned = csp.get_unassigned_variables()
            return unassigned[0] if unassigned else None

    def _save_state(self, csp: CSP) -> Dict[str, Any]:
        """
        Save the current state of the CSP for backtracking.

        Args:
            csp: The CSP instance.

        Returns:
            Dictionary containing the saved state.
        """
        state = {}
        for var_name, var in csp.variables.items():
            state[var_name] = {
                "value": var.value,
                "domain": var.domain.copy(),
            }
        return state

    def _restore_state(self, csp: CSP, state: Dict[str, Any]) -> None:
        """
        Restore a previously saved state of the CSP.

        Args:
            csp: The CSP instance.
            state: Dictionary containing the saved state.
        """
        for var_name, var_state in state.items():
            var = csp.variables[var_name]
            var.value = var_state["value"]
            var.domain = var_state["domain"]

    def get_stats(self) -> Dict[str, int]:
        """
        Get solver statistics.

        Returns:
            Dictionary containing statistics about the solving process.
        """
        return self.stats.copy()

    def reset_stats(self) -> None:
        """Reset solver statistics."""
        self.stats = {
            "nodes_explored": 0,
            "assignments": 0,
            "failures": 0,
            "constraint_checks": 0,
        }
