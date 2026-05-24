from __future__ import annotations
from typing import Dict, Set


class RBACPolicy:
    """Simple role-based access control for datavein resources."""

    def __init__(self):
        self._roles: Dict[str, Set[str]] = {}
        self._assignments: Dict[str, Set[str]] = {}

    def define_role(self, role: str, permissions: Set[str]) -> None:
        self._roles[role] = set(permissions)

    def assign_role(self, principal: str, role: str) -> None:
        if role not in self._roles:
            raise ValueError(
                f"Unknown role: {role!r}. Define it first with define_role()."
            )
        self._assignments.setdefault(principal, set()).add(role)

    def revoke_role(self, principal: str, role: str) -> None:
        self._assignments.get(principal, set()).discard(role)

    def can(self, principal: str, permission: str) -> bool:
        for role in self._assignments.get(principal, []):
            if permission in self._roles.get(role, set()):
                return True
        return False

    def permissions_for(self, principal: str) -> Set[str]:
        result: Set[str] = set()
        for role in self._assignments.get(principal, []):
            result |= self._roles.get(role, set())
        return result
