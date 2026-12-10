# DevOps Assignment 3 — Jenkins CI/CD Pipeline (Flask + MySQL)

Simple notes web app (Flask + MySQL) with a full Jenkins Declarative
Pipeline: lint, build, containerised deployment (app + database), Selenium
tests in Docker with a JUnit XML report, and email notification.

## Project layout

```
app/                  Flask application (app.py, templates/, requirements.txt)
app/Dockerfile        Application image
tests/                Selenium test cases (pytest) + test image Dockerfile
docker-compose.yml    Local run: app + MySQL (for development only)
Jenkinsfile           Declarative pipeline (5 stages + email notification)
```

## Run locally (needs Docker)

```bash
docker compose up --build
# open http://localhost:5000
```

## Pipeline stages

1. **Checkout** — code from GitHub.
2. **Code Linting** — flake8; fails on syntax errors (E9/F), full report
   saved as `lint-report.txt`.
3. **Code Build** — virtualenv, install dependencies, byte-compile sources.
4. **Containerized Deployment** — MySQL 8.0 in one container, the Flask
   app in another, both on Docker network `notes-net`; verified with
   `curl http://localhost:5000/health`.
5. **Containerized Selenium Testing** — test image (Python + Chromium)
   runs 3 Selenium tests against the deployed app; JUnit report written
   to `test-reports/report.xml` and archived as a build artifact.
6. **Email Notification** (post / always) — build number, status and build
   URL, with `report.xml` attached, for both success and failure.

## GitHub webhook

Repository Settings → Webhooks → Add webhook:
Payload URL `http://34.207.204.231:8080/github-webhook/`,
Content type `application/json`, event: just the push event.
The Jenkins job uses "GitHub hook trigger for GITScm polling".

Pipeline trigger: first automated build test.

Pipeline trigger test 2: job recreated via Jenkins API.

Pipeline trigger test 3: verify email notification.

Pipeline trigger test 4: verify email notification after SMTP password saved.

Pipeline trigger test 5: verify email notification after Extended E-mail fix.

Trigger build 6 - verify email fix (port 465 + SSL)
