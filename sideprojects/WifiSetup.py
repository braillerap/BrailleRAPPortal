# -*- coding: utf-8 -*-
"""
Filename: WifiSetup.py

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

from iwproxy import IWProxy, IWProxyError
from nmcliproxy import NMCliProxy, NMCliProxyError
from dotenv import dotenv_values

ACCESS_POINT_NETIF = "ap0"

class WifiSetup:
    def get_channel_from_iw_info (self, info:[]) -> str:
        field = 'channel'
        for line in info:
            if field in line:
                if field == line[0]:
                    return line[1]
        return ''


    def start_wifi_ap (self,
        wifi_ifname: str,
        AP_ssid: str,
        AP_pwd:str,
        AP_network:str
        ):
        iw = IWProxy()
        nmcli = NMCliProxy()


        wifi_id = ""
        wif = iw.list_if ()



        if not iw.create_virtual_if (parent_if=wifi_ifname, virtual_if=ACCESS_POINT_NETIF, if_type="__ap"):
            return (False)

        time.sleep(5)

        # guess a good channel
        channel = nmcli.guess_channel_for_ap ()

        # start the AP
        AP_id = AP_ssid + "-" + ACCESS_POINT_NETIF
        nmcli.create_ap_connection(ifname= ACCESS_POINT_NETIF,
            id= AP_id,
            ssid=AP_ssid,
            pwd=AP_pwd,
            channel=channel)

        time.sleep (5)
        # display connection list after creation
        cnxs = nmcli.list_connexions()
        for cn in cnxs:
            print (" ".join(cn))

    def start_wifi_ap_to_client (self,
                client_ifname:str,
                client_ssid:str,
                client_pwd:str,
                client_hidden: bool,
                AP_ssid: str,
                AP_pwd:str,
                AP_network:str
                ):
        iw = IWProxy()
        nmcli = NMCliProxy()


        wifi_id = ""
        wif = iw.list_if ()

        print ("start client connexion to ", client_ssid)
        res = nmcli.create_client_connection(ifname=client_ifname,
            id= client_ssid + "-" + client_ifname,
            ssid= client_ssid,
            pwd= client_pwd,
            hidden=client_hidden
        )


        cnxs = nmcli.list_connexions()
        for cn in cnxs:
            if cn[2] == "802-11-wireless":
                wifi_id = cn[0] # save wifi connection
                wifi_ifname = cn[-1]
                print (cn[0], nmcli.get_ip4_from_id(cn[0]))

        print ("create virtual if ap0 for access point ")
        if not iw.create_virtual_if (parent_if=client_ifname, virtual_if=ACCESS_POINT_NETIF, if_type="__ap"):
            res = False
            return (False)

        time.sleep(5)


        ifdetails = nmcli.get_if_details (client_ifname)
        condetails = nmcli.get_cnx_details (wifi_id)
        iwdetails = iw.if_detail (client_ifname)

        channel = self.get_channel_from_iw_info (iwdetails)


        time.sleep (10)


        AP_id = AP_ssid + "-" + ACCESS_POINT_NETIF
        nmcli.create_ap_connection(ifname= ACCESS_POINT_NETIF,
            id= AP_id, ssid=AP_ssid,
            pwd=AP_pwd,
            channel=channel)

        time.sleep (5)
        # display connection list after creation
        cnxs = nmcli.list_connexions()
        for cn in cnxs:
            print (" ".join(cn))

    def start_wifi_client (self,
        client_ifname:str,
        client_ssid:str,
        client_pwd:str,
        client_hidden: bool
        ) -> bool:

        nmcli = NMCliProxy()

        print ("start client connexion to ", client_ssid)
        res = nmcli.create_client_connection(ifname = client_ifname,
            id = client_ssid + "-" + client_ifname,
            ssid = client_ssid,
            pwd = client_pwd,
            hidden =client_hidden
        )
        return res

    def clear_wifi_con (self):
        """
        The functions clear all wifi connections
        """
        iw = IWProxy()
        nmcli = NMCliProxy()

        wif = iw.list_if ()

        netcons = nmcli.list_connexions ()
        for cnx in netcons:
            print (cnx)

        # search for wifi client on wlan0
        for cnx in netcons:
            if cnx[-1] == "wlan0":
                nmcli.if_down (cnx[0])
                nmcli.delete (cnx[0])
            elif cnx[2] == "802-11-wireless":
                nmcli.if_down (cnx[0])
                nmcli.delete (cnx[0])

        # search for virtual ap0
        for wifi in wif:
            if wifi == ACCESS_POINT_NETIF:
                iw.delete_virtual_if (ACCESS_POINT_NETIF)




if __name__ == '__main__':
    from dotenv import dotenv_values
    import time

    def main ():

        env = dotenv_values(".env")
        print (env)

        if not 'WIFI_SSID' in env:
            print ("WIFI_SSID must be defined in .env file")
            return
        if not 'WIFI_PWD' in env:
            print ("WIFI_PWD must be defined in .env file")
            return
        if not 'WIFI_CONFIG' in env:
            print ("WIFI_CONFIG must be defined in .env file")
            return
            
        setup = WifiSetup ()

        setup.clear_wifi_con ()

        if env['WIFI_CONFIG'] == '0':
            print ("starting Wifi AP and client")
            setup.start_wifi_ap_to_client (
                client_ifname = 'wlan0',
                client_ssid = env['WIFI_SSID'],
                client_pwd = env['WIFI_PWD'],
                client_hidden = False,
                AP_ssid = "BrailleRAPAP",
                AP_pwd="1234567890",
                AP_network="10.42.0.1/24"
            )

        elif env['WIFI_CONFIG'] == '1':
            print ("starting Wifi AP ")
            setup.start_wifi_ap (
                wifi_ifname = 'wlan0',
                AP_ssid = "BrailleRAPAP",
                AP_pwd="1234567890",
                AP_network="10.42.0.1/24"
            )

        elif env['WIFI_CONFIG'] == '2':
            print ("starting Wifi Client ")
            setup.start_wifi_client (
                client_ifname = 'wlan0',
                client_ssid = env['WIFI_SSID'],
                client_pwd = env['WIFI_PWD'],
                client_hidden = False
            )

    main()
