# Current Movu Ignition architecture

## Summary

This repository currently implements the Movu boundary as an Ignition
project-library adapter:

```mermaid
flowchart LR
    PLC["Allen-Bradley PLC"]
    LOGIX["Ignition Logix OPC device"]
    TAGS["Default tag provider"]
    OPC["MovuLiftOpcService"]
    API["MovuLiftClient"]
    HTTP["HttpUDTClient"]
    MOVU["Movu lift service"]
    MOCK["Mockoon lift mock"]

    PLC <--> LOGIX
    LOGIX <--> TAGS
    TAGS <--> OPC
    OPC --> API
    API --> HTTP
    HTTP --> MOVU
    HTTP -. test .-> MOCK
```

The PLC owns machine inputs and request/handshake signals. Ignition reads those
signals, maps them into route request bodies, sends HTTP calls, and writes
accepted responses to Ignition-owned state or PLC output tags.

The current code does not yet implement the complete request queue, worker,
retry/backoff, event journal, stale-data gate, or mission-leg state machines
described by the Movu handoff. Those remain planned orchestration above the
route adapter.

## Runtime components

### HttpUDTClient

`movu/http_udt_client/code.py` is the transport layer.

Responsibilities:

- Construct the full URL from a base URL and route path.
- Create the Ignition `system.net.httpClient`.
- Disable redirects.
- Send JSON string or dictionary bodies.
- Decode successful or error response JSON.
- Preserve response status, raw text, and decode failures in `Response`.
- Reject unsupported HTTP methods.

It does not know Movu routes or PLC tags.

### MovuLiftClient

`movu/movu_lift_client/code.py` is the HTTP route contract.

Responsibilities:

- Prefix routes with `/movu-api/lift/v1`.
- Build the request body for every lift API route.
- Apply the configured lift identifier.
- Build checkpoint requests with `Success` or `Failure` semantics.
- Omit optional route fields where the service contract requires it.

Implemented routes:

- `GET health`
- `POST lift-pickup`
- `POST lift-delivery`
- `POST mission-validation`
- `POST lift-moved`
- `POST mission-result`
- `POST lift-status-update`
- `POST lift-load-moved`
- `POST lift-state-changed`
- `POST position-status`
- `POST position-state-changed`

It does not read Ignition tags and therefore can be used independently in unit
tests or by future worker code.

### MovuLiftOpcService

`movu/movu_lift_opc_service/code.py` is the tag-to-API adapter.

Responsibilities:

- Build qualified Ignition tag paths.
- Read PLC/input and internal state tags using `system.tag.readBlocking`.
- Reject any read with Bad quality.
- Convert PLC enum values to service strings.
- Preserve mission IDs as 64-bit text where they cross the PLC boundary.
- Convert service missions into internal `Mission` state.
- Convert PLC checkpoint failures into `Failure` request bodies.
- Populate `LiftOUT` refusal, service-health, and position-disable members.
- Validate write quality and raise on a failed write.

This service does not call the HTTP API through timers or queues. A caller must
invoke the route method at the appropriate point in the mission sequence.

### IntegrationLayer

`movu/integration_layer/code.py` is currently a thin facade over
`MovuLiftOpcService`. It exposes only the initial pickup/move/result flow and
is a placeholder for future orchestration. It should not be treated as a
complete mission sequencer.

## Tag architecture

There are two UDT sets by design.

### Memory-backed test UDTs

```text
_types_/Movu
Movu/Channel1/State
Movu/Inbound/LiftIN
Movu/Inbound/LiftOUT
Movu/Inbound/NonLiftIN
Movu/Inbound/NonLiftOUT
Movu/Inbound/Mission
Movu/Inbound/Pos/2
```

Files:

- `udts/movu_udt.json`
- `udts/movu_instances.json`

These tags allow gateway integration tests without a PLC. Their PLC-input
members are writable memory tags for test setup.

### OPC-backed production UDTs

```text
_types_/MovuOpc
MovuOpc/Inbound/LiftIN
MovuOpc/Inbound/LiftOUT
MovuOpc/Inbound/NonLiftIN
MovuOpc/Inbound/NonLiftOUT
MovuOpc/Inbound/Zone/Conv01
```

Files:

