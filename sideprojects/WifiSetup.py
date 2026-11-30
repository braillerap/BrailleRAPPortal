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

env = dotenv_values(".env")
print (env)

def get_channel_from_iw_info (info:[]) -> str:
    field = 'channel'
    for line in info:
        if field in line:
            if field == line[0]:
                return line[1]
    return ''

def wifi_ap_to_client ():
    iw = IWProxy()
    nmcli = NMCliProxy()

    wifi_ifname = "wlan0"
    wifi_id = ""
    wif = iw.list_if ()
    for netif in wif:
        print ("=>", netif, wifi_ifname)


    print ("start client connexion to ", env['WIFI_SSID'])
    res = nmcli.create_client_connection(ifname=wifi_ifname,
        id=env['WIFI_SSID'] + "-" + wifi_ifname,
        ssid=env['WIFI_SSID'],
        pwd = env['WIFI_PWD'],
        hidden=False
    )
    if res:
        print ("connected to ", env['WIFI_SSID'])

    cnxs = nmcli.list_connexions()
    for cn in cnxs:
        if cn[2] == "802-11-wireless":
            wifi_id = cn[0] # save wifi connection
            wifi_ifname = cn[-1]
            print (cn[0], nmcli.get_ip4_from_id(cn[0]))

    print ("create virtual if ap0 for access point ")
    if iw.create_virtual_if (parent_if="wlan0", virtual_if="ap0", if_type="__ap"):
        print ("ap0 interface created")
    else:
        print ("Error while creating interface ap0")
        return

    time.sleep(5)

    print ("get client connexion channel")
    ifdetails = nmcli.get_if_details ('wlan0')
    condetails = nmcli.get_cnx_details (wifi_id)
    iwdetails = iw.if_detail ('wlan0')

    channel = get_channel_from_iw_info (iwdetails)
    print ("found channel", channel)

    time.sleep (10)

    print ("create ap on channel", channel)
    AP_id = "BrailleRAP-AP"
    nmcli.create_ap_connection(ifname= "ap0", id= AP_id, ssid="BrailleRAP", pwd="1234567890", channel=channel)

    time.sleep (5)
    # display connection list after creation
    cnxs = nmcli.list_connexions()
    for cn in cnxs:
        print (" ".join(cn))

def clear_wifi_con ():
    """
    The functions clear all wifi connections
    """
    iw = IWProxy()
    nmcli = NMCliProxy()

    wif = iw.list_if ()
    for netif in wif:
        print ("=>", netif)

    netcons = nmcli.list_connexions ()
    for cnx in netcons:
        print (cnx)

    # search for wifi client on wlan0
    for cnx in netcons:
        if cnx[-1] == "wlan0":
            print ("delete", cnx[0])
            nmcli.if_down (cnx[0])
            nmcli.delete (cnx[0])
        elif cnx[2] == "802-11-wireless":
            print ("delete", cnx[0])
            nmcli.if_down (cnx[0])
            nmcli.delete (cnx[0])

    # search for virtual ap0
    for wifi in wif:
        if wifi == "ap0":
            iw.delete_virtual_if ("ap0")

    netcons = nmcli.list_connexions ()
    for cnx in netcons:
        print (cnx)

    wif = iw.list_if ()
    for netif in wif:
        print ("=>", netif)



if __name__ == '__main__':
    from dotenv import dotenv_values
    import time


    clear_wifi_con ()
    wifi_ap_to_client ()
