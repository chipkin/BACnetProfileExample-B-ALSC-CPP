# TODO - B-ALSC known gaps

At v1.3.1, CAS BACnet Stack `6.x` @ `1e7dffe2b` (6.0.23). Re-check every entry
whenever the stack version changes.

Everything B-ALSC requires works: the life-safety scenario, each way it fails,
the Event Log, the rewritten `Recipient_List` and the schedule are Wire Tests
(`tests/README.md`). B-ALSC is B-LSC plus an Event Log, internal scheduling and
a configurable recipient list, so items 1 and 2 are the same as in the B-LSC
example. Items 1 and 3 are stack limits; each is a `[KNOWN GAP]` line in a Wire
Test - reported on every run, not counted as a failure.

## 1. Life Safety Zone 1 (Azure) Zone_Members cannot be set [KNOWN GAP]

Tracked by the stack team as stack #2036.

`Zone_Members` (cl. 12.16.26, required, a `BACnetLIST of BACnetDeviceObjectReference`)
"shall indicate which Life Safety Point and Life Safety Zone objects are members of the
zone". `main.cpp` rolls Life Safety Point 1 (Amber) up into Azure, so Zone_Members should
name Amber - but it reads as an **empty list**: the stack serves it, and its API has no
call that fills it.

**Evidence:** `tests/life_safety_test.py` reports
`[KNOWN GAP] Life Safety Zone 1's Zone_Members lists Life Safety Point 1, the member it
rolls up - stack #2036 ...` on every run.

## 2. The stack's own life-safety engine is not used

The stack's Life Safety Point/Zone engine is not part of its API (stack #2036), so this
example holds Amber's and Azure's state itself and applies the latching, silencing and
reset rules in its own callbacks (`main.cpp` section 2); `Mode` is accepted without an
`Accepted_Modes` check, and a Mode change does not run the algorithm's pMode transition.
For the same reason the stack 6.1.2 life-safety fixes (RESET_ALARM clears a latched
point; a zone reports its members in alarm or fault) change nothing in this example.

## 3. Event Log 1 starts disabled [KNOWN GAP]

Tracked by the stack team as stack #3301.

`Enable` (cl. 12.27.8) defaults to FALSE and `BACnetStack_AddEventLogObject` takes no
enable argument; the stack's API has nothing else that sets it. So Beige logs
**nothing** until a client writes `Enable` TRUE - L.5.1's "Logging of event notifications
of the local device in an Event Log object" needs an operator's write first.

**Evidence:** `tests/event_log_test.py` reports `[KNOWN GAP] Event Log 1 is enabled at
start-up ...` (reads FALSE) and checks, as a control, that a fault and its repair log
nothing while it is FALSE. It also checks each alarm is logged exactly once.

## 4. Not Wire-Tested

- **COV notifications** (DS-COV-B): Amber's and Bronze's `Present_Value` are subscribable
  and the Wire Tests subscribe (8-hour lifetime), but none waits for the notification
  itself.
- **A silent recipient**: `Number_Of_APDU_Retries` is 3 and checked, but no test counts
  retransmissions.
- **UNSILENCE**, the audible/visual-only operations, and the `s` key's demo schedule entry.

## 5. Other limits

- **Nothing the network writes is kept across a restart.** The example holds its state in
  memory only: Notification Class `Recipient_List`, Enable, the Schedule and Calendar
  settings and `Out_Of_Service` all return to their start-up values.
- **Backup and restore are not supported**: ReinitializeDevice START_BACKUP and
  START_RESTORE are answered with an Error (OPTIONAL_FUNCTIONALITY_NOT_SUPPORTED).
