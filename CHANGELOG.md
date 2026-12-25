# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- Updated to CAS BACnet Stack 6.x `1cafa459` (6.4.0, 2026-12-25); no example code
  changed. The PICS Firmware Revision is now 6.4.0.0.
- **VeriBACnet project** refreshed on stack 6.4.0: 246 tests selected, was 244. The run on 2026-12-25 (VeriBACnet 0.22.0, unattended): 119 PASS, 127 SKIP, 0 FAIL.
  `tests/veribacnet/RESULTS.md` still describes an earlier run.

## [1.4.0] - 2026-12-09

### Added

- **`--dcc-password <string>`** sets the DeviceCommunicationControl and
  ReinitializeDevice password at start-up (default: none required), as every
  example in the series does; the start-up banner says when one is set, never
  what it is. It replaces the `DCC_PASSWORD` constant in `main.cpp`, and
  `--help` lists it.
- **`tests/dcc_test.py`** checks the password end to end: a wrong or missing
  one is refused with SECURITY / PASSWORD_FAILURE (DCC and ReinitializeDevice),
  the right one is accepted, and the controller keeps answering while
  initiation is disabled.

### Changed

- **The password check is the shared helper's.** DeviceCommunicationControl and
  ReinitializeDevice call `CASExampleHelper::PasswordMatches()` (common/ 3.7.0);
  the local `PasswordAccepted()` is gone.
- The simulation's console lines start `Simulation:` (was `SIMULATION:`), as in
  the rest of the series.
- `tests/discovery_test.py` describes the three Network Port reads it checks
  instead of citing tracker issue numbers.
- README and its sample output name the `common/` helper 3.7.0.

