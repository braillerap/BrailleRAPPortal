from HostnameManager import HostnameManager
from AvahiManager import SystemdManager

def test_hostname ():

    host = HostnameManager()
    static = host.get_static_hostname()
    host.set_hostname (static + "1")
    test = host.get_static_hostname ()
    assert test == static + "1"

def test_avahi_unit_name ():
    systemd = SystemdManager ()

    job = systemd.GetUnit ("avahi-daemon.service")
    print ("******** GetUnit *********")
    print (job)
    print (type(job))
    print ("******** GetUnit *********")

def test_avahi ():
    host = HostnameManager()
    static = host.get_static_hostname()
    host.set_hostname (static + "1")

    systemd = SystemdManager ()
    job = systemd.Reload ("avahi-daemon.service", "replace")
    print (job)

    ## should ping new hostname to check mdns resolution
