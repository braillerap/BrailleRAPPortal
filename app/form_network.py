"""

\file            form_network.py
\brief           Network management form definition


Permission is hereby granted, free of charge, to any person
obtaining a copy of this software and associated documentation
files (the "Software"), to deal in the Software without restriction,
including without limitation the rights to use, copy, modify, merge,
publish, distribute, sublicense, and/or sell copies of the Software,
and to permit persons to whom the Software is furnished to do so,
subject to the following conditions:

The above copyright notice and this permission notice shall be
included in all copies or substantial portions of the Software.

THE SOFTWARE IS LICENSED UNDER
                GNU GENERAL PUBLIC LICENSE
                    Version 3, 29 June 2007

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES
OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE
AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT
HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY,
WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR
OTHER DEALINGS IN THE SOFTWARE.

This file is part of BrailleRAPPortal software.

SPDX-FileCopyrightText: 2026 Stephane GODIN <stephane@braillerap.org>

SPDX-License-Identifier: GPL-3.0

"""

from flask_wtf import FlaskForm
from flask_wtf.form import _Auto
from wtforms import BooleanField, PasswordField, SelectField, StringField, SubmitField
from wtforms.validators import DataRequired, EqualTo, Length, Optional

from app.translations.formtools import _ft, _tr


class NetworkForm(FlaskForm):
    """
    Network configuration flask form

    """
    hostname = StringField(_tr("form.hostname"), validators=[DataRequired()])
    wifi_client = BooleanField(_tr("form.wificlient.enable"))

    wifi_ssid = StringField(_tr("form.wifissid"), validators=[DataRequired()])
    wifi_pwd = PasswordField(_tr("form.wifipwd"), validators=[DataRequired()])

    wifi_ap = BooleanField(_tr("form.wifiap.enable"))
    wifi_apname = StringField(_tr("form.wifiap.name"), validators=[DataRequired()])
    wifi_appwd = PasswordField(_tr("form.wifiap.pwd"), validators=[DataRequired()])

    submit = SubmitField(_tr("app.btn.save"))
