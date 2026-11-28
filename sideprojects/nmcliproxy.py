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
            print ("wifi creation", args)
            if pwd:
                args += ["password", pwd]
            if hidden:
                args += ["hidden", "yes"]
            print ("wifi creation", args)

            # ensure wifi is on
            self.runcmd("radio", "wifi", "on")

            # scan available wifi hotspot
            self.runcmd("device", "wifi", "rescan", "ifname", ifname)

            # try to connect
            print ("wifi creation", args)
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

    def delete(self, id: str) -> bool:
        """
        Delete the connection identified by id
        """
        if self.is_exist(id):
            res = self.runcmd("connection", "delete", "id", id)
            if res.returncode == 0:
                return True

        return False

    def get_ip4_from_id (self, id: str) -> []:
        """
        Return a string containing the IP V4 address assotiated with the
        connexion identified by id
        """
        ip = []
        try:
            res = self.runcmd("-t", "-g", "IP4.ADDRESS", "connection", "show", "id", id)
            clist = self.parse_result_array(res.stdout)
            for ipadr in clist:
                ip.append (ipadr)
        except Exception as ex:
            print (ex)

        return ip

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

    def if_down(self, id: str) -> bool:
        """
        Disable the connection identied by id (ifdown)
        """
        try:
            result = self.runcmd("connection", "down", "id", id)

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
            result = self.runcmd("connection", "up", "id", id)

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

    def runcmd (self, *args, Timeout=120, check=False) -> str:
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

    from dotenv import dotenv_values

    def print_connexions_list (cnxs):
        for cn in cnxs:
            print (cn[0], ":Exist" if nmcli.is_exist(cn[0]) else ":Unknown")
            print (cn[0], ":UP" if nmcli.is_up(cn[0]) else ":Down")

    nmcli = NMCliProxy()

    env = dotenv_values(".env")
    print (env)
    if "WIFI_SSID" not in env:
        print ("WIFI_SSID not defined in .env file")
    if "WIFI_PWD" not in env:
        print ("WIFI_PWD not defined in .env file")

    cnxs = nmcli.list_connexions()
    wifi = ""
    wifi_ifname = ""
    print_connexions_list (cnxs)

    #search for wifi
    for cn in cnxs:
        if cn[2] == "802-11-wireless":
            wifi = cn[0] # save wifi connection
            wifi_ifname = cn[-1]
            print (cn[0], nmcli.get_ip4_from_id(cn[0]))


    print ("bidon", ":Exist" if nmcli.is_exist("bidon") else ":Unknown")

    # try to disable wifi => eth0 connexion needed for terminal
    # need root privilege
    print ("disable wifi", "=>Down" if nmcli.if_down(wifi) else "=>Error")
    print (wifi, ":UP" if nmcli.is_up(wifi) else ":Down")
    print ("enable wifi", "=>UP" if nmcli.if_up(wifi) else "=>Error")
    print (wifi, ":UP" if nmcli.is_up(wifi) else ":Down")

    # try to delete the wifi connexion
    if nmcli.delete (wifi):
        print ("wifi cnx deleted")
    else:
        print ("wifi cnx delete error")

    # display connection list after deletion
    cnxs = nmcli.list_connexions()
    print_connexions_list (cnxs)

    #create wifi connexion
    #ifname: str, id: str, ssid: str, pwd: str,
    #hidden: bool
    res = nmcli.create_client_connection(ifname=wifi_ifname,
        id=env['WIFI_SSID'] + "-" + wifi_ifname,
        ssid=env['WIFI_SSID'],
        pwd = env['WIFI_PWD'],
        hidden=False
    )
    if res:
        print ("wifi connection created")
    else:
        print ("wifi connection error")

    # display connection list after creation
    cnxs = nmcli.list_connexions()
    print_connexions_list (cnxs)
