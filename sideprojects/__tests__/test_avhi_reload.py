from HostnameManager import HostnameManager
from AvahiManager import SystemdManager

def test_hostname ():

    host = HostnameManager()
    static = host.get_static_hostname()
    host.set_hostname (static + "1")
    test = host.get_host_name ()
    assert test == static + "1"

def test_avahi ():
    host = HostnameManager()
    static = host.get_static_hostname()
    host.set_hostname (static + "1")

    systemd = SystemdManager ()
    job = systemd.Reload ("avahi", "")
    print (job)

    ## should ping new hostname to check mdns resolution