- `udts/movu_opc_udt.json`
- `udts/movu_opc_instances.json`

Each OPC UDT is parameterized by:

| Parameter | Purpose |
| --- | --- |
| `Device` | Name of the Ignition Logix driver device |
| `TagName` | Controller-scope PLC tag |
| `MemberSeparator` | `.` for the active Logix connection |

The OPC definitions map directly to the handoff L5X interface tags:

- `Movu_LiftIN`
- `Movu_LiftOUT`
- `Movu_NonLiftIN`
- `Movu_NonLiftOUT`
- `<zone>_MovuIO`

The authoritative PLC files are vendored under
[`plc-package`](../plc-package/). `MANIFEST.json` provides SHA-256 hashes for
the original import package.

PLC string types and packed `BOOL[32]` arrays require driver-specific
commissioning, documented in [PLC and OPC setup](./plc-opc-setup.md).

## Data ownership

The boundary relies on one writer per signal.

| Data | PLC | Ignition |
| --- | ---: | ---: |
| `Movu_LiftIN` | Writes | Reads |
| `Movu_LiftOUT` | Reads | Writes |
| `Movu_NonLiftIN` | Writes | Reads |
| `Movu_NonLiftOUT` | Reads | Writes |
| `<zone>_MovuIO.CNV` | Zone AOI writes | Reads |
| `<zone>_MovuIO.MOV` | Reads | Writes |
| Position `HMI_`, `CNV_`, `AOR_` members | Source-specific owner writes | Reads |
| Position `MOV_` members | Reads | Writes |
| Internal `Mission` and position state | Does not see | Owns |

PLC step requests are held levels. Ignition acknowledges by changing
`LiftOUT.Phase`; it must not clear `LiftIN` request bits.

## Request flow

A route call follows this sequence:

```mermaid
sequenceDiagram
    participant Caller as Ignition caller
    participant Adapter as MovuLiftOpcService
    participant Tags as Ignition tags
    participant Client as MovuLiftClient
    participant Service as Movu service

    Caller->>Adapter: invoke route method
    Adapter->>Tags: readBlocking PLC/input members
    Tags-->>Adapter: values plus quality
    Adapter->>Client: mapped Python arguments
    Client->>Service: HTTP request
    Service-->>Client: status and JSON/text
    Client-->>Adapter: Response
    Adapter->>Tags: writeBlocking internal/output members
    Adapter-->>Caller: Response
```

Typical route-specific behavior:

- Pickup stores a returned mission in internal `Mission` state.
- Delivery reads `LiftIN/LoadBarcode` before making the request.
- Checkpoints read mission context and machine failure members.
- Health publishes `ServiceHealthy` to channel and lift output state.
- Position status writes the service disable result to output and position
  state.
- A 422 grant refusal maps `Fault` to 1 and `Hold` to 2 in `LastReason`.

## Production trigger and event model

Production does not call the service directly from a PLC tag event. The PLC
changes tags across OPC; Ignition records work; one channel worker performs the
HTTP call.

```mermaid
flowchart TD
    PLC["PLC machine program"]
    OPC["OPC/Logix tags in Ignition"]
    EVT["Gateway tag-change scripts<br/>record only"]
    TIMER["Leg/status/poll timer scripts"]
    REQ["Movu_Request memory records"]
    WORKER["One Dedicated, Fixed Delay<br/>worker per channel"]
    HTTP["system.net.httpClient"]
    SERVICE["Movu service"]

    PLC -->|"write LiftIN, CNV, PosDir source"| OPC
    OPC -->|"edge/initialChange"| EVT
    EVT -->|"request-seen mark"| REQ
    TIMER -->|"prepare and set Req last"| REQ
    REQ -->|"pick one eligible record"| WORKER
    WORKER --> HTTP
    HTTP --> SERVICE
    SERVICE --> HTTP
    WORKER -->|"result and channel state"| REQ
    REQ -->|"route handler on next timer run"| TIMER
    TIMER -->|"Phase, mission, output data"| OPC
    OPC -->|"Ignition-owned LiftOUT/MOV output"| PLC
```

### Two handshakes, two trigger domains

There are two handshakes, and only one crosses the PLC boundary.

