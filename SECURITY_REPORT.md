# Security report

## 2026-12-23: ten improvements to the demo (PR #16)

Verdict: 🟡 approved with risks. The owner approved release if the security log gate was met: 27 points reviewed
(Yes 12 · No 0 · Not verified 0 · N/A 15 on the Cloudflare address), full history free of secrets, no real data.
OWASP ZAP remains not verified.

| Check | Result |
| --- | --- |
| pytest, `node --test` | pass |
| `demo/tests/browser_check.py` (flows, hostile URL and storage values, axe; Chromium) | 383 / 383 |
| Semgrep (Python and JavaScript), Bandit | 0 findings |
| pip-audit, npm audit | no known vulnerabilities |
| `scripts/scan_exposed_files.sh`, gitleaks (history) | pass |
| OWASP ZAP, Firefox, Safari, physical phone, screen reader | not verified |

- New browser storage: `gloz-demo-filters` (sessionStorage) keeps only values the lists and buttons offer. The search text is never stored.
- `demo/redirect.py` builds a redirect to the Cloudflare site with a fixed target. It replaces only the HTML pages of the old address.
- New CI dependencies, pinned: `playwright` 1.66.1 and `axe-core` 4.14.1 (lockfile, install scripts off).
- Checklist: the Phase 3 table below still applies; no server, secrets, accounts or external calls were added.

## 2026-12-22 · `feat/fase-3-pulido` (rentals only, phase 3)

**Verdict: 🟡 Approved with risks.** No high findings. MODE A (static, no backend). Built on phase 2; scope: `demo/` and its tests. The Flask app is unchanged. Pre-release re-audit done on 2026-12-22.

