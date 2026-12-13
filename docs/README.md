# Movu Ignition documentation

| Document | Purpose |
| --- | --- |
| [Current architecture](./architecture.md) | Implemented runtime, tag, HTTP, PLC, and test architecture |
| [PLC and OPC setup](./plc-opc-setup.md) | L5X import, controller wiring, Logix driver, UDT import, and commissioning |

The architecture document describes the state of this repository. The PLC setup
guide describes how to connect that implementation to the controller package
from the Movu handoff.

The architecture guide includes the production PLC-to-Ignition event model:
timer and tag-change responsibilities, mission step levels, request-record
lifecycle, per-route triggers, priority arbitration, and PLC liveness.
