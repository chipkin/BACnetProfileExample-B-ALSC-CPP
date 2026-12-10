#!/usr/bin/env python3
# SPDX-License-Identifier: CC0-1.0
# Public-domain example code (CC0) - see ../LICENSE.
"""B-ALSC Wire Test: DeviceCommunicationControl and ReinitializeDevice, with a password (--dcc-password).

    python3 tests/dcc_test.py [--exe build/BACnetExampleBALSC] [--port 47836]

135-2024 L.5.1 (DM-DCC-B, DM-RD-B). Cl. 16.1.1.3.1: "If the 'Password' parameter is
invalid or absent when a password is required ... an Error-PDU with 'Error Class' =
SECURITY and 'Error Code' = PASSWORD_FAILURE shall be issued." Cl. 16.1.2: with
DISABLE_INITIATION "the responding BACnet-user shall discontinue the initiation of
messages except for I-Am requests issued in accordance with the Who-Is service
procedure" - it stops initiating, and keeps answering. The plain DISABLE (stop answering
too) is deprecated, and a device at Protocol_Revision 30 refuses it.

What it checks is what a management station sees:

    1. When it fails: DISABLE_INITIATION with a wrong password, and with none ->
       SECURITY / PASSWORD_FAILURE each time; ReinitializeDevice with a wrong password ->
       the same; the deprecated DISABLE with the right password -> SERVICES /
       SERVICE_REQUEST_DENIED. The controller still answers.
    2. DISABLE_INITIATION with the right password -> SimpleACK, and the console says
       so; a ReadProperty and a Who-Is are still answered ("disable initiation", not
       "disable").
    3. ENABLE with the right password -> SimpleACK; the controller answers as before.
    4. Started without --dcc-password, the controller requires none: a request with no
       password is accepted.

Exit code 0 = every check passed.
"""
import sys

import alsc_setup as setup
import wiretest
from wiretest import PROPERTY_PRESENT_VALUE, alarm, record

PASSWORD = "olive"   # started with --dcc-password olive
SECURITY_PASSWORD_FAILURE = (alarm.ERROR_CLASS_SECURITY, alarm.ERROR_CODE_PASSWORD_FAILURE)
SERVICES_SERVICE_REQUEST_DENIED = (alarm.ERROR_CLASS_SERVICES, alarm.ERROR_CODE_SERVICE_REQUEST_DENIED)


def dcc(client, args, enable_disable, password=None):
    return client.device_communication_control(args.port, enable_disable, password)


def answers(client, args):
    """True if the controller still answers a ReadProperty (Analog Output 1 Present_Value)."""
    return client.read_property(args.port, *setup.CHARTREUSE, PROPERTY_PRESENT_VALUE).ok


def with_password(args, client):
    controller = setup.start_controller(args, ["--dcc-password", PASSWORD])
    try:
        shown = controller.output()
        record("Started with --dcc-password: the console says a password is required (and not what it is)",
               "require a password (--dcc-password)" in shown and PASSWORD not in shown,
               "no 'require a password' line" if "require a password" not in shown else "the password is shown")

        # 1. When it fails.
        answer = dcc(client, args, alarm.DCC_DISABLE_INITIATION, "wrong")
        record("When it fails: DISABLE_INITIATION, wrong password -> SECURITY / PASSWORD_FAILURE",
               answer.error == SECURITY_PASSWORD_FAILURE, answer.describe())
        answer = dcc(client, args, alarm.DCC_DISABLE_INITIATION)
        record("When it fails: DISABLE_INITIATION, no password -> SECURITY / PASSWORD_FAILURE",
               answer.error == SECURITY_PASSWORD_FAILURE, answer.describe())
        answer = client.request(lambda invoke_id: wiretest.reinitialize_device_request(
            invoke_id, wiretest.REINITIALIZE_WARMSTART, "wrong"), args.port)
        record("When it fails: ReinitializeDevice, wrong password -> SECURITY / PASSWORD_FAILURE",
               answer.error == SECURITY_PASSWORD_FAILURE, answer.describe())
        answer = dcc(client, args, alarm.DCC_DISABLE, PASSWORD)
        record("When it fails: DISABLE (deprecated), right password -> SERVICES / SERVICE_REQUEST_DENIED",
               answer.error == SERVICES_SERVICE_REQUEST_DENIED, answer.describe())
        record("... and after the refusals the controller still answers a ReadProperty", answers(client, args))

        # 2. Disable initiation: still answering.
        answer = dcc(client, args, alarm.DCC_DISABLE_INITIATION, PASSWORD)
        record("DISABLE_INITIATION with the right password -> SimpleACK", answer.acked, answer.describe())
        record("... the console shows the request",
               "DeviceCommunicationControl: disable-initiation" in controller.output())
        record("... a ReadProperty is still answered", answers(client, args))
        record("... a Who-Is is still answered with an I-Am (cl. 16.1.2 exempts it)",
               client.who_is(args.port, setup.DEVICE_INSTANCE, attempts=3, timeout=1.0) is not None)

        # 3. Enable.
        answer = dcc(client, args, alarm.DCC_ENABLE, PASSWORD)
        record("ENABLE with the right password -> SimpleACK", answer.acked, answer.describe())
        record("... the console shows the request", "DeviceCommunicationControl: enable" in controller.output())
        record("... and the controller answers a ReadProperty", answers(client, args))
    finally:
        controller.stop()
        if not all(wiretest.results.RESULTS):
            controller.keep_log()


def without_password(args, client):
    controller = setup.start_controller(args)
    try:
        answer = dcc(client, args, alarm.DCC_ENABLE)
        record("Started without --dcc-password: ENABLE with no password -> SimpleACK (none required)",
               answer.acked, answer.describe())
    finally:
        controller.stop()
        if not all(wiretest.results.RESULTS):
            controller.keep_log()


def main():
    args = setup.parser(__doc__).parse_args()
    client = setup.client()
    try:
        with_password(args, client)
        without_password(args, client)
    finally:
        client.close()
    return wiretest.summary()


if __name__ == "__main__":
    sys.exit(main())
