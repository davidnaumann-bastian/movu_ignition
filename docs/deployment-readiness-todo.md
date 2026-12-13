# Movu deployment-readiness TODO

This checklist tracks the work required to move the repository from its
documented bench/mock implementation to a production-ready deployment.

An item is checked only when the current repository contains concrete
implementation or configuration evidence. Checked foundation items may still
need production configuration, load testing, or site evidence. Items marked
**release gate** must remain unchecked until acceptance evidence is recorded.

## Completed foundation

- [x] Implement the transport client and preserve HTTP status, raw text, decoded
  data, and decode failures.
- [x] Implement client methods and payloads for all lift API routes.
- [x] Implement PLC/tag mapping for status, health, mission grants, checkpoints,
  manual moves, and position routes.
- [x] Preserve mission IDs as 64-bit text at the Ignition/PLC boundary.
- [x] Create separate memory-backed and OPC-backed UDT definitions and exports.
- [x] Create channel, mission, position, and request instances for the bench
  topology.
- [x] Create a basic `Movu_Request` schema and requester instances for pickup,
  delivery, validation, movement, result, status, health, and load-moved.
- [x] Configure one Dedicated, Fixed Delay channel worker at 100 ms.
- [x] Serialize worker execution so at most one HTTP call runs from that worker
  at a time.
- [x] Configure status, health, and pickup poll timers.
- [x] Configure tag-change request raisers for lift movement, mission result,
  and load-moved.
- [x] Raise mission validation after successful bench pickup/delivery work.
- [x] Publish successful health responses to channel and PLC output state.
- [x] Publish successful position `disabled` responses and packed position
  disable bits.
- [x] Add unit-test coverage for route payloads, PLC mapping, enum conversion,
  and output ownership.
- [x] Add Mockoon and gateway integration test paths for the implemented route
  adapters.
- [x] Vendor the PLC import package, example programs, and SHA-256 manifest.
- [x] Document the PLC/OPC boundary, data ownership, request catalog, trigger
  model, and known implementation gaps.

## 1. Request queue and worker

- [ ] Finalize the `Movu_Request` schema: body, prepared, generation, attempt,
  result class, duration, `NotBefore`, cancel, area/position indexes, and
  diagnostic fields.
- [ ] Enforce one writer per request field: requester-owned call data and
  worker-owned in-flight, result, and retry data.
- [ ] Require `Prepared` before `Req`; reject unprepared requests.
- [ ] Add generation/attempt protection for replacement requests and late
  results.
- [ ] Implement deterministic round-robin within equal priority in addition to
  the current lowest-priority-number selection.
- [ ] Implement a shared result-classification table; do not classify on body
  text.
- [ ] Implement retry/exponential backoff for eligible classes without sleeping,
  using persisted `NotBefore`, doubling, and cap.
- [ ] Implement poll coalescing/cancellation without an unbounded queue.
- [ ] Split requester result acknowledgement from worker record cleanup.
- [ ] Add generation-safe cancellation and watchdog timeout handling.
- [ ] **Release gate:** unit-test classification, priority, retry, cancellation,
  late result, malformed response, transport failure, and restart behavior.

## 2. Mission and checkpoint orchestration

- [ ] Implement the pickup leg state machine from grant through mission release.
- [ ] Implement the delivery leg and pickup-to-delivery hand-over, including
  barcode/pallet identity checks and owner transitions.
- [ ] Reconcile all PLC step request/failure/error members as held levels, not
  only rising events.
- [ ] Read and report `Validated_Req`, `Validated_Failure`, and
  `Validated_Error` coherently.
- [ ] Aggregate `LoadReceived`, `LoadSent`, and `MissionDone` and report the
  first failure in contract order.
- [ ] Implement move timeout, load timeout, and the no-timeout mission-done
  wait.
- [ ] Enter `Phase=4`/`WaitingForOperator` and implement
  `OperatorResume`/`OperatorAbort`.