- Updated to CAS BACnet Stack 6.x `343774c8` (6.3.0, 2026-12-09). The PICS
  Firmware Revision is now 6.3.0.0, and the VeriBACnet project (device snapshot,
  EPICS and IUT description) is re-captured from the 6.3.0 build. Its
  life-safety fixes (RESET_ALARM clears a latched point; a zone reports its
  members in alarm or fault) are in the stack's own Life Safety Point/Zone
  handling, which this example does not use, so they change nothing here;
  Zone_Members (stack #2036) and Event Log Enable at start-up (stack #3301) are
  still gaps. At 6.1.2 the stack's default build and the
  `STACK_OPTION_PROFILE_B_ALSC` preset compile LifeSafetyOperation in;
  `CMakeLists.txt` still defines it.
- **README in the series order** (#9): "What is the B-ALSC profile?", the
  device, the scenario (with what is simulated, and alarming, the Event Log and
  the schedule under it), what the example supports (BIBBs, services, object
  types), the rest, and a "Command-line options" table in Run. Verify step 3's
  refused RESET is its own step.
- **Links to the stack documentation on bacnetstack.com** (#9): the B-ALSC and
  B-LSC profile pages, every BIBB in the table, building the examples and
  presets (with what `STACK_OPTION_PROFILE_B_ALSC` leaves out), troubleshooting
  and debug logging, the new-device checklist, object types, serving property
  values, the property and service callbacks, the Network Port, the
  `BACnetStack_Tick()` lifecycle, DeviceCommunicationControl, ReinitializeDevice,
  COV and alarms, acting as a client and the device clock. The README's "What is
  BACnet?" now points to the BACnet primer.
- **The profile example table** links each profile to its bacnetstack.com page,
  and names the stack issues blocked examples wait on without linking them.
- **`main.cpp`** (#9): sections are numbered 1 to 11 by what they do (the old 1,
  1b, 2, 2b-2d and 3), and are named after what they do in this profile, not the
  example they came from. main() is about 110 lines: the setup steps are named
  functions in section 10 (`RegisterCallbacks()`, `EnableServices()`,
  `AddEventLog()`, `ConfigureLifeSafetyAlarming()`, ...) and the main loop's
  work is `RestartIfDue()` and `HandleKey()`. The stack calls and their order
  are unchanged. The property callback section is a short summary with a link,
  and the DeviceCommunicationControl section says what an unset `errorCode`
  sends at 6.1.2.
- **Plain words, no internal material** (#9): feature tags (F-REINIT,
  F-EVENTLOG, F-OUTPUTS, ...), "canonical" copy notes, pointers to other
  repositories' files, history notes, internal stack file names, private stack
  issue links, and undefined terms ("Peer", "Failure Mode", "Profile Function",
  "BACnet Surface", "Simulation", "Stack Pin") are gone from the code, README,
  TUTORIAL, PICS, `docs/objects.json`, TODO and the Wire Tests. Where the code
  came from is in AGENTS.md. TODO.md lists only open items (the "Done in 1.2.0"
  list is in the 1.2.0 entry below; the double-logged broadcast notification,
  stack #3957, was fixed in the stack). `docs/plan.md` (a stub) is removed.
- Each service is enabled with its own `BACnetStack_SetServiceEnabled` call and
  error message, as in the series template (B-SS-CPP), instead of a table and a
  loop.
- CI: the checkout no longer leaves the access token in `.git/config`
  (`persist-credentials: false`). The Wire Tests step's comment no longer uses
  internal terms.
- docs/PICS.md gives Firmware Revision 6.1.2.0, the stack this example is built
  on.

### Fixed

- `main.cpp` and the TUTORIAL pointed to files and a README heading that do not
  exist (`docs/menu-keys.md`, `docs/colour-table.md`,
  `docs/deferred-restart-adoption.md`, README "The scenario"); TODO.md pointed to
  the series' `docs/GLOSSARY.md` (#9).
- DeviceCommunicationControl and ReinitializeDevice share one password check
  (`PasswordAccepted()`); DeviceCommunicationControl had its own loop.
- The Network Port's `APDU_Length` branch in `GetPropertyUnsignedInteger` is
  removed: the stack answers that property itself for a BACnet/IP port.
- The TUTORIAL said a forgotten `Object_Name` reads "undefined" and a forgotten
  `Units` errors; at 6.1.2 they read `"Object <type>,<instance>"` and no-units.
- A failed `BACnetStack_UpdateValue` or start-up Who-Is now prints a warning
  instead of being ignored.
- **A time sync now moves the clock the stack reads.** `SetSystemTime` sets
  common/'s device clock (`CASExampleHelper::SetClockOffsetSeconds`), which
  common/ hands the stack as its system time, and Local_Date / Local_Time are
  served from it (`GetDeviceTime()`). The example kept an offset of its own that
  only Local_Date / Local_Time used, so after a sync the stack's own time stamps
  and COV subscription lifetimes stayed on the host clock. (Schedules and
  Calendars already followed the sync: they read Local_Date / Local_Time.)
- **The VeriBACnet project matches this build again**, so its 7.1.1 and 7.1.3
  pass (they failed). The device snapshot is re-captured; the EPICS and IUT
  description give Firmware_Revision 6.1.2.0 (they had 6.0.23.0), and the EPICS
  lists the Network Port's BBMD_Accept_FD_Registrations,
  BBMD_Broadcast_Distribution_Table and BBMD_Foreign_Device_Table, which stack
  6.1.2 lists on every BACnet/IP port it can make a BBMD (Table 12-71.3,
  footnote 4).

## [1.3.1] - 2026-11-02

Built on CAS BACnet Stack 6.x (`1e7dffe2b`).

### Changed

- **CAS BACnet Stack moved to 6.x `1e7dffe2b`.**
- **Vendored `common/` updated to 3.6.1** (see `common/CHANGELOG.md`). At this
  stack revision the example chooses the address of a broadcast the stack sends
  without a destination address, such as the I-Am that answers a Who-Is. Such a
  broadcast now also goes, as a unicast, to the last peer that sent from a UDP
  port other than the example's own, so a client on the same computer but on
  another port hears the answer. Only frames the stack addresses itself are
  copied (network layer messages, I-Am and I-Have); event notifications and a
  BBMD's forwarded broadcasts are not.
- **README**: the profile example table is the same in every example (each
  blocked example names its open stack issue).

### Fixed

- **VeriBACnet project files** (`tests/veribacnet/`): the description, device
  snapshot and Test Plan Information declared Application_Software_Version 1.2.0
  while the device reported 1.3.0; they now declare the device's version. The
  EPICS no longer gives fixed values for Analog Output 1's `Present_Value` and
  `Priority_Array` slot 8, which the Schedule writes (75 or 20, depending on the
  time of day). Project files only; no device change.

## [1.3.0] - 2026-10-27

Built on CAS BACnet Stack 6.x (69b6249f).

### Added

- **Analog Input 1 (`Bronze`) can be taken out of service** (cl. 12.2.10).
  `Out_Of_Service` is writable, and while it is TRUE `Present_Value` is decoupled
  from the sensor and writable (cl. 12.2.4), so a client can simulate a reading and
  drive COV notifications and the OUT_OF_SERVICE bit of `Status_Flags`. In
  service, a write of `Present_Value` is refused (WRITE_ACCESS_DENIED), as before.
  A coldstart puts the object back in service.
- **`--deviceName <text>`**: sets the Device's Object_Name at start-up, like
  `--deviceID` sets its instance. Object_Name must be unique on a BACnet
  internetwork, so two units no longer have to share the built-in name. The
  default is unchanged (`Chipkin Example B-ALSC`). A name must be 1 to 255 bytes
  with no control characters, otherwise the example warns and keeps the default.
  The name cannot be changed over the network.
- **Automated self-test** `tests/configuration_test.py` checks `--deviceID` and
  `--deviceName`.

### Changed

- **`--help` lists only the options the example reads.** It no longer lists
  `--dcc-password` (the password is `DCC_PASSWORD` in `main.cpp`). `--xml`, which
  was listed but did nothing, now prints each received and sent frame as XML.
- **SubscribeCOV accepts lifetimes up to 8 hours** (28800 s, was 1 hour), as
  DS-COV-B requires.
- **ReinitializeDevice START_BACKUP and START_RESTORE** (backup and restore are
  not supported) are answered with an Error (OPTIONAL_FUNCTIONALITY_NOT_SUPPORTED)
  instead of an Abort.
- **Self-tests** default to UDP port 47836 (was 47821).
- **Documentation**: PICS lists Database_Revision as 14 (one per object added at
  start-up), marks I-Am as executed as well as initiated (DM-DDB-A), lists Who-Is
  and the COV notifications as initiated, and lists Life Safety Point
  `Property_List` and the Event Log's `Stop_When_Full`, `Buffer_Size`,
  `Log_Buffer`, `Record_Count` and `Total_Record_Count`. The PICS objects tables
  cite the stack's property profiles.
- Vendored `common/` updated to 3.5.0 (see `common/CHANGELOG.md`).

### Fixed

- **Analog Input 1 now has `COV_Increment`** (reads 1.0), which cl. 12.2 requires
  on an Analog Input that supports COV reporting.
- **The Device's `Description` read as an empty string.** It was longer than the
  stack's 255-octet limit and was refused. It is now 227 characters, and the
  helper truncates to the limit.
- **Requests no longer go unanswered on Windows.** A request that arrived just as
  the socket's short receive timeout expired could be silently dropped. The
  receive loop now waits with `select()` (vendored `common/` 3.4.1).

## [1.2.0] - 2026-10-16

The example now works as a B-ALSC (Advanced Life Safety Controller): a simulated
smoke detector drives the life safety objects, alarms are reported and logged, and
notification distribution can be redirected. Built on CAS BACnet Stack 6.x
(64b2cfac5, reports 6.0.23).

### Added

- **Simulated smoke detector** drives Life Safety Point 1 "Amber".
  `Tracking_Value` follows it; `Present_Value` latches `alarm` until a
  LifeSafetyOperation RESET; a detector fault shows as a fault state. Life Safety
  Zone 1 "Azure" rolls Amber up. The automated self-tests move the detector
  through a loopback-only control channel that is off unless
  `BALSC_SIMULATION_CONTROL_PORT` is set.
- **LifeSafetyOperation is executed** (AE-LS-B). SILENCE and UNSILENCE set
  `Silenced`; RESET and RESET_ALARM unlatch. A reset while the detector still
  sees smoke, a reset of an object that is not latched, and every RESET_FAULT are
  refused with OBJECT / INVALID_OPERATION_IN_THIS_STATE (cl. 13.13).
- **Alarms go to a recipient**: Notification Class 1 names the operator workstation
  by device instance (389108), confirmed. `Number_Of_APDU_Retries` is 3, so a
  confirmed notification is retransmitted.
- **Notification distribution by another device**: Notification Class 1's
  `Recipient_List` is writable.
- **Event Log 1 "Beige"** records each alarm exactly once and is read with
  ReadRange. Its `Enable` still starts FALSE and must be written TRUE.
- **Schedule 1 "Saffron" and Calendar 1 "Cream"**: Cream is held by the stack
  (Date_List is December 25 every year) and Saffron's exception references it.
  `Local_Date` and `Local_Time` follow the host clock plus the last
  TimeSynchronization, so a time sync moves Saffron and Cream.
- **Automated self-tests** under `tests/` (Python standard library only) for
  discovery, the life safety scenario, fault handling, the event log,
  distribution and the schedule.

### Changed

- **`Present_Value` of Amber and Azure is read-only** (Table 12-18): only the
  detector and LifeSafetyOperation move it. `Mode` stays writable.
- **Life Safety Point 1 and Zone 1 now answer over the wire.** In 1.0.x almost
  every property of both read as unknown-object. Every listed property now reads,
  and a write of `Present_Value` drives the alarm algorithms.
- **Protocol_Revision is 30.** Segmentation is supported in both directions.
- **Device renamed** from the placeholder "Rainbow" to "Chipkin Example B-ALSC", so
  examples in this series can be told apart on one network.
- **Build**: the documented and released build compiles the stack from source with
  two commands (`cmake -B build -S .`, `cmake --build build --config Release`) on
  every platform. `CMakeLists.txt` defines
  `STACK_OPTION_DM_LSO_LIFE_SAFETY_OPERATION`; a prebuilt static or DLL stack
  library must be built with it.
- **Documentation**: README is now this example only; configuration guidance and
  troubleshooting moved to a new `TUTORIAL.md`; a new `docs/PICS.md` lists the
  objects and properties.
- Vendored `common/` updated to 3.4.0 (see `common/CHANGELOG.md`).
- `APP_VERSION` is 1.2.0.

### Fixed

- **An alarm value of 2 raises LIFE_SAFETY_ALARM** (Event_State life-safety-alarm)
  instead of offnormal.
- **`Local_Date` and `Local_Time` read as values**, which also fixes Schedule 1's
  `Present_Value` (it read value-not-initialized).
- **`Application_Software_Version` and `Firmware_Revision`** now report the running
  build and linked stack version instead of a fixed "1.0.0".
- The README no longer calls Event Log capture of Amber's alarms blocked; it works.

### Compatibility

- Known limitations: Life Safety Zone `Zone_Members` is always empty, and Event
  Log `Enable` starts FALSE. See `TODO.md`.
- Alarms now go to the workstation at Device 389108; change this in Notification
  Class 1 or write `Recipient_List` for your site.

## [1.0.0] - 2026-09-15

First release: a B-ALSC (Advanced Life Safety Controller) example. It carries the
B-LSC example's object model (inputs, outputs, Life Safety Point "Amber", Life
Safety Zone "Azure", Notification Class 1) and adds an Event Log ("Beige", read
with ReadRange) and a Schedule ("Saffron") with a Calendar ("Cream"). Built on CAS
BACnet Stack 6.x (abd4cee1, reports 6.0.21) as a prebuilt static library.

### Added

- Life safety alarm and fault reporting, AcknowledgeAlarm (AE-ACK-B),
  GetEventInformation (AE-INFO-B), COV on Analog Input 1 and Life Safety Point 1
  (DS-COV-B), ReadPropertyMultiple, WritePropertyMultiple,
  DeviceCommunicationControl, ReinitializeDevice, time synchronization and discovery.
- `README.md`, `AGENTS.md`, `TODO.md` and a CMake build.

### Compatibility

- Known limitations in this release: almost every property of Life Safety Point 1
  and Zone 1 answers unknown-object, `Zone_Members` cannot be served,
  LifeSafetyOperation is not enabled in the static library, and the Event Log
  cannot capture the life safety alarms. All are resolved or documented in 1.2.0.
