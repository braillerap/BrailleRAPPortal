import platform
import time

if platform.system() == "Linux":
    from HostnameManager import HostnameManager
    from SystemdManager import SystemdManager

def t_hostname ():

    host = HostnameManager()
    static = host.get_static_hostname()
    if len(static) < 10:
        newhostname = static + "1"
    else:
        newhostname = "plop"
    host.set_hostname (newhostname)
    test = host.get_static_hostname ()
    assert test == newhostname

    host.set_hostname (static)
    test = host.get_static_hostname ()
    assert test == static
    
def t_avahi_unit_name ():
    systemd = SystemdManager ()

    job = systemd.GetUnit ("avahi-daemon.service")
    print ("******** GetUnit *********")
    print (job)
    print ("**************************")

def t_avahi ():
    host = HostnameManager()
    static = host.get_static_hostname()
    host.set_hostname (static + "1")

    systemd = SystemdManager ()
    # reload is not enough to update hostname in avahi so we restart
    job = systemd.restart ("avahi-daemon.service", "replace")
    print (job)

    ## should ping new hostname to check mdns resolution
    
    time.sleep(1)
    host.set_hostname (static)
    job = systemd.restart ("avahi-daemon.service", "replace")

def test_manager_avahi ():
    
    if platform.system() == "Linux":
        t_avahi ()
        t_avahi_unit_name ()
        t_hostname ()