- [ ] Decode and validate mission destination, handling type, mission ID, and
  position identity before PLC command publication.
- [ ] Publish `MissionReady`, mission fields, decoded destination, and `Phase`
  in a documented, atomic write order.
- [ ] **Release gate:** prove pickup/delivery happy paths and all failure,
  timeout, refusal, resume, abort, and restart-in-flight scenarios.

## 3. Position and direction state

- [ ] Implement position poll scheduling, occupied/empty intervals, persistence,
  and load clamping.
- [ ] Add complete lift, non-lift, and zone position dispatch and output paths.
- [ ] Implement stale-data gating after restart, link loss, zone heartbeat loss,
  and empty replies.
- [ ] Aggregate position mismatch, disabled, barcode, direction, and fault state.
- [ ] Implement one direction sender per area and its
  `position-state-changed` retry/wait/refusal behavior.
- [ ] Implement `MOV_SendReq`/`MOV_SendDone` requester acknowledgement and
  result/HTTP encoding.
- [ ] Implement the complete `MOV_State` sequence through hold, drain, group
  wait, flip, done, fault, and abort/restore.
- [ ] Wire conveyor clear, AOR hold/release, `MOV_To_CNV`, and required
  acknowledgement branches.
- [ ] Implement initialization, communication-return, disable-source,
  zone-reset, and restore sends.
- [ ] Implement zone `ResetSeq` comparison and exactly-once `ResetAck`
  ownership.
- [ ] **Release gate:** FAT all direction, cancellation, Hold, refusal,
  communication-loss, reset, and restore paths.

## 4. Load-move and pallet records

- [ ] Implement the manual-move prompt state machine using current/last-sent
  barcode and position plus `AutoMode`.
- [ ] Hold `LoadMoved_Req` until Done/Failure and handle decline without HTTP.
- [ ] Publish `LoadMoved_Done`, `LoadMoved_Failure`, and `LoadMoved_Error` in
  contract order.
- [ ] Resolve `LoadMoved_PalletRef` to the correct controller and pallet slot.
- [ ] Write per-pallet call records and update last-sent data only after success.
- [ ] Verify pallet-record transfer size and the zone AOI copy path.
- [ ] **Release gate:** test local/remote references, duplicate requests,
  decline, failure, refusal, and restart.

## 5. Health, alarms, and observability

- [ ] Implement full `CommOK`/severity aggregation across outstanding and
  retried requests.
- [ ] Publish `ServiceHealthy` to all required lift and non-lift outputs.
- [ ] Implement independent `IntegrationHeartbeat` writers.
- [ ] Implement zone heartbeat writers and timeout/change detection.
- [ ] Add an event catalog, posting helper, log-level gate, and bounded journal.
- [ ] Add held alarms with flood control and recovery clearing.
- [ ] Journal request results, transitions, retries, stale events, operator
  actions, and restart reconciliation.
- [ ] Add request, latency, retry, queue-age, stale-data, poll-rate, and health
  metrics.
- [ ] Define alert ownership and escalation paths.
- [ ] **Release gate:** demonstrate alarm suppression/recovery and sufficient
  diagnostic retention.

## 6. Startup, recovery, redundancy, and configuration

- [ ] Move endpoint, identifiers, topology, positions, priorities, timers,
  retries, watchdogs, and credentials into validated configuration.
- [ ] Fail closed with visible diagnostics on invalid startup configuration.
- [ ] Define gateway ownership, redundancy lease/fencing, and output handoff.
- [ ] Reconcile held PLC levels after startup, reload, redeploy, and failover.
- [ ] Prevent duplicate non-idempotent calls after restart/redundancy.
- [ ] Persist or reconstruct missions, generations, retries, stale state, poll
  due times, and direction state.
- [ ] Handle clock steps for retry and scheduler times.
- [ ] Define bad-quality policy and protect the last valid PLC state.
- [ ] **Release gate:** execute cold start, reload, failover, network loss,
  service outage, and partial bad-quality tests.

