# Contributing

## Setup

Python 3.12 or newer. See *Run it locally* in the README.

## Checks before a pull request

```bash
python -m pytest
node --test demo/tests/logic.test.js
pip-audit -r requirements-lock.txt
bandit -q -r app wsgi.py run.py --severity-level medium
bash scripts/scan_exposed_files.sh
gitleaks git . --log-opts=--all --redact=100
```

## Workflow

1. Never commit to `main`. Create a branch: `feat/…`, `fix/…`, `docs/…`, `chore/…` or `security/…`.
2. Use [Conventional Commits](https://www.conventionalcommits.org/) in English, one logical change per commit.
3. Open a pull request explaining **what**, **why**, **how it was tested** and **risks**.
4. Merge only when CI is green and the owner approves.

## Security rules

- Never commit secrets, `.env` files, keys, databases or real personal data.
- Use your GitHub `noreply` email as commit author.
- If a secret leaks: rotate it first, then tell the owner. Do not rewrite history without approval.
- Document accepted risks and findings in `SECURITY_REPORT.md`.

## Troubleshooting

- **The app refuses to start:** `SECRET_KEY` and `IP_HASH_SALT` in `.env` must exist, be long enough and differ.
- **Public demo:** run `python demo/build.py`; `demo/dist` is published on the `gh-pages` branch.
