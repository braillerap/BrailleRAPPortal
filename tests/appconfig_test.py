import pytest
import os
from app.utils.options.appconfig import AppConfig

def test_save_config ():
    cfg = AppConfig ()

    cfg.set_path (os.path.abspath('./tests'))
    cfg.set_fname ("testcfg.json")
    print (cfg.get_path(), cfg.get_fname())

    opt = cfg.get_option ('WIFI_CLIENT_SSID')
    cfg.set_option ('WIFI_CLIENT_SSID', opt+opt)

    cfg.save ()
    assert cfg.get_option ('WIFI_CLIENT_SSID') == opt + opt

    cfg.set_option ('WIFI_CLIENT_SSID', opt)
    cfg.save ()

def test_save_load_config ():
    cfg = AppConfig ()

    cfg.load ()
    opt = cfg.get_option ('WIFI_CLIENT_SSID')
    cfg.set_option ('WIFI_CLIENT_SSID', opt+opt)

    assert cfg.get_option ('WIFI_CLIENT_SSID') == opt + opt

    cfg.load ()

    assert cfg.get_option ('WIFI_CLIENT_SSID') == opt
