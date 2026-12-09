# -*- coding: utf-8 -*-
"""
Filename: AvahiManager.py

Description:
    This module implement the minimum interface to reload
    avahi system service

Permission is hereby granted, free of charge, to any person
obtaining a copy of this software and associated documentation
files (the "Software"), to deal in the Software without restriction,
including without limitation the rights to use, copy, modify, merge,
publish, distribute, sublicense, and/or sell copies of the Software,
and to permit persons to whom the Software is furnished to do so,
subject to the following conditions:

The above copyright notice and this permission notice shall be
included in all copies or substantial portions of the Software.

THE SOFTWARE IS LICENSED UNDER
              GNU GENERAL PUBLIC LICENSE
               Version 3, 29 June 2007

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES
OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE
AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT
HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY,
WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR
OTHER DEALINGS IN THE SOFTWARE.
This file is part of BrailleRAPPortal software.

SPDX-FileCopyrightText: 2025-2026 Stephane GODIN <stephane@braillerap.org>

SPDX-License-Identifier: GPL-3.0
"""

from sdbus import (
    DbusInterfaceCommon,
    SdBus,
    SdBusBaseError,
    dbus_method,
    dbus_property,
    sd_bus_open_system,
)

# some d-bus constants
SYSTEMD_BUS_NAME = "org.freedesktop.systemd1"
SYSTEMD_PATH = "/org/freedesktop/systemd1"

SYSTEMD_IFACE_MANAGER = "org.freedesktop.systemd1.Manager"
SYSTEMD_IFACE_UNIT = "org.freedesktop.systemd1.Unit"


class SystemdManagerError(Exception):
    """
    Systemd manager d-bus exception
    """


class SystemdManagerDBUSInterface(DbusInterfaceCommon, interface_name=SYSTEMD_IFACE_MANAGER):
    """
    SDBUS Interface definition for systemd manager

    see : https://python-sdbus.readthedocs.io/en/latest/sync_api.html#sdbus.dbus_method
    see : https://www.freedesktop.org/software/systemd/man/latest/org.freedesktop.systemd1.html
    """

    @dbus_method("s", "o")
    def GetUnit(self, name: str) -> str:
        raise NotImplementedError

    @dbus_method("ss", "o")
    def ReloadUnit(self, name: str, mode: str) -> str:
        raise NotImplementedError

    @dbus_method("ss", "o")
    def RestartUnit(self, name: str, mode: str) -> str:
        raise NotImplementedError

    @dbus_method("ss", "o")
    def StartUnit(self, name: str, mode: str) -> str:
        raise NotImplementedError

    @dbus_method("ss", "o")
    def StopUnit(self, name: str, mode: str) -> str:
        raise NotImplementedError





class SystemdUnitDBUSInterface(DbusInterfaceCommon, interface_name=SYSTEMD_IFACE_UNIT):
    """org.freedesktop.systemd1.Unit (only the properties we need)."""

    @dbus_property()
    def active_state(self) -> str:
        raise NotImplementedError

    @dbus_property()
    def sub_state(self) -> str:
        raise NotImplementedError

class SystemdManager:
    def __init__ (self):
        self.bus = sd_bus_open_system()
        self.proxy = SystemdManagerDBUSInterface(
                service_name=SYSTEMD_BUS_NAME,
                object_path=SYSTEMD_PATH,
                bus=self.bus,
            )

    def Start(self, name: str, mode: str) -> str:
        """
        DBUS equivalent to systemctl start <name>

        possible values for mode, see D-BUS doc for meaning:
         "replace", "fail", "isolate",
         "ignore-dependencies", "ignore-requirements"
        """
        try:
            job = self.proxy.StartUnit(service, mode)
            return job
        except SdBusBaseError as ex:
            raise SystemdManagerError(f"Cannot start {name}: {ex}") from ex

    def Stop(self, name:str, mode:str) -> str:
        """
        DBUS equivalent to systemctl stop <name>

        possible values for mode, see D-BUS doc for meaning::
         "replace", "fail",
         "ignore-dependencies", "ignore-requirements"
        """
        try:
            job =  self.proxy.StopUnit(service, mode)
            return job
        except SdBusBaseError as exc:
            raise SystemdManagerError(f"Cannot stop {name}: {ex}") from ex

    def Restart(self, name:str, mode:str) -> str:
        """
        DBUS equivalent to systemctl restart <name>

        possible values for mode, see D-BUS doc for meaning::
         "replace", "fail",
         "ignore-dependencies", "ignore-requirements"
        """
        try:
            job = self.proxy.RestartUnit(name, mode)
            return job
        except SdBusBaseError as ex:
            raise SystemdManagerError(f"Cannot stop {name}: {ex}") from ex

    def Reload(self, name:str, mode:str) -> str:
        """
        DBUS equivalent to systemctl restart <name>

        No values documented on D-BUS doc :
         ""
        """
        try:
            job = self.proxy.ReloadUnit(name, mode)
            return job
        except SdBusBaseError as ex:
            raise SystemdManagerError(f"Cannot stop {name}: {ex}") from ex
