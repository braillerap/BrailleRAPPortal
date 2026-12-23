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
            "WIFI_AP": False,
            "WIFI_AP_SSID": "BrailleRAP-AP",
            "WIFI_AP_PASSWORD": "12345678",
        }
        self.path = os.path.abspath('./')
        self.fname = OPTION_FNAME

    def get_fname (self) -> str:
        """
        return the file name to save config file
        """
        return self.fname

    def get_option (self, option:str):
        """
        return the value associated with 'option'
        """
        return self.options[option]

    def get_path (self) -> str:
        """
        return the path for saving/loading config file
        """
        return self.path

    def load (self, path =""):
        """
        load the config file from self.path/self.fname
        """
        if path == "":
            fpath = self.path + "/" + self.fname
        else:
            fpath = path + "/" + self.fname

        with open(fpath, "r", encoding="utf-8") as of:
            data = json.load(of)
            for k, v in data.items():
                if k in self.options:
                    self.options[k] = v

    def save (self, path =""):
        """
        save the config file to self.path/self.fname
        """
        if path == "":
            fpath = self.path + "/" + self.fname
        else:
            fpath = path + "/" + self.fname

        with open(fpath, "w", encoding="utf-8") as of:
            json.dump(self.options, of)

    def set_fname (self, fname:str):
        """
        return the file name to save config file
        """
        self.fname = fname

    def set_option (self, option:str, value) -> bool:
        """
        set the value associated with option
        """
        if option in self.options:
            self.options[option] = value
            return True
        return False

    def set_path (self, path:str):
        """
        set the path for saving config file
        """
        self.path = path
