"""
datavein quickstart — demonstrates catalog, RBAC, audit log, and tag manager.

Run:
    python examples/quickstart.py
"""
from datavein.governance.rbac import RBACPolicy
from datavein.governance.audit import AuditLog
from datavein.governance.tags import TagManager


def demo_rbac():
    print("\n--- RBAC ---")
    policy = RBACPolicy()
    policy.define_role("analyst", {"read", "scan"})
    policy.define_role("admin", {"read", "scan", "write", "drop"})
    policy.assign_role("alice", "analyst")
    policy.assign_role("bob", "admin")

    print(f"alice can read:  {policy.can('alice', 'read')}")   # True
    print(f"alice can write: {policy.can('alice', 'write')}")  # False
    print(f"bob   can drop:  {policy.can('bob',   'drop')}")   # True
    print(f"alice perms:     {sorted(policy.permissions_for('alice'))}")


def demo_audit():
    print("\n--- Audit log ---")
    audit = AuditLog()
    audit.record("alice", "scan",  "analytics.events",   rows=1_000)
    audit.record("bob",   "write", "analytics.events",   rows=50)
    audit.record("alice", "scan",  "analytics.sessions", rows=200)

    alice_events = audit.query(principal="alice")
    print(f"Alice events : {len(alice_events)}")
    write_events = audit.query(action="write")
    print(f"Write events : {len(write_events)}")


def demo_tags():
    print("\n--- Tags ---")
    tags = TagManager()
    tags.tag("analytics.events",   "pii", "clickstream")
    tags.tag("analytics.sessions", "clickstream")
    tags.tag("finance.invoices",   "pii", "sensitive")

    print(f"PII tables       : {tags.find_by_tag('pii')}")
    print(f"Clickstream tags : {tags.find_by_tag('clickstream')}")
    print(f"All tags         : {tags.all_tags()}")


if __name__ == "__main__":
    print("datavein quickstart")
    demo_rbac()
    demo_audit()
    demo_tags()
    print("\nDone.")
