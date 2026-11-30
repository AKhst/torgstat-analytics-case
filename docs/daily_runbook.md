# Daily Runbook

Run warehouse commands from the repository root on the Mac or another
Docker/Python host. Run Power BI Desktop in Windows.

## Start or diagnose PostgreSQL

```bash
docker compose up -d --wait --wait-timeout 90 postgres
docker compose ps postgres
./check_postgres.sh
```

For a connection problem, check that the container is healthy and the host
port from `.env` is published:

```bash
docker compose logs --tail=100 postgres
docker compose port postgres 5432
nc -vz localhost 5433
```

Use your configured port if it differs from `5433`. If dbt reports
authentication failure, source the repository's `.env` and use the project
profile. The app role uses `APP_DB_USER` and `APP_DB_PASSWORD`; Power BI uses
the read-only role. The database initialises roles only on an empty data
directory. With an existing installation, check [the init guide](../init/README.md)
before changing credentials.

## Build models from the current raw batch

```bash
set -a
source .env
set +a

.venv/bin/python -m dbt.cli.main build \
  --project-dir torgstat_dbt \
  --profiles-dir torgstat_dbt
```

`dbt build` follows model dependencies, loads the country seed and applies
tests. For connection diagnosis use the same arguments with `dbt debug`.
To run only the existing tests against already built relations, use
`dbt test` with the same arguments. After a green build, refresh Power BI.

## Replace the local synthetic batch

```bash
./scripts/run_local_pipeline.sh
```

This command generates data, downloads FX and replaces the raw tables. It
checks source freshness, builds dbt, runs the SQL audit and validates PBIP.
Pass `--skip-fx` to reuse an existing `data/fx_rates.csv` with known provenance.
For a routine report reopen, the existing batch is sufficient.

## Open the report on Windows

From the project folder in PowerShell, close Power BI Desktop before pulling.
Check the current branch and local edits before continuing.

```powershell
git status --short --branch
git pull --ff-only
$macHostName = "YOUR_MAC_LOCAL_HOSTNAME.local"
Test-NetConnection $macHostName -Port 5433
```

Use the warehouse host's DNS name if it differs from the example. When
`TcpTestSucceeded` is `True`, open the project:

```powershell
Start-Process ".\report\power_bi\TorgstatAnalytics.pbip"
```

Set `Server` to the warehouse host and port (e.g.
`YOUR_MAC_LOCAL_HOSTNAME.local:5433`), `Database` to `torgdb` or your configured
name, and enter `READONLY_USER` and `READONLY_PASSWORD` locally. Apply changes
and refresh. Use `localhost:5433` when Power BI and PostgreSQL share the same
host. Check connections and refresh in the order in the
[Power BI guide](../report/power_bi/README.md).

## Review report changes before committing

Run the checks from the root on a machine with Python. On Windows, substitute
`python` for `.venv/bin/python`.

```bash
.venv/bin/python -m unittest discover -s tests -p "test_validate_power_bi_project.py"
.venv/bin/python scripts/validate_power_bi_project.py
git status --short --branch
git diff --check
git diff -- report/power_bi
```

Keep personal hostnames, passwords and cache files local. Review
`expressions.tmdl` explicitly before staging. See the [Git cheat sheet](git_cheatsheet.md)
for commit and handoff commands.