| Handshake | Parties | Trigger mechanism | Crosses PLC boundary? |
| --- | --- | --- | --- |
| Step handshake | PLC and Ignition mission leg | PLC holds a request/failure/error; Ignition acknowledges by changing `LiftOUT/Phase` | Yes |
| Request handshake | Ignition requester record and channel worker | Requester sets call fields and `Req`; worker selects, sends, and publishes Done/Error | No |

This means a PLC request does not become an HTTP request on the same event
thread. The PLC updates an OPC tag; a gateway tag-change script may record that
the level was seen, and a timer-driven leg reads the held level and raises a
request record. The worker later sends it.

### PLC step handshake semantics

Mission step tags are level-sensitive:

1. The leg writes its command to `LiftOUT`: `MissionReady`, mission data, and
   `Phase` 1, 2, or 3.
2. The PLC performs the step.
3. The PLC raises and holds the applicable `_Req` bit. On failure it also holds
   `_Failure` and `_Error`.
4. Ignition reports the held result to the service.
5. Only after the service report completes does Ignition change `Phase`.
6. The PLC sees the `Phase` change and drops its own request bits.

Ignition never clears a PLC-owned request bit. A gateway restart or project
save must reread held levels: an `initialChange` event is not proof of a new
physical request.

The machine-side acknowledgement is the phase change, not a separate
acknowledge bit. In an error state, `Phase` becomes 4 and
`WaitingForOperator` becomes 1. The PLC drops its step answer while in phase 4.
After the configured operator resume flow, Ignition repeats or recommands the
failed work according to the route contract.

### Trigger scripts versus timer scripts

The design uses both, but with strict responsibilities.

| Script type | Allowed work | Forbidden work |
| --- | --- | --- |
| Gateway tag-change script | Record an edge/held-level observation, restart-sensitive marker, or pending trigger | HTTP, polling, blocking, retries, long tag writes |
| Mission/status/poll timer | Read a coherent gate, update internal state, prepare a request record, consume a worker result | Calling the service directly |
| Channel worker timer | Pick one request, call HTTP once, classify, publish result/backoff | Owning mission logic or writing PLC request tags |
| Startup/tag state script | Initialize/reload marks, mark stale state, validate configuration | Sending normal route requests synchronously |

The planned worker is one gateway timer script per channel:

- Dedicated thread
- Fixed Delay
- At most one HTTP request per execution
- One HTTP client reused per channel
- Suggested starting period for tuning: 100 ms delay, measured under load

Short trigger scripts are deliberately separated from the worker because
Ignition tag-event capacity is finite and HTTP calls would block those event
threads.

### Production route triggers

| Route | Trigger source | Ignition behavior |
| --- | --- | --- |
| `lift-pickup` | Pickup leg timer | Polls while the start grant holds; one request per configured grant interval |
| `lift-delivery` | Delivery leg timer | Polls while a known load is on the lift and the delivery grant holds |
| `mission-validation` | Owning leg timer | Raised once after a mission is received and the structural/runtime checks have run |
| `lift-moved` | PLC `LiftIN/MovedToPosition_Req` or move timeout | A tag-change script records the level; the leg timer produces the priority-1 request |
| `mission-result` | PLC load answer plus `LiftIN/MissionDone_Req` | Tag-change scripts record levels; the leg timer waits for mission-done and reports the first failure |
| `lift-status-update` | Status timer | Timer-only heartbeat; no PLC permissive or tag-change trigger |
| `health` | Status timer | Timer-only service health call |
| `position-status` | Poll scheduler timer | Marks a position `Due`; the worker builds the current request body at send time |
| `position-state-changed` | Direction sender timer | Responds to start, `CommOK` return, disable-source change, zone reset, restore, or requester `MOV_SendReq` |
| `lift-load-moved` | Operator-driven `LoadMoved_Req` edge | A tag-change script records `AutoMode`/`LoadMoved_Decline` edges; the requester timer sends on a held `LoadMoved_Req` |
| `lift-state-changed` | None | Not sent |

The route priority for one channel is:

1. Mission checkpoints, direction requests, and manual-move request
2. Lift heartbeat
3. Service health
4. Pickup/delivery grant polls
5. Position-status polls

