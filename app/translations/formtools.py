
from app.translations.locales import localei18n
localei18:localei18n = None

def forms_set_localei18 (localei18t:localei18n):
    global localei18

    localei18 = localei18t

def _ft (key:str) -> str:
    return localei18.get_string (key) if localei18 != None else key

class _tr ():
    def __init__(self, key:str):    
        self.key = key


    def __str__(self) -> str:
        return _ft(self.key)

class Translatori18 ():
    def __init__(self, key, localei18, codelocale):
        self.localei18 = localei18
        self.codelocale = codelocale
        self.key = key

    def __str__(self):
        print ("constructing", key, codelocale)
        return self.key    