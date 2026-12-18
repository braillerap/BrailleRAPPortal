import pytest
from app.translations.locales import localei18n

def test_locales ():
    loc = localei18n()

    assert loc != None

def test_locales_translation ():
    """
    test Translation util
    """
    locale = localei18n ()
    locale.set_locale ('en')
    

    data = locale.get_string ('portal.name')
    print (data)
    assert data == "BrailleRAP Portal"

    locale.set_locale ('fr')

    data = locale.get_string ('portal.name')
    print (data)
    assert data == "Portail BrailleRAP"