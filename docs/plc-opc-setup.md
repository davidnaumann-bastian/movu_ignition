# Movu PLC and Ignition OPC setup

## Purpose

This guide connects a controller imported from the Movu handoff package to the
OPC-backed Ignition UDT definitions:

- `udts/movu_opc_udt.json`
- `udts/movu_opc_instances.json`

These exports are separate from the memory-backed `movu_udt.json` test tags.
Use the memory tags for isolated gateway testing. Use the OPC files for a
controller connection.

## PLC prerequisites

Use the files in the handoff package's `plc-package` directory. The package was
generated for Studio 5000 SoftwareRevision 38.02 and controller revision 38.11.

The primary interface UDTs are:

| Controller tag | PLC data type | Writer |
| --- | --- | --- |
| `Movu_LiftIN` | `UDT_Movu_LiftIN` | PLC |
| `Movu_LiftOUT` | `UDT_Movu_LiftOUT` | Ignition |
| `Movu_NonLiftIN` | `UDT_Movu_NonLiftIN` | PLC |
| `Movu_NonLiftOUT` | `UDT_Movu_NonLiftOUT` | Ignition |
| `<zone>_MovuIO` | `UDT_PalletCnvrZone_Movu` | `CNV`: PLC/AOI; `MOV`: Ignition |

Keep these tags at **controller scope**. The Ignition Logix driver must be able
to browse and subscribe to them by name. Rebinding the interface to the
program-scope `Machine_*` placeholders is not a reliable external interface.

## 1. Import the PLC types

### Existing site project

1. Back up the controller project.
2. Import the 17 `components/UDT_Movu_*.L5X` component files.
3. Choose **Use Existing** for site and vendor types, including
   `UDT_PalletTrack_DATA`.
4. Add `Movu : UDT_Movu_PalletSvc` to the site's existing
   `UDT_PalletTrack_DATA` as the last member. Do not overwrite the site pallet
   data type.
5. Import `components/AOI_PalletCnvrZone_AOI.L5X` revision 3.2.
6. For an existing AOI revision 2.1, 3.0, or 3.1, use the package upgrade
   operation and then wire the new `MovuIO` operand on every existing call.
7. Run Verify Controller.

### New or test PLC project

1. Import the 17 interface UDT components.
2. Import `components/UDT_PalletTrack_DATA.L5X`.
3. Import `components/AOI_PalletCnvrZone_AOI.L5X`.
4. Optionally import `programs/MovuExample_Lift.L5X` and
   `programs/MovuExample_NonLift.L5X`.
5. Schedule the example programs only in a dedicated test project. In a site
   project, copy the wiring rungs into the site's own lift program or leave the
   examples unscheduled.
6. Run Verify Controller.

The smaller UDT files carry their dependencies. If a duplicate package string
or Movu type is offered during import, use **Use Existing** unless the imported
Movu type is known to be an older package revision that must be upgraded.

## 2. Create the controller-scope interface tags

Create or confirm these controller tags:

```text
Movu_LiftIN       : UDT_Movu_LiftIN
Movu_LiftOUT      : UDT_Movu_LiftOUT
Movu_NonLiftIN    : UDT_Movu_NonLiftIN
Movu_NonLiftOUT   : UDT_Movu_NonLiftOUT
Conv01_MovuIO     : UDT_PalletCnvrZone_Movu
```

Create one `<zone>_MovuIO` tag for every enabled lift/non-lift position zone.
Do not share a live zone tag between two AOI calls. Pass each tag to the final
`MovuIO` operand of its `AOI_PalletCnvrZone` call.

Set `External Access` to `Read/Write` on every interface tag. The package
examples already declare this access. `OpcUaAccess` in the exported L5X is not
the setting used by the Ignition Logix driver; OPC access here is over the
EtherNet/IP Logix device connection.

## 3. Wire the one-writer contract

Every shared member has one writer.

### PLC writes

- `Movu_LiftIN`: status, mode, permissives, request/failure bits, error texts,
  barcode, current load identity, and position `PositionStatus`/`Barcode`.
- `Movu_NonLiftIN`: non-lift position status and barcode.
- Each position `PosDir` block: the machine side owns `HMI_`, `CNV_`, and
  `AOR_` values according to each prefix.
- `<zone>_MovuIO.CNV`: the zone AOI writes these members.

The request bits are held levels. The PLC clears them after
`Movu_LiftOUT.Phase` changes; Ignition must not clear PLC-owned request bits.

### Ignition writes

- `Movu_LiftOUT`: mission values, `Phase`, status, health, liveness, refusal
  data, and position-disable bits.
- `Movu_NonLiftOUT`: communication, health, liveness, and packed disable bits.
- The `MOV_` members of `PosDir`.
- `<zone>_MovuIO.MOV`: heartbeat, timeout, reset acknowledgement, fault, and
  pallet record.

Keep `Movu_LiftOUT.IntegrationHeartbeat` as a changing liveness bit. `CommOK`
and `ServiceHealthy` retain status but are not liveness indicators.

