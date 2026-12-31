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

def test_wtf_choice ():
    locale = localei18n ()
    locale.set_locale ('en')

    choices = locale.get_wtf_schema ()

    assert len(choices) > 1

def test_locale_schema ():
    locale = localei18n ()
    locale.set_locale ('en')

    langs = locale.get_locale_schema ()

    assert len(langs) > 1
