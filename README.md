# Movu Ignition

## Documentation

- [Documentation index](./docs/README.md)
- [Current architecture](./docs/architecture.md)
- [Deployment-readiness TODO](./docs/deployment-readiness-todo.md)
- [PLC and OPC setup](./docs/plc-opc-setup.md)

## Start the stack with Docker

## PLC package

The complete Studio 5000 handoff package is vendored in
[plc-package/](./plc-package/). It contains all 19 component L5X files, both
example programs, the original import guide, and a SHA-256 manifest.

Use [the PLC and OPC setup guide](./docs/plc-opc-setup.md) before importing it
into a controller project.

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

## Gateway events

The PandG project includes these initial gateway event resources:

- `MovuChannelWorker`: Dedicated, Fixed Delay timer at 100 ms
- `MovuStatusSequence`: heartbeat request timer at 500 ms
- `MovuHealthSequence`: health request timer at 2000 ms
- `MovuPickupPoll`: pickup grant poll at 1000 ms
- `MovuLiftMoved`: tag-change raiser for `LiftIN/MovedToPosition_Req`
- `MovuMissionResult`: tag-change raiser for `LiftIN/MissionDone_Req`
- `MovuLoadMoved`: tag-change raiser for `LiftIN/LoadMoved_Req`

These events use `Movu/Channel1/Requests` and target the `MovuOpc` simulator
mapping plus Mockoon. They are a bench event layer, not the complete
production mission/retry state machine; see [Current architecture](./docs/architecture.md).

After importing/reimporting the UDT definitions and instances, scan or save the
PandG project once so the timer and tag-change resources start. Reimporting the
definition without the instance file leaves only empty folders and the event
workers have no request records.

## PLC OPC setup

For a real controller connection, import:

1. [udts/movu_opc_udt.json](./udts/movu_opc_udt.json)
2. [udts/movu_opc_instances.json](./udts/movu_opc_instances.json)

The development gateway's `MovuPLC` device uses the Logix driver and connects
to `10.39.60.78`. The controller-scope `PalletTrack.Movu` record is included in
the OPC mapping. Set `MemberSeparator` to `.` for this connection.

[movu_mocks/movu_opc_program.csv](./movu_mocks/movu_opc_program.csv) remains an
optional simulator program for offline testing.

The OPC exports are parameterized by the Ignition Logix device and controller
tag names. Follow [the PLC and OPC setup guide](./docs/plc-opc-setup.md) to
import the handoff `.L5X` files, create controller-scope tags, wire the
one-writer contract, and commission the connection. The guide also documents
the Logix custom-string and packed `BOOL[32]` driver caveats.