## 4. Map the site lift signals

Use the package's `_010_MapLiftIN` logic as the wiring reference:

- `LiftStatus`: 1 Idle, 2 Running, 3 Faulted.
- `EStopPulled`, `AlarmActive`: current status bits.
- `AutoMode`, `ManualMode`, `ReadyForPickup`, `LoadPresent`: start permissives.
- `MovedToPosition_*`, `LoadReceived_*`, `LoadSent_*`, `MissionDone_*`: held
  request/failure pairs. Failure text is at most 128 characters.
- `LoadBarcode`: barcode currently on the lift, up to 64 characters.
- `LoadCurrentPosition`: current position, up to 21 characters.
- `Pos[k].PositionStatus`: 0 None, 1 Empty, 2 Occupied, 3 Faulted, 4 Mismatch.
- `Pos[k].Barcode`: barcode at the slot, up to 64 characters.

Replace each `Machine_*` placeholder with the site's actual lift or conveyor
tag. `Machine_*` placeholders are examples and are not the integration
interface.

## 5. Configure the Ignition Logix device

1. Add an Allen-Bradley Logix driver device in the Gateway.
2. Connect it to the controller IP address.
3. Give the device a stable name, for example `MovuPLC`.
4. Confirm that the OPC browser shows controller tags in this form:

```text
[MovuPLC]Movu_LiftIN
[MovuPLC]Movu_LiftOUT
[MovuPLC]Movu_NonLiftIN
[MovuPLC]Movu_NonLiftOUT
[MovuPLC]Conv01_MovuIO
```

The generated UDT resolves these to OPC item paths such as:

```text
ns=1;s=[MovuPLC]Movu_LiftIN.AutoMode
ns=1;s=[MovuPLC]Movu_LiftOUT.Phase
ns=1;s=[MovuPLC]Conv01_MovuIO.CNV.MovuAlive
```

Browse the exact item paths before using the instance. If the driver displays a
different namespace prefix or controller notation, update the `opcItemPath`
binding in the UDT definition once and then update/recreate its instances.

## 6. Import the OPC UDTs

Perform the imports at the root of the default tag provider:

1. In **UDT Definitions**, import `movu_opc_udt.json`. This creates definitions
   below `_types_/MovuOpc`.
2. On the **Tags** tab, import `movu_opc_instances.json`.
3. Open each UDT instance and set these parameters:

| Parameter | Example | Meaning |
| --- | --- | --- |
| `Device` | `MovuPLC` | Ignition Logix device name |
| `TagName` | `Movu_LiftIN` | Controller-scope PLC tag |

The supplied instance assumes:

```text
Device = MovuPLC
LiftIN TagName = Movu_LiftIN
LiftOUT TagName = Movu_LiftOUT
Zone TagName = Conv01_MovuIO
```

Duplicate the instance per lift/area and change only `Device` and `TagName`.

## 7. Driver-specific caveats

### BOOL arrays

The Logix driver presents `BOOL[32]` arrays as packed 32-bit values. The OPC
file therefore exposes:

- `LiftOUT.Pos_Disabled` as `Int4`
- `LiftOUT.Pos_AutoOK` as `Int4`
- `NonLiftOUT.Disabled` as `Int4`

The integration layer must perform read/modify/write operations on the
applicable bit. Never overwrite the entire packed value without reading and
preserving the other 31 bits.

### PLC strings

The package uses custom Logix string UDTs such as `STR0064`, each containing
`LEN` and `DATA`. The handoff does not guarantee that the Logix driver exposes
these as Ignition `String` values.

After browsing, test one string member:

1. If `LoadBarcode` is exposed as a readable `String`, keep the supplied
   mapping.
2. If only `LEN` and `DATA` are exposed, change that member to raw OPC members
   or an expression/driver-specific conversion that reads the correct `DATA`
   length.
3. Do not silently truncate a barcode or message.

### Scan rate and write mode

Use one dedicated tag group for all Movu contract tags. Select a rate fast
enough that a pulse/counter is not missed and the zone heartbeat changes at
least every 500 ms. Disable Optimistic Writes and confirm each important write
with PLC online monitoring before commissioning.

## 8. Commissioning checks

1. Verify that all OPC tags have Good quality.
2. Change each PLC `Movu_LiftIN` status input and confirm Ignition follows it.
3. Write `Movu_LiftOUT.IntegrationHeartbeat` from Ignition and confirm the PLC
   sees a change.
4. Confirm `Movu_LiftIN` values are overwritten by PLC logic and that Ignition
   does not write them.
5. Confirm writes to `LiftOUT`, `NonLiftOUT`, `MOV`, and the `MOV_*` direction
   members reach the PLC.
6. Confirm each `<zone>_MovuIO.MOV.Heartbeat` write makes
   `CNV.MovuAlive` true.
7. Test operator reset and ensure `CNV.ResetSeq` and `MOV.ResetAck` remain
   synchronized.
8. Stop the Ignition gateway and confirm the PLC's integration-heartbeat
   watchdog detects the lost liveness within its configured timeout.
