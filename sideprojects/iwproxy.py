# -*- coding: utf-8 -*-
"""
Filename: iwproxy.py

Description:
    This module define an interface with the Linux Wireless kernel
    utility "iw".
    for reference about iw usage, please see
    https://wireless.docs.kernel.org/en/latest/en/users/documentation/iw/vif.html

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

class IWProxyError (Exception):
    """
        IWProxy exception
    """
class IWProxy:

    def create_virtual_if (self, parent_if = "wlan0", virtual_if = "ap0", if_type = "__ap") -> bool:
        """
        The method create the virtual interface "virtual_if" associated with
        the parent interface "parent_if". The type of virtual interface
        is "if_type"

        sudo iw dev wlan0 interface add ap0 type __ap
        """
        try:
            res = self.runcmd(
                "dev", parent_if,
                "interface", "add",
                virtual_if, "type",
                if_type
                )

        except IWProxyError as ex:
            print (ex)
            return False
        except Exception as ex:
            print (ex)
            return False

        return True

    def delete_virtual_if (self, virtual_if:str) -> bool:
        """
        The method delete the virtual interface "virtual_if"

        iw dev pa0 del
        """
        try:
            res = self.runcmd(
                "dev", virtual_if,
                "del"
                )

        except IWProxyError as ex:
            print (ex)
            return False
        except Exception as ex:
            print (ex)
            return False

        return True

    def if_detail (self, netif) -> []:
        """
        The method return an array of string containing interface (dev) details
        iw dev wlan0 info
        """
        infos =[]
        try:
            res = self.runcmd(
                "dev", netif,
                "info"
                )

            if res.returncode == 0:
                out = res.stdout.splitlines ()
                for line in out:
                    fields = line.expandtabs (1).strip().split(' ')

                    infos.append(fields)


        except IWProxyError as ex:
            print (ex)
            return infos
        except Exception as ex:
            print (ex)
            return infos

        return infos

    def list_if (self) -> []:
        """
        The method return a array of strings containing interface names

        iw dev
        """
        ifs = []
        try:
            res = self.runcmd(
                "dev"
                )

            if res.returncode == 0:
                out = res.stdout.splitlines ()

                for line in out:
                    if line.find ("Interface") >= 0:
                        netif = line.split(' ')[-1]
                        ifs.append(netif)

        except IWProxyError as ex:
            print (ex)

        except Exception as ex:
            print (ex)

        return ifs

    def runcmd (self, *args, Timeout=120, check=True) -> str:
        """
        The method run the system Wireless kernel utility iw in a subprocess
        """
        IWCMD = "iw"
        try:
            res = subprocess.run (
                [IWCMD, *args],
                capture_output = True,
                text = True,
                timeout = Timeout
            )
            #print (res.stdout)
            #print (res.stderr)
        except subprocess.TimeoutExpired as ex:
            print (ex)
            raise IWProxyError("No answer from iw")
        except Exception as ex:
            print (ex)
            raise IWProxyError("Error calling iw", ex)

        if check and res.returncode != 0:
            print (res.stderr)
            raise IWProxyError('iw error')

        return res

if __name__ == '__main__':
    """
    This script is the first test for the IWProxy class.
    Be aware that the script build and delete wifi interface to
    test some iw features like connecting a wifi client or
    creating an access point. The ethernet eth0 is never manipulated
    by the script.
    This script need root privileges to run (needed to create and delete
    network interface)
    This script need a .env file (not tracked in git) to define some variable,
    like ssid or password.
    """
    from dotenv import dotenv_values
    import time


    iw = IWProxy()

    env = dotenv_values(".env")
    print (env)

    print ("*** List wlan interfaces ***")
    wif = iw.list_if ()
    for netif in wif:
        print ("=>", netif)

    if "ap0" in wif:
        print ("*** Delete AP interface ***")
        if iw.delete_virtual_if ("ap0"):
            print ("AP interface deleted")
        else:
            print ("Error while deleting interface")
    print ("")

    print ("*** Creating AP if ***")
    if iw.create_virtual_if (parent_if="wlan0", virtual_if="ap0", if_type="__ap"):
        print ("New interface created")
    else:
        print ("Error while creating interface")

    wif = iw.list_if ()
    for netif in wif:
        print ("=>", netif)
