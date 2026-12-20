# Deployment

The continuous delivery and deployment (CD) this group added, so that each
commit to the default branch is built and deployed automatically.

## Deployments

<https://github.com/CSCI-40500-77100-Fall-2026/se-project-group-2/deployments>

Each entry in the `production` environment was created by a push to `main`, the
default branch. For example,
[this run](https://github.com/CSCI-40500-77100-Fall-2026/se-project-group-2/actions/runs/50664097806)
tested and then deployed commit `85df7f7`.

## Deployment Workflow

Deployment is the `deploy` job in our CI workflow,
[`ci.yml`](https://github.com/CSCI-40500-77100-Fall-2026/se-project-group-2/blob/85df7f70a69c7054a59fd509936c4b6ade88f266/.github/workflows/ci.yml#L68-L77).

**Triggered by commits to the default branch**

- [`ci.yml` lines 13-16](https://github.com/CSCI-40500-77100-Fall-2026/se-project-group-2/blob/85df7f70a69c7054a59fd509936c4b6ade88f266/.github/workflows/ci.yml#L13-L16):
  the workflow starts automatically on every push.
- [`ci.yml` line 70](https://github.com/CSCI-40500-77100-Fall-2026/se-project-group-2/blob/85df7f70a69c7054a59fd509936c4b6ade88f266/.github/workflows/ci.yml#L70):
  the `deploy` job runs only for a push to `main`. Pull requests and other
  branches are tested but not deployed. No manual step is needed.

**Starts only if CI passes**

- [`ci.yml` line 69](https://github.com/CSCI-40500-77100-Fall-2026/se-project-group-2/blob/85df7f70a69c7054a59fd509936c4b6ade88f266/.github/workflows/ci.yml#L69):
  `needs: test` makes the `deploy` job wait for the `test` job, and skips it if
  any step there fails.
- [`ci.yml` lines 19-61](https://github.com/CSCI-40500-77100-Fall-2026/se-project-group-2/blob/85df7f70a69c7054a59fd509936c4b6ade88f266/.github/workflows/ci.yml#L19-L61):
  the `test` job runs the HTML, CSS and JavaScript linters, the Jest tests and
  the pytest tests.

**What the deployment does**

The app runs on one AWS EC2 instance. The `deploy` job copies the repository to
it over SSH and runs
[`deploy.sh`](https://github.com/CSCI-40500-77100-Fall-2026/se-project-group-2/blob/85df7f70a69c7054a59fd509936c4b6ade88f266/deploy/deploy.sh),
which:

1. backs up the PostgreSQL databases;
2. builds and starts the database, user service, community service and frontend
   with [Docker Compose](https://github.com/CSCI-40500-77100-Fall-2026/se-project-group-2/blob/85df7f70a69c7054a59fd509936c4b6ade88f266/docker-compose.yml);
3. installs the gateway's dependencies and restarts it as a
   [systemd service](https://github.com/CSCI-40500-77100-Fall-2026/se-project-group-2/blob/85df7f70a69c7054a59fd509936c4b6ade88f266/deploy/gateway.service);
4. fails the run if the site or the gateway does not respond.

The server's address, user name and SSH key are stored as GitHub repository
secrets (`EC2_HOST`, `EC2_USER`, `EC2_SSH_KEY`), and the database password stays
in a `.env` file on the server. None of them is in the repository. A deployment
does not overwrite the server's existing event data.

## Live Deployment

<http://3.20.79.126:8080>

## How to try it

Open the live URL, create an account on the **Log In** page, then post an event
from the **Create an Event** page. To see a deployment happen, push a commit to
`main` and watch the run under the repository's **Actions** tab. A new entry
appears on the deployments page when it finishes.
