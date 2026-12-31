"""

\file            forms.py
\brief           User management forms definition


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

# [("normal", _tr("app.theme.normal")), ("thlight", _tr("app.theme.light")), ("thdark", _tr("app.theme.dark"))]
localechoices = []

def forms_set_locale_choices (choices):
    global localechoices
    print ("forms_set_locale_choices", choices)
    localechoices = choices
    print ("forms_set_locale_choices global", localechoices)

class RegisterForm(FlaskForm):
    """
    User registration flask form

    """
    username = StringField(_tr("form.user.name"), validators=[DataRequired(), Length(3, 80)])
    password = PasswordField(_tr("form.user.password"), validators=[DataRequired(), Length(min=8)])
    confirm = PasswordField(
        _tr("form.user.confirmpassword"),
        validators=[DataRequired(), EqualTo("password", message=_tr("form.user.passwordnotmatch"))],
    )
    theme = SelectField(_tr("form.user.theme"), choices=[("normal", _tr("app.theme.normal")), ("thlight", _tr("app.theme.light")), ("thdark", _tr("app.theme.dark"))])
    print ("in registerform", localechoices)
    lang = SelectField(_tr("form.user.lang"), choices= [])
    submit = SubmitField(_tr("form.createuser"))

    def __init__(self, form, meta):
        super().__init__(form, meta=meta)
        self.lang.choices = localechoices


class UserCreateForm(FlaskForm):
    """
    User Creation flask form
    """
    username = StringField(_tr("form.user.name"), validators=[DataRequired(), Length(3, 80)])
    password = PasswordField(_tr("form.user.password"), validators=[DataRequired(), Length(min=8)])
    confirm = PasswordField(
       _tr("form.user.confirmpassword"),
        validators=[DataRequired(), EqualTo("password", message=_tr("form.user.passwordnotmatch"))],
    )
    role = SelectField(_tr("form.user.role"), choices=[("user", _tr("app.role.user")), ("admin", _tr("app.role.admin"))])
    theme = SelectField(_tr("form.user.theme"), choices=[("normal", _tr("app.theme.normal")), ("thlight", _tr("app.theme.light")), ("thdark", _tr("app.theme.dark"))])
    lang = SelectField(_tr("form.user.lang"), choices=[])
    submit = SubmitField(_tr ("create.user.register"))

    def __init__(self, form, meta):
        super().__init__(form, meta=meta)
        self.lang.choices = localechoices

class LoginForm(FlaskForm):
    """
    User login flask form

    """
    username = StringField(_tr("form.user.name"), validators=[DataRequired()])
    password = PasswordField(_tr("form.user.password"), validators=[DataRequired()])
    submit = SubmitField(_tr("form.user.login"))



class UserEditForm(FlaskForm):
    """
    profile edit flask form
    """
    username = StringField(_tr("form.user.name"), validators=[DataRequired(), Length(3, 80)])
    role = SelectField(_tr("form.user.role"), choices=[("user", _tr("app.role.user")), ("admin", _tr("app.role.admin"))])
    is_active_account = BooleanField(_tr("useredit.btn.activate"))
    new_password = PasswordField(
        _tr("useredit.pwd.message"),
        validators=[Optional(), Length(min=8)],
    )
    theme = SelectField(_tr("form.user.theme"), choices=[("normal", _tr("app.theme.normal")), ("thlight", _tr("app.theme.light")), ("thdark", _tr("app.theme.dark"))])
    lang = SelectField(_tr("form.user.lang"), choices=[])
    submit = SubmitField(_tr("app.btn.save"))

    def __init__(self, form, obj, meta):
        super().__init__(form, obj=obj, meta=meta)
        self.lang.choices = localechoices
