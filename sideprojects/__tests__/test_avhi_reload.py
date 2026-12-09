from HostnameManager import HostnameManager
from SystemdManager import SystemdManager

def test_hostname ():

    host = HostnameManager()
    static = host.get_static_hostname()
    if len(static) < 10:
        newhostname = static + "1"
    else:
        newhostname = "plop"
    host.set_hostname (newhostname)
    test = host.get_static_hostname ()
    assert test == newhostname

def test_avahi_unit_name ():
    systemd = SystemdManager ()

    job = systemd.GetUnit ("avahi-daemon.service")
    print ("******** GetUnit *********")
    print (job)
    print ("******** GetUnit *********")

def test_avahi ():
    host = HostnameManager()
    static = host.get_static_hostname()
    host.set_hostname (static + "1")

    systemd = SystemdManager ()
    # reload is not enough to update hostname in avahi so we restart
    job = systemd.restart ("avahi-daemon.service", "replace")
    print (job)

    ## should ping new hostname to check mdns resolution
