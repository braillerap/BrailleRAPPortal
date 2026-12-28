# -*- coding: utf-8 -*-
"""
Filename: HostnameManager.py

Description:
    This module automate the wifi configuration according to available scenario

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
import re
from sdbus import (
    DbusInterfaceCommon,
    SdBus,
    SdBusBaseError,
    dbus_method,
    dbus_property,
    sd_bus_open_system,
)

# some d-bus constants
HOSTNAME_BUS_NAME = "org.freedesktop.hostname1"
HOSTNAME_PATH = "/org/freedesktop/hostname1"
HOSTNAME_IFACE = "org.freedesktop.hostname1"


# RFC 1123 label: check hostname
_LABEL_RE = re.compile(r"^(?!-)[A-Za-z0-9-]{1,63}(?<!-)$")
_MAX_HOSTNAME_LEN = 64  # Linux HOST_NAME_MAX

class HostnameManagerError(Exception):
    """
        HostnameManager exception
    """

class HostnameDBUSInterface(DbusInterfaceCommon, interface_name=HOSTNAME_IFACE):
    """
    SDBUS Interface definition for hostname access

    see : https://python-sdbus.readthedocs.io/en/latest/sync_api.html#sdbus.dbus_method
    see : https://www.freedesktop.org/software/systemd/man/latest/org.freedesktop.hostname1.html
    """
    @dbus_property()
    def Hostname(self) -> str:
        raise NotImplementedError

    @dbus_property()
    def StaticHostname(self) -> str:
        raise NotImplementedError

    @dbus_property()
    def PrettyHostname(self) -> str:
        raise NotImplementedError

    @dbus_method('sb')
    def SetHostname(self, hostname: str,
            interactive: bool):
        raise NotImplementedError

    @dbus_method('sb')
    def SetStaticHostname(self, hostname: str,
                          interactive: bool):
        raise NotImplementedError

    @dbus_method('sb')
    def SetPrettyHostname(self, hostname: str,
                          interactive: bool):
        raise NotImplementedError

class HostnameManager:
    """
    Utility class to set system hostname via d-bus.
    Need root privileges to run.
    """
    def __init__ (self):
        try:
            self.bus = sd_bus_open_system()
            self.proxy = HostnameDBUSInterface(
                    service_name=HOSTNAME_BUS_NAME,
                    object_path=HOSTNAME_PATH,
                    bus=self.bus,
                )

        except Exception as ex:
            print (ex)
            print (ex)

    def is_hostname_valid (self, hostname: str) -> bool:
        """
        The method return True if hostname is a valie RFC 1123 hostname.
        Otherwise return False
        """

        if not hostname or len(hostname) > _MAX_HOSTNAME_LEN:
            return False
        for label in hostname.split("."):
            if not _LABEL_RE.match(label):
                return False
        return True



    def get_hostname(self) -> str:
        """
        The method read hostname from kernel.
        """
        try:
            return self.proxy.Hostname
        except SdBusBaseError as ex:
            raise HostnameManagerError(f"Cannot read Hostname: {ex}") from ex

    def get_static_hostname(self) -> str:
        """
        The method read hostname as in /etc/hosts (via d-bus ?)
        """
        try:
            return self.proxy.StaticHostname
        except SdBusBaseError as ex:
            raise HostnameManagerError(f"Cannot read Hostname: {ex}") from ex

    def get_pretty_hostname(self) -> str:
        """
        The method read d-bus PrettyHostname ?
        """
        try:
            return self.proxy.PrettyHostname
        except SdBusBaseError as ex:
            raise HostnameManagerError(f"Cannot read Hostname: {ex}") from ex

    def set_hostname(self, hostname: str, ) -> bool:
        """
        The method set system hostname and save it (permanent after reboot).

        """
        if not self.is_hostname_valid(hostname):
            return False

        try:
            self.proxy.SetStaticHostname(hostname, False)
            self.proxy.SetHostname (hostname, False)

        except HostnameManagerError as ex:
            print (ex)
            return False
        except Exception as ex:
            print (ex)
            return False

        return True

    def open (self):
        try:
            self.bus = sd_bus_open_system()
            self.proxy = HostnameDBUSInterface(
                    service_name=HOSTNAME_BUS_NAME,
                    object_path=HOSTNAME_PATH,
                    bus=self.bus,
                )

        except Exception as ex:
            print (ex)
            return False

        return True

if __name__ == '__main__':
    import sys

    def main ():
        host = HostnameManager ()

        print (sys.argv)

        print ("Hostname", host.get_hostname())
        print ("StaticHostname", host.get_static_hostname())
        print ("Pretty", host.get_pretty_hostname())

        ###################################################


        if len (sys.argv) > 1:
            newhostname = sys.argv[1]
            print ("set hostname :", newhostname)
            host.set_hostname (newhostname)
            print ("Hostname", host.get_hostname())
            print ("StaticHostname", host.get_static_hostname())
            print ("Pretty", host.get_pretty_hostname())



    main()
