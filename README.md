# Movu Ignition

## Start the stack with Docker

### Prerequisites

- Docker Desktop with Linux containers enabled
- Docker Compose v2 (`docker compose`)

### Configure credentials

The Compose stack reads three values from a `.env` file in the repository root. Create the file if it does not already exist, and set your own credentials:

```dotenv
IGNITION_USERNAME=your_ignition_username
IGNITION_PASSWORD=your_ignition_password
MSSQL_SA_PASSWORD=your_strong_sql_server_password
```

Use a SQL Server SA password that meets SQL Server's password complexity requirements. The credentials in `.env` are for this development setup and may be committed; replace them with deployment-specific credentials before deployment.

### Start all services

From the repository root, run:

```powershell
docker compose up -d
```

This starts:

| Service | Purpose | Host address |
| --- | --- | --- |
| `pandg-ignition` | Ignition Gateway | [http://localhost:2000](http://localhost:2000) (HTTP), [https://localhost:2001](https://localhost:2001) (HTTPS) |
| `pandg-sql` | SQL Server 2022 Express | `localhost,2433` |
| `pandg-mockoon` | Movu lift and equipment mock APIs | `http://localhost:3001` (lift), `http://localhost:3006` (equipment) |

Sign in to the Gateway with `IGNITION_USERNAME` and `IGNITION_PASSWORD` from `.env`. SQL clients on the host connect using `localhost`, port `2433`, and the `sa` login with `MSSQL_SA_PASSWORD`. Containers on the Compose network can reach SQL Server at `pandg-sql:1433`.

Check service status and follow logs:

```powershell
docker compose ps
docker compose logs -f
```

To follow one service's logs, replace `SERVICE` with `pandg-ignition`, `pandg-sql`, or `pandg-mockoon`:

```powershell
docker compose logs -f SERVICE
```

The first startup may take a few minutes while Docker downloads the images and the services initialize.

### Stop the stack

Stop and remove the containers while preserving the SQL Server data volume:

```powershell
docker compose down
```

Start it again with `docker compose up -d`. To also delete the persisted SQL Server database, use `docker compose down -v`; this permanently removes that data.

## Testing

The unit tests use Ignition's scripting environment, so run them from the Ignition Designer rather than a local Python interpreter.

1. Start the Docker stack and wait for the Ignition Gateway to finish starting.
2. Open [http://localhost:2000](http://localhost:2000), launch the Ignition Designer, and open the `PandG` project.
3. In the Designer, open **Tools > Script Console**.
4. Run:

```python
def main():
    movu.tests.run_tests.main()

main()
```

The test runner reports the test results in the Script Console. If any test fails, it raises an `AssertionError`.