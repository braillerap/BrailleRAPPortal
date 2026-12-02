# -*- coding: utf-8 -*-
"""
Filename: nmcliproxy.py

Description:
    This module define an interface with the Linux NetworkManager using the
    command line interface "nmcli".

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

import os
import shutil
import subprocess

class NMCliProxyError (Exception):
    """
        NMCliProxy exception
    """

class NMCliProxy:

    def create_client_connection(self, ifname: str, id: str, ssid: str, pwd: str,
        hidden: bool, timeout=30):
        """
        Create a new connection as wifi client

        nmcli cheatsheet:
        sudo nmcli device wifi connect "SSID" password "PASSWORD"
        sudo nmcli device wifi connect "SSID" password "PASSWORD" hidden yes
        """

        try:
            args = ["device", "wifi", "connect", ssid,
                    "ifname", ifname, "name", id]

            if pwd:
                args += ["password", pwd]
            if hidden:
                args += ["hidden", "yes"]

            # ensure wifi is on
            self.runcmd("radio", "wifi", "on")

            # scan available wifi hotspot (refresh)
            self.runcmd("device", "wifi", "rescan", "ifname", ifname)

            # try to connect
            res = self.runcmd(*args, Timeout=timeout)
            if res.returncode == 0:
                return True

            print ("wifi creation failed")
            print (res.stdout)
            print (res.stderr)

            return False
        except Exception as ex:
            print ("Exception in create_client_connection", ex)


        return False

    def create_ap_connection (self, ifname: str, id: str, ssid: str, pwd: str, channel : str) -> bool:
        """
        Create a new connection as wifi Access Point
        """

        try:
            # build ap network interface
            res = self.runcmd("connection", "add", "type", "wifi",
                          "ifname", ifname, "con-name", id,
                          "autoconnect", "no", "ssid", ssid)
        except Exception as ex:
            print (ex)

        try:
            # configure ap interface
            res = self.runcmd(
                "connection", "modify", "id", id,
                "802-11-wireless.ssid", ssid,
                "802-11-wireless.mode", "ap",
                "802-11-wireless.band", "bg",
                "802-11-wireless.channel", channel,
                "802-11-wireless-security.key-mgmt", "wpa-psk",
                "802-11-wireless-security.proto", "rsn",
                "802-11-wireless-security.pairwise", "ccmp",
                "802-11-wireless-security.group", "ccmp",
                "802-11-wireless-security.proto", "rsn",
                "802-11-wireless-security.pmf", "1",
                "802-11-wireless-security.psk", pwd,
                "ipv4.method", "shared",            # DHCP + NAT ?
                "ipv4.addresses", "10.42.0.1/24",   # todo: set in parameters
                "ipv6.method", "disabled",
            )

        except Exception as ex:
            print (ex)

        try:
            # start the access point
            res = self.runcmd("con", "up", id)

        except Exception as ex:
            print (ex)
            return False

        return True

    def dev_if_list (self) -> []:
        """
        List available network interface

        nmcli -t device
        """

        iflist = []
        try:
            res = self.runcmd("-t", "device")
            iflist = self.parse_result_array(res.stdout)

        except Exception as ex:
            print (ex)

        return iflist

    def dev_wifi_list (self) -> []:
        """
        List available wifi network.

        nmcli -t device wifi list
        """

        wlist = []
        try:
            res = self.runcmd("-t", "device", "wifi", "list")
            wlist = self.parse_result_array(res.stdout)

        except Exception as ex:
            print (ex)

        return wlist

    def delete(self, id: str) -> bool:
        """
        Delete the connection identified by id
        """
        if self.is_exist(id):
            res = self.runcmd("con", "delete", "id", id)
            if res.returncode == 0:
                return True

        return False

    def get_cnx_details (self, id: str) ->[]:
        """
        Return a string containing the details of the network connexion
        identified by id
        """
        clist = []
        try:
            res = self.runcmd("-t", "con", "show", id)
            if res.returncode == 0:
                properties = self.parse_result_array(res.stdout)
                for property in properties:
                    clist.append (property)
        except Exception as ex:
            print (ex)
            return clist
        return clist

    def get_ip4_from_id (self, id: str) -> []:
        """
        Return a array of string containing all IP V4 address assotiated with the
        connexion identified by id
        """
        ip = []
        try:
            res = self.runcmd("-t", "-g", "IP4.ADDRESS", "connection", "show", "id", id)
            if res.returncode == 0:
                clist = self.parse_result_array(res.stdout)
                for ipadr in clist:
                    ip.append (ipadr)
        except Exception as ex:
            print (ex)

        return ip

    def get_if_details (self, netif: str) ->[]:
        """
        Return a string containing the details of the network interface
        identified by netif
        """
        clist = []
        try:
            res = self.runcmd("-t", "device", "show", netif)
            if res.returncode == 0:
                properties = self.parse_result_array(res.stdout)
                for property in properties:
                    clist.append (property)
        except Exception as ex:
            return clist
        return clist

    def select_lowest_signal_channel (self, neighbour:{}) -> int:
        """
        The method return the channel with less power in it: "neighbour"
        dict of available channels with power from present wifi network
        {1:[5,25,30],6:[25,8],11:[0]} => return 11 (empty channel)
        """
        noise = {}
        for c in neighbour:
            noise[c] = max(neighbour[c])
            best = c
        minpower = noise[c]

        for c in noise:
            if noise[c] < minpower:
                best = c
                minpower = noise[c]

        return best

    def guess_channel_for_ap (self) -> str:
        """
        The function scan available wifi  network and compute the least
        busy channel
        """
        defaultchannel = [1,6,11]
        neighbour = {}
        bestchannel = -1

        wnets = self.dev_wifi_list()

        for wnet in wnets:
            if len(wnet) > 5:
                try:
                    chan = int(wnet[-5])
                    power = int(wnet[-3])
                except Exception as ex:
                    print (ex)
                    continue
                if not chan in neighbour:
                    neighbour[chan] = [power]
                else:
                    neighbour[chan].append(power)

        for c in defaultchannel:
            if c not in neighbour:
                #neighbour[c] = [0]
                bestchannel = c # prefer the empty channel

        if bestchannel < 0:
            # all defaut are occupied
            # select the one with lowest level
            bestchannel = self.select_lowest_signal_channel(neighbour)



        return str(bestchannel)

    def list_connexions (self) -> []:
        """
        List all connections in NetworkManager. Return an array of connections,
        each connections is an array of string fields
        """
        clist = []
        try:
            res = self.runcmd("-t", "connection", "show")
            clist = self.parse_result_array(res.stdout)

        except Exception as ex:
            print (ex)
            return clist
        return clist

    def list_if (self) -> []:
        """
        List all network interface configured in NetworkManager. Return an array of
        interface, each interface is an array of string fields
        """
        clist = []

        try:
            res = self.runcmd("-t", "device", "status")
            clist = self.parse_result_array(res.stdout)

        except Exception as ex:
            print (ex)
            return clist
        return clist


    def if_down(self, id: str) -> bool:
        """
        Disable the connection identied by id (ifdown)
        """
        try:
            result = self.runcmd("con", "down", "id", id)

            # it seem there is a bug in nmcli which always return 0 and
            # error message is in stdout
            #print (result.stderr)
            #print (result)
            #if result.returncode == 0:
            #    return True
            if not self.is_up(id):
                return True

            return False

        except Exception as ex:
            print (ex)

        return False

    def if_up(self, id: str) -> bool:
        """
        Disable the connection identied by id (ifdown)
        """
        try:
            result = self.runcmd("con", "up", "id", id)

            if result.returncode == 0:
                return True

            return False

        except Exception as ex:
            print (ex)

        return False

    def if_reset (self, ifname:str) -> bool:
        """
        Restart network interface identified by ifname
        """

        try:
            result = self.runcmd("device", "disconnect", ifname)
            if result.returncode != 0:
                return False

            result = self.runcmd("device", "connect", ifname)
            # it seem there is a bug in nmcli which always return 0 and
            # error message is in stdout
            #print (result.stderr)
            #print (result)
            if result.returncode == 0:
                return True

            return False

        except Exception as ex:
            print (ex)

        return False

    def is_exist(self, id:str) -> bool:
        """
        Return True if the connection identified by id exist in
        system configuration
        """
        result = self.runcmd("connection", "show", "id", id,
                         check=False)

        return result.returncode == 0



    def is_up(self, id:str) -> bool:
        """
        Return true if the connection identified by id is connected (active)

        """
        try:
            result = self.runcmd("-t", "-f", "GENERAL.STATE",
                           "connection", "show", "id", id)

            return result.stdout.strip().endswith(":activated")
        except Exception as ex:
            print (ex)
            return False
        return False

    def parse_result_array (self, nmcli_output:str)->[]:
        """
        The method parse the returning string of nmcli to build an array of
        outputed line. Each line is splited by the ":"
        separator (nmcli option -t)
        """
        result = []
        res = nmcli_output.splitlines()
        for line in res:
            elms = line.split(':')
            result.append (elms)
        return result

    def rawcmd (self, *args, Timeout=120) -> subprocess.CompletedProcess:
        """
        The method run the system network manager nmcli in a subprocess
        and print stdout and stderr capture
        for debug purpose only

        """
        NMCLICMD = "nmcli"

        res = subprocess.run (
                [NMCLICMD, *args],
                capture_output = True,
                text = True,
                timeout = Timeout
            )
        print (res.stdout)
        print (res.stderr)
        print (res)
        return res

    def runcmd (self, *args, Timeout=120, check=False) -> subprocess.CompletedProcess:
        """
        The method run the system network manager nmcli in a subprocess
        """
        NMCLICMD = "nmcli"
        try:
            res = subprocess.run (
                [NMCLICMD, *args],
                capture_output = True,
                text = True,
                timeout = Timeout
            )

        except subprocess.TimeoutExpired as ex:
            print (ex)
            raise NMCliProxyError("No answer from nmcli")
        except Exception as ex:
            print (ex)
            raise NMCliProxyError("Error calling nmcli", ex)

        if check and res.returncode != 0:
            print (res.stderr)
            raise NMCliProxyError('nmcli error')

        return res




if __name__ == '__main__':
    """
    This script is the first test for the NMCliProxy class.
    Be aware that the script build and delete wifi interface to
    test some nmcli features like connecting a wifi client or
    creating an access point. The ethernet eth0 is never manipulated
    by the script.
    This script need root privileges to run (needed to create and delete
    network interface)
    This script need a .env file (not tracked in git) to define some variable,
    like ssid or password.
    """
    from dotenv import dotenv_values
    import time

    def print_connexions_list (cnxs):
        print ("#" * 80)
        for cn in cnxs:
            print ([c for c in cn], ":", "Exist" if nmcli.is_exist(cn[0]) else "Unknown")
            print ([c for c in cn], ":", "UP" if nmcli.is_up(cn[0]) else "Down")
        print ("#" * 80)

    nmcli = NMCliProxy()

    env = dotenv_values(".env")
    print (env)
    if "WIFI_SSID" not in env:
        print ("WIFI_SSID not defined in .env file")
    if "WIFI_PWD" not in env:
        print ("WIFI_PWD not defined in .env file")

    print ("")
    print ("*** Display available interface ***")
    ifs = nmcli.list_if ()
    for net_if in ifs:
        print ([field for field in net_if])

    print ("")

    cnxs = nmcli.list_connexions()
    wifi = ""
    wifi_ifname = ""
    print_connexions_list (cnxs)
    print ('')

    #search for wifi
    print ("*** Check get_ip4_from_id() on wifi interface ***")
    for cn in cnxs:
        if cn[2] == "802-11-wireless":
            wifi = cn[0] # save wifi connection
            wifi_ifname = cn[-1]
            print (cn[0], nmcli.get_ip4_from_id(cn[0]))
    print ('')
    if wifi == '' or wifi_ifname == '':
        print ("*** Create a test wifi interface ***")
        res = nmcli.create_client_connection(ifname="wlan0",
            id=env['WIFI_SSID'] + "-" + "wlan0",
            ssid=env['WIFI_SSID'],
            pwd = env['WIFI_PWD'],
            hidden=False
        )
        if res:
            print ("wifi connection", env['WIFI_SSID'],  "created")
            wifi = env['WIFI_SSID'] + "-" + "wlan0"
            wifi_ifname = 'wlan0'
        else:
            print ("wifi connection", env['WIFI_SSID'], "error on creation")
            exit(1)
        print ('')

    print ("*** Check is_exist() on unknown interface ***")
    print ("bidon", ":Exist" if nmcli.is_exist("bidon") else ":Unknown")
    print ('')

    # try to disable wifi => eth0 connexion needed for terminal
    # need root privilege
    print ("*** Check if_down() / if_up() on wifi interface ***")
    print ("disable wifi on ", wifi, "=>OK" if nmcli.if_down(wifi) else "=>Error")
    print (wifi, ":UP" if nmcli.is_up(wifi) else ":Down")
    print ("enable wifi on", wifi, "=>OK" if nmcli.if_up(wifi) else "=>Error")
    print (wifi, ":UP" if nmcli.is_up(wifi) else ":Down")
    print ('')


    # try to delete the wifi connexion
    print ("*** Check delete() on wifi interface ***")
    if nmcli.delete (wifi):
        print ("wifi cnx ",wifi , "deleted")
    else:
        print ("wifi cnx delete error on ", wifi)
    print ('')

    # display connection list after deletion
    cnxs = nmcli.list_connexions()
    print_connexions_list (cnxs)
    print ('')

    #create wifi connexion
    #ifname: str, id: str, ssid: str, pwd: str,
    #hidden: bool
    print ("*** Check create_client_connection() on wifi interface ***")
    res = nmcli.create_client_connection(ifname=wifi_ifname,
        id=env['WIFI_SSID'] + "-" + wifi_ifname,
        ssid=env['WIFI_SSID'],
        pwd = env['WIFI_PWD'],
        hidden=False
    )
    if res:
        print ("wifi connection", env['WIFI_SSID'],  "created")
    else:
        print ("wifi connection", env['WIFI_SSID'], "error on creation")
    print ('')

    # display connection list after creation
    cnxs = nmcli.list_connexions()
    print_connexions_list (cnxs)


    # disable and delete wifi client
    nmcli.if_down (wifi)
    nmcli.delete (wifi)

    #create wifi AP
    #create_ap_connection (self, ifname: str, id: str, ssid: str, pwd: str, channel : str):
    print ("*** Check create_ap_connection() on wifi interface ***")
    AP_id = "BrailleRAP-AP"
    nmcli.create_ap_connection(ifname= wifi_ifname, id= AP_id, ssid="BrailleRAP", pwd="1234567890", channel="6")

    time.sleep (5)
    # display connection list after creation
    cnxs = nmcli.list_connexions()
    print_connexions_list (cnxs)

    print ("*** delete AP  ***")
    nmcli.if_down (AP_id)
    nmcli.delete (AP_id)



    cnxs = nmcli.list_connexions()
    print_connexions_list (cnxs)
    print ("")

    time.sleep (5)

    print ("*** Reset", wifi_ifname,  "***")
    nmcli.if_reset (wifi_ifname)

    time.sleep (5)

    print ("*** Available wifi network to join***")
    wavail = nmcli.dev_wifi_list()
    for wifi in wavail:
        print ([field for field in wifi])

    print ("*** Check create_client_connection() on wifi interface ***")
    res = nmcli.create_client_connection(ifname=wifi_ifname,
        id=env['WIFI_SSID'] + "-" + wifi_ifname,
        ssid=env['WIFI_SSID'],
        pwd = env['WIFI_PWD'],
        hidden=False
    )




    if res:
        print ("wifi connection", env['WIFI_SSID'],  "created")
    else:
        print ("wifi connection", env['WIFI_SSID'], "error on creation")
    print ('')
