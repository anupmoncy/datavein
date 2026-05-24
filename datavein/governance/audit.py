from __future__ import annotations
import datetime
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class AuditEvent:
    principal: str
    action: str
    resource: str
    timestamp: datetime.datetime = field(default_factory=datetime.datetime.utcnow)
    metadata: dict = field(default_factory=dict)


class AuditLog:
    """Append-only audit log. Default backend is in-memory; swap for SQLite via config."""

    def __init__(self):
        self._events: List[AuditEvent] = []

    def record(self, principal: str, action: str, resource: str, **metadata) -> None:
        self._events.append(
            AuditEvent(
                principal=principal, action=action, resource=resource, metadata=metadata
            )
        )

    def query(
        self,
        principal: Optional[str] = None,
        action: Optional[str] = None,
        resource: Optional[str] = None,
    ) -> List[AuditEvent]:
        results = self._events
        if principal:
            results = [e for e in results if e.principal == principal]
        if action:
            results = [e for e in results if e.action == action]
        if resource:
            results = [e for e in results if e.resource == resource]
        return results

    def all(self) -> List[AuditEvent]:
        return list(self._events)