| Check | Result |
| --- | --- |
| `pytest` (adds rentals-only wording and page-order test), `node --test` (11; the mortgage test went with the calculator) | ✅ Pass |
| Chromium end to end at 390x664, 390x844, 768x1024, 1280x900 (338 checks: modes, search, filters, chips, counter, detail, compare, links, XSS payload, console, external requests) | ✅ Pass |
| axe-core, all pages, owner view and filter sheet | ✅ No violations |
| `semgrep`, `bandit`, `pip-audit`, `gitleaks` (history and `dist/`), `scan_exposed_files.sh`, banned-API search in `dist/` | ✅ Pass |
| OWASP ZAP (tool could not be obtained: blocked by the session's permission check), Firefox, Safari, physical devices, screen reader | ⚪ Not verified |

No new dependencies, network calls, storage keys or third-party assets. CSP unchanged. Filter chips are painted with `textContent`. Diff reviewed by the author only.

Pre-release checks: local `/.env`, `/.env.backup`, `/db.sql`, `/.git/config` → 404; hostile URL values are ignored or shown as text; storage holds only listing ids, no cookies; the framed page hides itself.

27 points (MODE A): Yes 11 · No 1 · Not verified 0 · N/A 15.

| Points | Result | Evidence |
| --- | --- | --- |
| 02, 11, 24 secrets and history | Yes | `gitleaks` on history and `dist/` |
| 04 HTTPS | Yes | only external link is `https://` |
| 06, 07 validation, XSS | Yes | hostile URL and search values in Chromium |
| 14 headers | **No** (medium) | CSP by `<meta>`; GitHub Pages cannot set `X-Frame-Options`; anti-frame script used |
| 21, 22 packages | Yes | `pip-audit`; no dependency added |
| 23 exposed files | Yes | 404 locally, `scan_exposed_files.sh` |
| 26, 27 review and report | Yes | diff reviewed by the author only; this file |
| 01, 03, 05, 08-10, 12, 13, 15-20, 25 | N/A | no server; no leaked key |

Residual risks D1 and D2 below still apply.

### Header mitigation on Cloudflare Pages (same day)

`demo/build.py` now writes a `_headers` file and the Cloudflare Pages project `hsoja-gloz` builds the demo from GitHub. Preview `feat-fase-3-pulido.hsoja-gloz.pages.dev`: Mozilla HTTP Observatory **A+ (135/100, 12/12)**, so point 14 passes **on the Cloudflare address**. `hsoja.github.io/Gloz/` still cannot send these headers. This scan checks headers only and does not replace OWASP ZAP, which stays not verified. Pushes did not trigger builds on their own, so deployments are started through the Cloudflare API. Pre-release fix: unknown paths such as `/.env` returned the home page with status 200; a `404.html` now answers them. All local scanners and 338 browser checks passed again. OWASP ZAP remains not verified, disclosed to the owner before release.

## 2026-12-22 · `feat/fase-2-rentas` (rental demo, phase 2)

**Verdict: 🟡 Approved with risks.** No high findings. MODE A (static, no backend). Scope: `demo/`, its tests and one CI line that runs the new test. Released through PR #15 to Cloudflare Pages (`hsoja-gloz.pages.dev`) at the owner's request. GitHub Pages (`gh-pages`) is unchanged.

| Check | Result |
| --- | --- |
| `pytest`, `node --test demo/tests/*.test.js` (12) | ✅ Pass |
| Chromium end to end, 1280 and 390 px (105 checks) | ✅ Pass |
| axe-core, all pages and the owner view | ✅ No violations |
| `semgrep`, `bandit`, `pip-audit`, `gitleaks` (history), `scan_exposed_files.sh` | ✅ Pass |
| OWASP ZAP, Firefox, Safari, physical devices, screen reader | ⚪ Not verified |

The simulator, visit, example income and owner panel live in memory only. The simulator has no free-text, file, e-mail or phone fields. No new dependencies, network calls or third-party assets. Diff reviewed by the author only.

27 points (MODE A): Yes 11 · No 1 (14: no `X-Frame-Options`/`nosniff` control on GitHub Pages) · N/A 15 (server). Residual risks D1 and D2 below still apply.

## 2026-12-22 · `feat/demo-ux-es` (static demo: Spanish UI, filters, map, compare)

**Verdict: 🟡 Approved with risks.** No high findings. Scope: `demo/` and its test; the Flask app is unchanged. MODE A (static, no backend). Later merged (#14) and published on 2026-12-22.

| Check | Result |
| --- | --- |
| `pytest` (78 tests, includes safety checks of the built demo) | ✅ Pass |
| `node --test demo/tests/logic.test.js` (8 tests) | ✅ Pass |
| Chromium end to end, 1280 and 390 px (57 checks: XSS payloads, hostile URL, storage, compare limit, keyboard, anti-frame, console, external requests) | ✅ Pass |
| axe-core (WCAG 2.1 A/AA), every page, both widths | ✅ No violations on pages |
| `semgrep` (p/python, p/javascript, p/secrets, p/flask) | ✅ 0 findings |
| `bandit --severity-level medium`, `pip-audit`, `scan_exposed_files.sh` | ✅ Pass |
| `gitleaks` (full history and working tree) | ✅ No leaks |
| Live site: `/.env`, `/.env.backup`, `/db.sql`, `/.git/config` (current version) | ✅ 404 |
| OWASP ZAP, Firefox, Safari, physical phone, screen reader | ⚪ Not verified |

Diff review (by the author, no independent reviewer): no new routes, dependencies, network calls, third-party scripts, CI or `.gitignore` changes. `localStorage` holds favourite ids only; the compare selection is ids in `sessionStorage`.

### 27-point checklist

| # | Result | Evidence |
| --- | --- | --- |
| 02, 11 | Yes | No keys or environment variables in the demo; manual search and gitleaks |
| 04 | Yes | End to end: no external requests; live site sends HSTS |
| 06 | Yes | `logic.test.js`; invalid rate and hostile URL checks |
| 07 | Yes | XSS payloads shown as text; no `innerHTML` (`test_demo_build.py`) |
| 14 | **No** | CSP by `<meta>` only; Pages sends HSTS but no `X-Frame-Options`/`nosniff` seen (residual risk) |
| 21, 22 | Yes | `pip-audit`; no new dependencies |
| 23 | Yes | Four paths return 404 |
| 24 | Yes | gitleaks over all history |
| 25 | N/A | No compromised key |
| 26, 27 | Yes | This section |
| 01, 03, 05, 08, 09, 10, 12, 13, 15-20 | N/A (MODE A) | No server |

Count: Yes 11 · No 1 · Not verified 0 · N/A 15.

| ID | Severity | Residual risk |
| --- | --- | --- |
| D1 | Low | No `frame-ancestors` on GitHub Pages; `js/guard.js` hides the page inside frames |
| D2 | Low | `localStorage` is shared by all `hsoja.github.io` sites; it only holds sample home ids |

## Previous reports

## 2026-12-03 · `feat/static-demo` (public static demo)

**Verdict: 🟡 Approved with risks.** No high findings. No new server code or routes.

| Check | Result |
| --- | --- |
| `pytest` (77 tests, includes a safety check of the built demo) | ✅ Pass |
| `node --test` (5 tests) | ✅ Pass |
| `bandit`, `pip-audit`, `scan_exposed_files.sh`, `gitleaks` (history and built files) | ✅ Pass |
| Chromium, 1100 and 390 px, XSS payload in text fields | ✅ Shown as text; no errors, external requests or overflow |
| `semgrep` | ⚪ Not verified locally; CI runs it |
| OWASP ZAP, published headers and TLS | ⚪ Not verified (not published yet) |

| ID | Severity | Residual risk |
| --- | --- | --- |
| D1 | Low | GitHub Pages cannot send headers, so there is no `frame-ancestors` protection; the demo has no accounts or sensitive actions |
| D2 | Low | `localStorage` is shared by all `hsoja.github.io` sites; it only holds sample home ids |


## 2026-12-03 · `feat/business-concept`

**Verdict: 🟡 Approved with risks** (the residual risks of the report below still apply). New: `/compare`, `/for-agents` and a payment estimate. All are `GET`, store nothing and call no external service.

| Check | Result |
| --- | --- |
| `pytest` (76 tests) | ✅ Pass |
| `bandit --severity-level medium` | ✅ No findings |
| `pip-audit -r requirements-lock.txt` | ✅ No known vulnerabilities |
| `gitleaks` (history and working tree) | ✅ No leaks |
| `scripts/scan_exposed_files.sh` | ✅ Pass |
| Browser check (Chromium, 1280 and 390 px) | ✅ No console errors or horizontal overflow |
| `semgrep` | ⚪ Not verified locally (rule registry unreachable); CI runs it |
| OWASP ZAP | ⚪ Not verified |

## Previous report

**Date:** 2026-11-05 · **Branch:** `feat/restructure-redesign` · **Scope:** full rewrite of the Flask back end and front end, Git history of the public repository.

**Verdict: 🟡 Approved with risks.** No high findings are open. The residual risks below are documented and acceptable for a portfolio demo; they must be addressed before handling real users.

## Tool results

| Check | Result | Notes |
| --- | --- | --- |
| `pytest` (64 tests) | ✅ Pass | Includes abuse cases: no session, CSRF missing/wrong/cross-origin, XSS, SQLi, 413, 429, lockout, route allow-list |
| `pip-audit -r requirements-lock.txt` | ✅ No known vulnerabilities | |
| `bandit --severity-level medium` | ✅ No findings | 5 low-severity B105 false positives: user-facing messages containing the word "password" |
| `semgrep` | ✅ 0 findings | Run locally with 362 rules from the official `semgrep-rules` repository (Flask, Python security, secrets). The registry packs `p/python`, `p/flask`, `p/secrets` could not be downloaded from this environment; CI runs them |
| `gitleaks` (full history, 3 previous commits + working tree) | ✅ No leaks | |
| `scripts/scan_exposed_files.sh` | ✅ Pass | No `.env`, keys, databases or logs tracked; `.gitignore` covers them |
| Browser check (Chromium via Playwright) | ✅ Pass | Sign-up → save homes → account → log-out → failed log-in; no CSP violations; desktop and 390 px mobile |
| OWASP ZAP (DAST) | ⚪ Not verified | No staging deployment yet |

## Findings in the previous version

| ID | Severity | File | Issue | Fix | Status |
| --- | --- | --- | --- | --- | --- |
| G1 | Medium | `gloz.py` | `app.run(debug=True)`: the Werkzeug debugger allows remote code execution if the server is exposed | Debug is always off; `run.py` binds to `127.0.0.1`; production uses Gunicorn | Fixed |
| G2 | Medium | `registrarse.html`, `inicias_secion.html` | Sign-up and log-in forms posted to `#` with no server, validation, password hashing or CSRF protection | Real auth with Argon2id, server-side sessions, CSRF, validation and lockout | Fixed |
| G3 | Low | repo root | Vendored minified Bootstrap and Font Awesome bundles with no version or source recorded | Removed; custom CSS, inline SVG icons and self-hosted OFL fonts with licenses | Fixed |
| G4 | Low | `index.html` | Pages referenced `/static/...` paths that didn't exist; broken markup and links (`register.html`), placeholder navbar content | New template structure; every link and asset is covered by tests | Fixed |
| G5 | Low | `inicias_secion.html` | "Continue with Google / Apple" buttons that did nothing, suggesting an integration that didn't exist | Removed until a real OAuth integration exists | Fixed |
| G6 | Info | Git history | No credentials, keys or personal files found in history | Nothing to rotate | N/A |

## Controls added (checklist)

- [x] Fail-closed configuration: no start without strong `SECRET_KEY` and `IP_HASH_SALT`; default environment is `production`
- [x] No default credentials or admin accounts; debug off everywhere
- [x] Argon2id with automatic rehash; 12-character minimum
- [x] Random session tokens stored as SHA-256; `HttpOnly`, `Secure`, `SameSite=Strict`, `__Host-` prefix in production
- [x] Sessions revoked on log-out, password change (all devices) and account deletion
- [x] Double-submit CSRF token on every `POST`, plus origin check
- [x] Rate limits per route and progressive lockout per account and per IP; identical error for unknown email and wrong password
- [x] Strict validation with allow-listed fields and length limits; 16 KB body limit
- [x] Parameterized SQL only
- [x] CSP `default-src 'self'` with no inline code; HSTS (production), `X-Frame-Options`, `nosniff`, Referrer, Permissions, COOP and CORP headers
- [x] Generic error pages with request id; no stack traces to the client
- [x] Security log in JSON with salted IP hashes; no emails, passwords or tokens
- [x] Explicit route list enforced by tests (detects hidden routes)
- [x] CI with read-only permissions, actions pinned by SHA, Dependabot
- [x] Privacy policy and terms (marked as drafts)
- [x] Images re-encoded without metadata

## Residual risks

| Risk | Severity | Why it's accepted for now | Next step |
| --- | --- | --- | --- |
| Rate limiter is in memory | Low | Single Gunicorn worker in the demo | Redis-backed limiter before scaling |
| No email verification or password reset | Low | Demo accounts with no real data | Add verified email with signed, expiring links |
| No MFA | Low | No privileged roles exist | Add TOTP if agent or admin roles are introduced |
| SQLite | Low | Single instance | PostgreSQL with migrations |
| Legal pages not reviewed by a lawyer | Low | Marked as drafts on the page | Legal review before any real launch |
| Commit author name is public in Git metadata | Info | History already uses GitHub's `noreply` email, so no personal address is exposed | Keep "Keep my email addresses private" enabled on GitHub |
| No DAST scan | Low | No staging environment | Run OWASP ZAP against staging before launch |

## How to reproduce

See [docs/SECURITY.md](docs/SECURITY.md#controls-and-where-they-live) and the commands in the README under *Tests and security checks*.

## Listing photo replacement (2026-12-03)

Photos (Pexels), listing texts, credits and demo mobile header only. pytest, node tests, bandit (medium+), pip-audit, exposed-file scan and gitleaks passed; demo checked in headless Chromium at 1100 and 390 px with no errors, overflow or external requests. Semgrep not run locally. Flask home hero and README screenshots not re-checked visually.
