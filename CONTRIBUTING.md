# Contributing to datavein

Thank you for contributing! Please read this guide before opening a PR.

---

## Commit message convention

datavein uses [Conventional Commits](https://www.conventionalcommits.org/).

```
<type>(<optional scope>): <short description in lowercase>
```

| Type | When to use |
|------|-------------|
| `feat` | New feature visible to users |
| `fix` | Bug fix |
| `chore` | Build, tooling, dependency updates (no production code change) |
| `docs` | Documentation only |
| `test` | Adding or updating tests |
| `refactor` | Code change that neither fixes a bug nor adds a feature |

**Examples:**

```
feat(catalog): add AWS Glue catalog backend
fix(cli): handle missing datavein.toml gracefully
chore(deps): bump pyarrow to 15.0
docs: expand quickstart example in README
test(governance): add rbac edge-case coverage
refactor(compute): extract engine selection to factory function
```

---

## Branch naming

| Pattern | Purpose |
|---------|---------|
| `feature/<description>` | New functionality |
| `fix/<description>` | Bug fix |
| `chore/<description>` | Tooling / maintenance |
| `docs/<description>` | Documentation-only update |
| `release/v<semver>` | Release stabilisation |

---

## Merge flow

```
feature/*  →  develop  →  release/v*  →  main
```

| Branch | Rule |
|--------|------|
| `main` | Published releases only. Tagged `vX.Y.Z`. Never commit directly. |
| `develop` | Integration branch. CI must be green before merging. |
| `release/v*` | RC stabilisation — only bug fixes allowed, no new features. |
| `feature/*` | Cut from `develop`, merge back to `develop` via PR. |

---

## Pull request process

1. Open a PR targeting `develop` (or `main` for critical hotfixes).
2. Fill in the PR template completely.
3. Ensure all CI checks pass (`hatch run test` green on all matrix versions).
4. Request at least one review.
5. Squash-merge — use the conventional commit summary as the PR title.

---

## Local development

```bash
# Install hatch
pip install hatch

# Run tests
hatch run test

# Stop on first failure
hatch run test -- -x

# Build wheel + sdist
hatch build
```

---

## Checklist before opening a PR

- [ ] `hatch run test` passes locally
- [ ] New public APIs have docstrings or are self-documenting
- [ ] No hardcoded credentials or secrets
- [ ] Commit messages follow conventional commits format