## 7. PLC, OPC, and site commissioning

- [ ] Import the approved package into the site controller and preserve the
  site's existing `UDT_PalletTrack_DATA`.
- [ ] Resolve every Studio error/warning and commission the required zone AOI.
- [ ] Commission every PLC/Ignition member under the one-writer contract.
- [ ] Verify controller strings and packed `BOOL[32]` behavior on the installed
  Logix driver.
- [ ] Measure OPC latency and prove PLC pulse widths cannot be missed.
- [ ] Validate position names, levels, slot indexes, sides, directions, and
  lift/non-lift/zone ownership.
- [ ] Confirm site-specific modes, permissives, timeouts, and barcode sources.
- [ ] Tune worker, health, heartbeat, grant-poll, position-poll, and PLC timers
  from measured load.
- [ ] Remove development IPs, mock URLs, credentials, and bench-only artifacts
  from the production project.
- [ ] **Release gate:** complete an OPC signal matrix and signed one-writer
  ownership review.

## 8. Security and operations

- [ ] Confirm the production endpoint, TLS, certificates, authentication,
  proxy/firewall policy, and secret storage.
- [ ] Rotate development credentials and remove secrets from exports, logs,
  source control, and container files.
- [ ] Apply least-privilege identities for PLC, HTTP, database, and gateway use.
- [ ] Define backup, restore, deployment, rollback, and recovery procedures.
- [ ] Establish retention, alarm routing, patching, and gateway monitoring.
- [ ] Pin production versions and record a reproducible deployment manifest.
- [ ] **Release gate:** site-owner review of security, restore, rollback, and
  dependencies.

## 9. Verification and cutover

- [ ] Expand unit tests around orchestration modules, not only route mapping.
- [ ] Add service scenarios for 2xx, 4xx, 422, 5xx, timeout, invalid URL,
  redirect, malformed JSON, missing fields, and stale replies.
- [ ] Add gateway integration tests for all eleven routes, PLC ownership,
  request generation, priority, and retry.
- [ ] Build a route-by-route PLC FAT matrix tied to the architecture request
  catalog.
- [ ] Run target-scale load and soak tests for all channels, lifts, positions,
  zones, and poll rates.
- [ ] Test Mission IDs above JavaScript's safe integer range and PLC text limits
  end to end.
- [ ] Record expected-versus-actual FAT, SAT, failover, and recovery evidence.
- [ ] Document operator messages, resume/abort, and troubleshooting.
- [ ] Define rollback criteria, stop-the-line triggers, and support ownership.
- [ ] **Release gate:** close all severity-1/2 defects, complete mandatory
  evidence, and obtain site-owner sign-off.

Production readiness is achieved only when every applicable release gate has
recorded evidence and the deployed topology matches the architecture.
`compose.yaml` and Mockoon remain development/test tooling, not production
acceptance targets.

## Evidence for checked foundation items

| Area | Repository evidence |
| --- | --- |
| HTTP and route clients | `ignition/projects/PandG/ignition/script-python/movu/http_udt_client/code.py`, `movu_lift_client/code.py` |
| PLC/tag adapter | `ignition/projects/PandG/ignition/script-python/movu/movu_lift_opc_service/code.py` |
| Basic request UDT and instances | `udts/movu_udt.json`, `udts/movu_instances.json` |
| Worker and bench timers | `ignition/projects/PandG/ignition/script-python/movu/worker/code.py`, `ignition/projects/PandG/ignition/timer/` |
| Bench tag-change raisers | `ignition/projects/PandG/ignition/tag-change/` |
| Unit/integration tests | `ignition/projects/PandG/ignition/script-python/movu/tests/` |
| PLC package | `plc-package/`, especially `IMPORT_README.md` and `MANIFEST.json` |
| Architecture basis | [architecture.md](./architecture.md) |
