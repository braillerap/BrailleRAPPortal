import platform

if platform.system() == "Linux":
    from nmcliproxy import NMCliProxy, NMCliProxyError

def t_guess_channel ():
    nmcli = NMCliProxy ()

    wnets = nmcli.dev_wifi_list()
    best = nmcli.guess_channel_for_ap ()

    print ("")
    for net in wnets:
        print (" ".join(net))
    print ("=> best", best)

def t_select_lowest_signal_channel1 ():
    nmcli = NMCliProxy ()

    neighbour = {1:[0], 6:[85]}
    best = nmcli.select_lowest_signal_channel (neighbour)
    print (neighbour, "best:", best)
    assert best == 1

    neighbour = {1:[60], 6:[85], 11:[5]}
    best = nmcli.select_lowest_signal_channel (neighbour)
    print (neighbour, "best:", best)
    assert best == 11

    neighbour = {1:[10,5,60], 6:[85], 11:[5,4,3,2,1]}
    best = nmcli.select_lowest_signal_channel (neighbour)
    print (neighbour, "best:", best)
    assert best == 11

    neighbour = {1:[10,5,40], 6:[25,28,85], 11:[5,4,3,2,1,75]}
    best = nmcli.select_lowest_signal_channel (neighbour)
    print (neighbour, "best:", best)
    assert best == 1

    neighbour = {1:[10,5,60], 6:[25,28,40], 11:[50,4,3,2,1]}
    best = nmcli.select_lowest_signal_channel (neighbour)
    print (neighbour, "best:", best)
    assert best == 6

def test_wifi_manager ():
    if platform.system() == "Linux":
        t_guess_channel ()
        t_select_lowest_signal_channel1 ()
