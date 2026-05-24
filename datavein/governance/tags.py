from __future__ import annotations
from typing import Dict, List, Set


class TagManager:
    """Tag taxonomy for datavein resources (tables, columns, namespaces)."""

    def __init__(self):
        self._tags: Dict[str, Set[str]] = {}

    def tag(self, resource: str, *labels: str) -> None:
        self._tags.setdefault(resource, set()).update(labels)

    def untag(self, resource: str, *labels: str) -> None:
        if resource in self._tags:
            self._tags[resource].difference_update(labels)

    def get_tags(self, resource: str) -> List[str]:
        return sorted(self._tags.get(resource, set()))

    def find_by_tag(self, label: str) -> List[str]:
        return sorted(r for r, tags in self._tags.items() if label in tags)

    def all_tags(self) -> List[str]:
        seen: Set[str] = set()
        for tags in self._tags.values():
            seen |= tags
        return sorted(seen)
