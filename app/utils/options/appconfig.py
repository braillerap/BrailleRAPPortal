import os
import json

OPTION_FNAME = "brapportal.json"

class AppConfig:
    def __init__ (self):
        self.options = {
            "NETWORK_ENABLE": True,
            "WIFI_CLIENT": False,
            "WIFI_CLIENT_SSID": "awifinetwork",
            "WIFI_CLIENT_PASSWORD": "password",
            "WIFI_CLIENT_HIDDEN": False,
            "WIFI_AP": False,
            "WIFI_AP_SSID": "BrailleRAP-AP",
            "WIFI_AP_PASSWORD": "12345678",
            "GUEST_ALLOW_REGISTER":False,
            "DEFAULT_THEME": "Normal"
        }
        self.path = os.path.abspath('./')
        self.fname = OPTION_FNAME
        self.needsave = False

    def get_fname (self) -> str:
        return self.fname


    def get_option (self, option:str):
        return self.options[option]

    def get_path (self) -> str:
        return self.path
        
    def is_needsave (self):
        return self.needsave

    def load (self, path =""):
        if path == "":
            fpath = self.path + "/" + self.fname
        else:
            fpath = path + "/" + self.fname

        with open(fpath, "r", encoding="utf-8") as of:
            data = json.load(of)
            for k, v in data.items():
                if k in self.options:
                    self.options[k] = v

        self.needsave = False

    def save (self, path =""):
        if path == "":
            fpath = self.path + "/" + OPTION_FNAME
        else:
            fpath = path + "/" + OPTION_FNAME

        with open(fpath, "w", encoding="utf-8") as of:
            json.dump(self.options, of)

        self.needsave = False

    def set_fname (self, fname:str):
        self.fname = fname

    def set_path (self, path:str):
        self.path = path

    def set_option (self, option:str, value) -> bool:
        if option in self.options:
            if self.options[option] != value:
                self.needsave = True

            self.options[option] = value
            return True

        return False
