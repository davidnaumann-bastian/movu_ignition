# Movu Ignition documentation

| Document | Purpose |
| --- | --- |
| [Current architecture](./architecture.md) | Implemented runtime, tag, HTTP, PLC, and test architecture |
| [Deployment-readiness TODO](./deployment-readiness-todo.md) | Checked implementation baseline, remaining production work, and release gates |
| [PLC and OPC setup](./plc-opc-setup.md) | L5X import, controller wiring, Logix driver, UDT import, and commissioning |

The architecture document describes the state of this repository. The PLC setup
guide describes how to connect that implementation to the controller package
from the Movu handoff.

The architecture guide includes an end-to-end request catalog for every
PLC-to-Movu route and Movu decision, plus the production PLC-to-Ignition event
model: timer and tag-change responsibilities, mission step levels,
request-record lifecycle, per-route triggers, priority arbitration, and PLC
liveness. Its deployment checklist is maintained separately so completed and
outstanding release work can be tracked without duplicating it in the
architecture description.
