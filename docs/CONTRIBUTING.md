# Contributing to MindMosaic

Thanks for your interest. This is a personal portfolio project, but pull requests are welcome — especially around accessibility, internationalisation of crisis resources, and additional pattern-detection heuristics.

## Local setup

```
git clone https://github.com/jgohel9902/mindmosaic.git
cd mindmosaic
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r backend/requirements.txt
uvicorn app.main:app --reload --app-dir backend
```

Open http://localhost:8000 to see the landing page.

## Code style

- Python: `ruff check .` must pass with no warnings before a PR is reviewable.
- Line length is 100; we ignore E501 to allow occasional long URLs in comments.
- Type hints encouraged but not strictly required for v1.

## Tests

Add at least one test for any non-trivial change. Bug fixes should come with a test that fails on `main` and passes on the branch. Run `pytest` locally before pushing.

## Commit messages

Conventional-style is appreciated but not enforced. Prefer present-tense imperative ("Add tag impact filtering" over "Added tag impact filtering").

## Crisis-related changes

The crisis detection layer and resource list are intentionally conservative. Changes that broaden detection or modify resource recommendations require an explicit reason in the PR description and a maintainer's approval.