Equal-priority requests use round-robin. One requester record can hold at most
one outstanding request, so heartbeat, health, and polling events coalesce
instead of creating an unbounded queue.

### Request record lifecycle

Each requester owns a memory `Movu_Request` record. Its lifecycle is:

1. Timer/requester reads its gate and builds `Method`, `Resource`, `Body`,
   `Priority`, `AreaIdx`, and `PositionIdx`.
2. Requester writes `Prepared`, then writes `Req` last. This prevents the worker
   from seeing an old body with a new request.
3. Worker sees `Req`, changes the state to Requested/InFlight, and writes a
   generation/attempt marker.
4. Worker sends one request and classifies the outcome.
5. Retriable non-poll calls remain in backoff with a `NotBefore` time. The worker
   never sleeps.
6. Completed records contain HTTP status, class, reply, and duration.
7. The requester consumes the result and clears `Req`, `Cancel`, and `Prepared`.
8. The worker returns the record to Idle on its next run.

Requester code owns the request fields. Worker code owns in-flight, result, and
retry fields. No member may be written by both sides.

### PLC inputs that are events

Not every PLC boolean should be treated as an edge.

| PLC signal class | Production handling |
| --- | --- |
| Step request/failure/error | Held level; reread by the leg timer |
| `OperatorResume`, `OperatorAbort` | Pulses; tag-group rate must be fast enough that they are observed |
| `AutoMode` | Current value for grants; rising edge also participates in the manual-move prompt |
| `LoadMoved_Req` | Rising edge to start; remains held until Done/Failure |
| `LoadMoved_Decline` | Rising edge; clear prompt without a send |
| `Zone/CNV/ResetSeq` | Counter change; compare with the last-seen/reset acknowledgement value |
| Position disable sources and `MOV_SendReq` | Compare held levels in the direction sender timer |
| `IntegrationHeartbeat` | Ignition toggles a level; the PLC judges a change within its timeout |
| Zone `MOV/Heartbeat` | Ignition writes a changing counter, not a one-scan pulse |

Operator pulse width and the latency from PLC-to-gateway tag update are
commissioning measurements. A pulse shorter than the OPC subscription period
can be missed.

### Timing and liveness

The handoff defaults are configuration values, not service requirements:

| Item | Handoff default |
| --- | ---: |
| Lift heartbeat | 500 ms |
| Service health | 2000 ms |
| Grant poll after refusal | 1000 ms |
| Position poll, occupied | 1000 ms |
| Position poll, empty | 5000 ms |
| Move timeout | 10000 ms |
| Load timeout | 10000 ms |
| Mission-done wait | No timeout |
| Call watchdog | 15000 ms |
| Retry start/doubling/cap | 1000 ms / 2x / 30000 ms |

Zone validity is based on the changing `MOV/Heartbeat`, with `MOV.TimeoutMs`
defaulting to 3000 ms and a documented minimum of 1000 ms. The worker and
heartbeat timer rates must be measured over the actual OPC link.

### Current implementation gap

The repository currently implements the route payload client, tag adapter, and
directly callable route methods. It now also contains an initial gateway event
layer for the bench/mock topology:

- `Movu_Request` instances exist below `Movu/Channel1/Requests`.
- `MovuChannelWorker` is one Dedicated, Fixed Delay timer at 100 ms.
- `MovuStatusSequence`, `MovuHealthSequence`, and `MovuPickupPoll` raise
  requests on their configured intervals.
- `MovuLiftMoved`, `MovuMissionResult`, and `MovuLoadMoved` are short gateway
  tag-change request raisers.
- Successful pickup/delivery work raises the mission-validation request.

These events are configured by the PandG project resources under
`ignition/timer` and `ignition/tag-change`. After a file-based project change,
the project must be scanned or saved before the events are active.

This initial layer is intentionally smaller than the full handoff design. It
does not yet implement:

- Full delivery hand-over and mission-leg state machines.
- Retry/backoff and `NotBefore` persistence.
- Poll scheduling for positions.
- `CommOK`/severity aggregation.
- Direction-change and stale-data state machines.
- Event journaling, alarms, and restart reconciliation.
- Integration-liveness and zone-heartbeat writer timers.

The worker currently records a completed request and clears `Req`; a full
production implementation should split requester-result acknowledgement from
worker state exactly as described in the request record lifecycle above.

