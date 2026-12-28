"""

\file            netmanager.py
\brief           Network management for embedded BrailleRAP sharing device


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

SPDX-FileCopyrightText: 2026 Stephane GODIN <stephane@braillerap.org>

SPDX-License-Identifier: GPL-3.0

"""

from dotenv import dotenv_values
import time

#netenabled = False
#print (dotenv_values(".env"))
#print ("dotenv_values('.env')['NETWORK_ENABLE']", dotenv_values(".env")['NETWORK_ENABLE'])

#if dotenv_values(".env")['NETWORK_ENABLE'] == 'True' or dotenv_values(".env")['NETWORK_ENABLE'] == True :


#   netenabled = True

class NetworkManager:
    def __init__ (self, netenabled):
        self.enable = netenabled
        if self.enable :
            print ("======> Network enabled ")
            from app.utils.system.HostnameManager import HostnameManager
            from app.utils.system.SystemdManager import SystemdManager
            from app.utils.system.nmcliproxy import NMCliProxy, NMCliProxyError
            from app.utils.system.iwproxy import IWProxy, IWProxyError
            from app.utils.system.WifiSetup import WifiSetup


            self.hostmanager = HostnameManager()
            self.nmcli = NMCliProxy ()
            self.iw = IWProxy ()
            self.systemd = SystemdManager()
            self.wifisetup = WifiSetup()

    def apply_wifi_setting (self,
        client_wifi:bool,
        client_ifname:str,
        client_ssid:str,
        client_pwd:str,
        client_hidden: bool,
        AP_wifi:bool,
        AP_ssid: str,
        AP_pwd:str,
        AP_network:str):
        """
        Apply wifi connexion setting according to application option values
        """

        print ("======> Network configuration setup")
        self.wifisetup.clear_wifi_con ()

        if client_wifi and AP_wifi:
            self.wifisetup.start_wifi_ap_to_client (
                client_ifname,
                client_ssid,
                client_pwd,
                client_hidden,
                AP_ssid,
                AP_pwd,
                AP_network
            )
        elif client_wifi:
            self.wifisetup.start_wifi_client (
                client_ifname,
                client_ssid,
                client_pwd,
                client_hidden
            )
        elif AP_wifi:
            self.wifisetup.start_wifi_ap (
                client_ifname,
                AP_ssid,
                AP_pwd,
                AP_network
            )

    def is_enabled (self) -> bool:
        """
        Return True if network management is enabled
        """
        return self.enable

    def set_enable (self, enable: bool):
        self.enable = enable

    def get_hostname (self) -> str:
        """
        Return hostname
        """
        if self.enable:
            try:
                host = self.hostmanager.get_hostname ()
                return host
            except Exception as ex:
                print (ex)
                return "???"
        return "???"

    def get_network_if (self) -> []:
        """
        Return network interface list (only wifi and ethernet)
        """
        dev = []
        if self.enable:
            dev = self.nmcli.dev_if_list ()
        return dev

    def set_hostname (self, hostname:str) -> bool:
        """
        Set hostname value
        """
        if self.enable:
            ret = self.hostmanager.set_hostname (hostname)
            return ret
        return False

    def restart_avahi (self) ->  bool:
        """
        Restart avahi service to take account of hostname change
        """
        if self.enable:
            try:
                self.systemd.restart ("avahi-daemon.service", "replace")
            except Exception as ex:
                print (ex)
                return False
            return True

        return False

    def wait_sdbus (self, max_wait_sec:int) -> bool:
        if not self.enable:
            return True # no way to wait sdbus if system not enabled

        sdbus_status = False

        start = time.monotonic()

        while not sdbus_status:
            try:
                host = self.hostmanager.get_hostname ()
                sdbus_status = True
            except Exception as ex:
                print (ex)
                sdbus_status = False
                time.sleep (1)
                self.netmanager.open ()

            if time.monotonic () - start > max_wait_sec:
                return sdbus_status

        return sdbus_status
