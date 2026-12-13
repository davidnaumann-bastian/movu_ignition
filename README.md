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
| `pandg-mockoon` | Movu equipment and lift mock APIs | `http://localhost:3001` (equipment), `http://localhost:3006` (lift) |

Sign in to the Gateway with `IGNITION_USERNAME` and `IGNITION_PASSWORD` from `.env`. SQL clients on the host connect using `localhost`, port `2433`, and the `sa` login with `MSSQL_SA_PASSWORD`. Containers on the Compose network can reach SQL Server at `pandg-sql:1433` and the lift mock at `http://pandg-mockoon:3006`.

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

The tests use Ignition's scripting environment. Unit tests use fakes and do not call HTTP or read gateway tags. Integration tests use the gateway tags, real HTTP client, and Mockoon.

1. Start the Docker stack and wait for the Ignition Gateway to finish starting.
2. In the Designer Tag Browser, import [udts/movu_udt.json](./udts/movu_udt.json) at the root of the default tag provider to populate the `_types_/Movu` UDT definitions. Then import [udts/movu_instances.json](./udts/movu_instances.json) at the same root to create the `Channel1`/`Inbound` test instances. The source exports must be imported in that order. Their PLC inputs are memory tags for simulation; in a live deployment, repoint `LiftIN`, `NonLiftIN`, and zone input members to the configured OPC item paths.
3. Open [http://localhost:2000](http://localhost:2000), launch the Ignition Designer, and open the `PandG` project.
4. In the Designer, open **Tools > Script Console**.
5. Run:

```python
def main():
    movu.tests.run_tests.run_all_tests()

main()
```

Run only one test category when needed:

```python
def main():
    movu.tests.run_tests.run_unit_tests()
    # movu.tests.run_tests.run_integration_tests()

main()
```

`run_all_tests()` runs both categories; `main()` is an alias for the full suite. Integration tests include an end-to-end happy path using the gateway tags, real HTTP client, and Mockoon. If Mockoon configuration has changed, restart that service before testing:

```powershell
docker compose restart pandg-mockoon
```

If any test fails, the runner raises an `AssertionError`.

## PLC OPC setup

For a real controller connection, import:

1. [udts/movu_opc_udt.json](./udts/movu_opc_udt.json)
2. [udts/movu_opc_instances.json](./udts/movu_opc_instances.json)

The OPC exports are parameterized by the Ignition Logix device and controller
tag names. Follow [the PLC and OPC setup guide](./docs/plc-opc-setup.md) to
import the handoff `.L5X` files, create controller-scope tags, wire the
one-writer contract, and commission the connection. The guide also documents
the Logix custom-string and packed `BOOL[32]` driver caveats.