## Deployment topology

`compose.yaml` provides development infrastructure:

| Service | Purpose |
| --- | --- |
| `pandg-ignition` | Ignition 8.3 gateway and PandG project |
| `pandg-sql` | Development SQL Server |
| `pandg-mockoon` | Deterministic equipment and lift APIs |

The Mockoon lift API listens on port 3006. Ignition reaches it by Docker DNS as
`http://pandg-mockoon:3006`; the host can use `http://localhost:3006`.

The development gateway contains a `MovuPLC` Allen-Bradley Logix device
connected to `10.39.60.78`. The simulator CSV remains an optional stand-in,
but is not the active connection.

The site controller exposes `PalletTrack` directly as a controller-scoped
`UDT_PalletTrack_DATA` record. The OPC UDT therefore maps `PalletTrack.Movu.*`;
it does not add `DATA[k]` in front of the member.

When the service is configured with both UDT sets, `MovuLiftOpcService` uses:

```python
MovuLiftOpcService(
    client,
    area='Inbound',
    channel='Channel1',
    tag_root='Movu',
    plc_tag_root='MovuOpc'
)
```

`tag_root` holds internal Ignition state such as `Mission`, `State`, and
`Pos/<k>`. `plc_tag_root` holds the PLC boundary (`LiftIN`, `LiftOUT`,
`NonLiftIN`, `NonLiftOUT`, and zone I/O). Packed `BOOL[32]` outputs are
automatically read-modified-written when the roots differ.

This is a development topology. A production deployment adds the configured
Movu service URL, an Ignition Logix device, appropriate PLC tag group rates,
credentials, redundancy decisions, and commissioned controller wiring.

## Testing

The test suite is split by dependency boundary.

### Unit tests

Unit tests are pure `unittest` cases with fakes:

- Verify every `MovuLiftClient` request body.
- Verify OPC mapping and enum conversion.
- Verify writes target internal/output tags rather than PLC-owned `LiftIN`.

They do not call HTTP and do not access live Ignition tags.

### Integration tests

Integration tests:

- Use real Ignition tags.
- Use the real HTTP client.
- Call Mockoon.
- Verify deterministic API responses populate the expected gateway tags.

The runner exposes:

```python
movu.tests.run_tests.run_unit_tests()
movu.tests.run_tests.run_integration_tests()
movu.tests.run_tests.run_all_tests()
```

`main()` is an alias for the combined suite.

## Not implemented yet

The following handoff capabilities are not represented by the current runtime
code:

- Per-channel request records and priority arbitration.
- One HTTP request in flight per channel.
- Retry and exponential backoff.
- `CommOK`/severity aggregation.
- Mission leg and handshake state machines.
- Poll scheduling and load clamping.
- Stale-data gating.
- Event posting, alarms, and journal ring.
- Redundancy/reload behavior.
- Zone pallet-record writes and integration heartbeats.

These need orchestration/timer/tag-change layers before the adapter can be
considered a full Movu integration worker.

## Production trigger sources

The event model above is based on the handoff documents:

- `docs/ignition/how-to/routes/index.md`
- `docs/ignition/how-to/build-the-request-queue-and-worker.md`
- `docs/ignition/reference/concept-mapping.md`
- `docs/interface/reference/machine-contract-handshake.md`
- `docs/interface/reference/machine-contract-lift.md`
- `docs/interface/reference/machine-contract-zone.md`

The original handoff documents are used as design references. The PLC package
required for the gateway/PLC mock is now vendored under `plc-package/`, so
controller imports no longer depend on the Downloads directory. Trigger and
queue behavior is documented as PROPOSED/OFFLINE unless a route or contract
page explicitly states stronger evidence; it must be gateway-tested before
production release.

## Change guidance

- Add route payload rules in `MovuLiftClient`.
- Add transport behavior only in `HttpUDTClient`.
- Add tag-to-domain mapping only in `MovuLiftOpcService`.
- Add sequencing, retry, and scheduling above `MovuLiftOpcService`; do not
  put those concerns into the HTTP route client.
- Keep test-memory UDTs separate from production OPC UDTs.
- Preserve the one-writer contract when adding a tag or route.
