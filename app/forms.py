from flask_wtf import FlaskForm
from flask_wtf.form import _Auto
from wtforms import BooleanField, PasswordField, SelectField, StringField, SubmitField
from wtforms.validators import DataRequired, EqualTo, Length, Optional

from app.translations.formtools import _ft, _tr





    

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
    submit = SubmitField(_tr("form.createuser"))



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
    role = SelectField("Role", choices=[("user", _tr("app.role.user")), ("admin", _tr("app.role.admin"))])
    submit = SubmitField(_tr ("create.user.register"))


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
    submit = SubmitField(_tr("app.btn.save"))
