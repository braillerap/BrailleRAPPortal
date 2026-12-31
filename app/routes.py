"""

\file            routes.py
\brief           Routes definition for the flask application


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

import os
import json
import sys
import serial.tools.list_ports
from functools import wraps
from app import app
from app.local_if import PrintStatus, SerialPrint
from app.translations.locales import localei18n
from dotenv import dotenv_values

from flask import render_template, flash, redirect, url_for, send_from_directory, request, abort
from flask_login import (
    current_user,
    login_required,
    login_user,
    logout_user,
)
from app.forms import LoginForm, RegisterForm, UserCreateForm, UserEditForm, forms_set_locale_choices
from app.form_network import NetworkForm
from app.translations.formtools import forms_set_localei18
from app.utils.ListProcess import ListProcess, SystemInfo
from app.utils.options.appconfig import AppConfig
from app.database.models import db, login_manager, User, AppOption, USER_ROLE, ADMIN_ROLE
from app.networkmanager import NetworkManager

# main app user option for desktop braillerap
desktop_app_options = {
    "comport": "COM1",
    "brailletbl": "70",
    "lang": "en",
    "Paper": {"width": 210, "height": 297, "usablewidth": 190, "usableheight": 250},
    "stepvectormm": 2.4,
    "SvgInterpol":False,
    "ZigZagBloc":False,
    "Optimbloc":False,
    "OptimLevel":0,
    "Speed":6000,
    "Accel":1500,
    "VectorIndex":0,
    "VectorSteps":[
        {"name":"Paper", "step":2.4, "lock":True},
        {"name":"Aluminum Can", "step":1.8, "lock":True}
    ],
    "PaperUsableSize":[
        {"name":"A4 (BrailleRAP XL)","width":210, "height":250, "lock":True},
        {"name":"A3 (BrailleRAP XL)","width":297, "height":420-47, "lock":True},
        {"name":"A4 (BrailleRAP)","width":190, "height":250, "lock":True}
    ],
    "PaperSize":[
        { "name": "A4 (BrailleRAP)", "width": 210, "height": 297 , "lock":True},
        { "name": "A3 (BrailleRAP XL)", "width": 297, "height": 420 , "lock":True}

    ],
    "SizeIndex":0,
    "UsableSizeIndex":0,
    "louisfilecheck":""
}

# runtime option to automate some actions
desktop_run_options = {
    "path_patterns": "",
    "path_svg": "",
    "direct_print": "",
}

# runtime option for accessbrap
access_app_options = {
    "comport": "COM1",
    "nbcol": "31",
    "nbline": "24",
    "linespacing": "0",
    "brailletbl": "81",
    "lang": "",
    "theme": "light",
    "xmax":"200",
    "orientation":"0",
    "offsetx":"1",
    "offsety":"2.5",
    "fast":0,
    "louisfilecheck":"",
    "backtranslation":"back",
    "brailleblackalign":"guess",
    "braillerender":"black",
    "pagenumbering":"0"
}

openstreet_app_options = {

    "lang": "en",
    "osmiso639": "fr",
    "focuspolicy":False,
    "accesskey":False,
    "theme":"normal"
}

desktopbrap_service = "desktopbraillerap"
accessbrap_service = "accessbraillerap"
openstreet_service = "openstreettouch"

print ("##################### SYS PATH ################")
#add python osm processing to python path
osmpath = os.path.abspath('./reactapp/OpenStreetTouch/')
sys.path.insert (0, osmpath)
for p in sys.path:
    print (p)
print ("###############################################")

#import osm processing module
from app.osmbridge import OSMBridge

#create locales utility
localei18 = localei18n ()

localei18.set_locale ('en') # TODO: temporary set local waiting for app config

forms_set_localei18(localei18)
forms_set_locale_choices(localei18.get_wtf_schema())

#load app options
appconfig = AppConfig ()
try:
    appconfig.load ()
except Exception as ex:
    print (ex)

try:
    appconfig.save ()
except Exception as ex:
    print (ex)


##########################################################
# test CAIRO availability
###########################################################
cairosvg_available = False
try:
    from cairosvg import svg2png
    cairosvg_available = True
except:
    print ("cairosvg not available")

# global interface to Serial (BrailleRAP)
local_ifx = SerialPrint ()

# global interface to openstreetmap and processing
osmbridge = OSMBridge ()

# global interface to network management (debian linux only)
netmanager = NetworkManager (appconfig.get_option("NETWORK_ENABLE"))
if netmanager.wait_sdbus (20) == False:
    print ("SDBus init error")

##########################################################
# set network configuration
##########################################################
if 'NETWORK_PERSISTENT_DISABLE' not in dotenv_values(".env") and appconfig.get_option("NETWORK_ENABLE"):
    netmanager.apply_wifi_setting (
    appconfig.get_option ('WIFI_CLIENT'),
        "wlan0",
        appconfig.get_option ('WIFI_CLIENT_SSID'),
        appconfig.get_option ('WIFI_CLIENT_PASSWORD'),
        appconfig.get_option ('WIFI_CLIENT_HIDDEN'),
        appconfig.get_option ('WIFI_AP'),
        appconfig.get_option ('WIFI_AP_SSID'),
        appconfig.get_option ('WIFI_AP_PASSWORD'),
        "10.42.0.1/24"
        )

#
# Init flask app
#

# config secret for csrf flask form protection
app.config['SECRET_KEY'] = dotenv_values(".env")["SECRET_KEY"]

db.init_app(app)
login_manager.init_app(app)
login_manager.login_view = "page_login"
login_manager.login_message = localei18.get_string("app.mustlogin")

#
# Create DB if empty
#
with app.app_context():
        db.create_all()

#
# Define some tools
#
def get_parameter_fname (service):
    return app.static_folder + "/param/" + service + ".json"

def save_parameters(service, paramdict):
        """Save parameters in local json file"""
        try:
            fpath = get_parameter_fname(service)
            with open(fpath, "w", encoding="utf-8") as of:
                json.dump(paramdict, of)

            # db.session.add(user)
            #        db.session.commit()
        except Exception as e:
            print(e)

##########################################################
# USER MANAGEMENT
##########################################################
@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

def admin_required(view_func):
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            abort(403)
        return view_func(*args, **kwargs)
    return wrapped

#
# Web app endpoint for /login. Display a login page where user can enter login and password.
#
@app.route("/login", methods=["GET", "POST"])
def page_login():
    if current_user.is_authenticated:
        return redirect(url_for("page_index"))

    form = LoginForm(request.form, meta={'locales': [localei18.get_locale()]})

    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data.strip()).first()
        if user is None or not user.check_password(form.password.data):
            flash("Incorrect login /password .", "error")
        elif not user.is_active_account:
            flash("User is not active.", "error")
        else:
            login_user(user)
            flash(f"Bienvenue, {user.username} !", "success")
            next_page = request.args.get("next")
            return redirect(next_page or url_for("page_index"))

    allowregister = False
    if appconfig.get_option('GUEST_ALLOW_REGISTER'):
        allowregister = True
    if User.query.count() == 0:
        allowregister = True
    return render_template("login.html", theme=appconfig.get_option("DEFAULT_THEME"), form=form, locale=localei18, register=allowregister)

@app.route("/logout")
@login_required
def page_logout():
    logout_user()
    flash("You have been logged out.", "success")
    return redirect(url_for("page_login"))

@app.route("/register", methods=["GET", "POST"])
def page_register():
    if current_user.is_authenticated:
        return redirect(url_for("page_index"))

    if current_user:
        localei18.set_locale(current_user.lang)

    #redirect to login if guest registration not allowed
    allowregister = False
    if appconfig.get_option('GUEST_ALLOW_REGISTER'):
        allowregister = True
    if User.query.count() == 0:
        allowregister = True
    if not allowregister:
        return redirect(url_for("page_login"))

    form = RegisterForm(request.form, meta={'locales': [localei18.get_locale()]})
    if form.validate_on_submit():
        if User.query.filter_by(username=form.username.data).first():
            flash(localei18.get_string("form.userexist"), localei18.get_string("form.error"))
            return render_template("register.html", theme=appconfig.get_option("DEFAULT_THEME"), form=form, locale=localei18)

        # first user is admin
        is_first_user = User.query.count() == 0
        user = User(
            username=form.username.data.strip(),

            role=ADMIN_ROLE if is_first_user else USER_ROLE,
            theme = form.theme.data,
            lang = form.lang.data
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()

        flash("Compte créé avec succès. Vous pouvez vous connecter.", "success")
        return redirect(url_for("page_login"))

    return render_template("register.html", theme=appconfig.get_option("DEFAULT_THEME"), form=form, locale=localei18)

@app.route("/users")
@login_required
@admin_required
def users_list():
    if current_user:
        localei18.set_locale(current_user.lang)
    users = User.query.order_by(User.created_at.desc()).all()
    return render_template("users.html", theme=current_user.theme, users=users, locale=localei18)

@app.route("/users/new", methods=["GET", "POST"])
@login_required
@admin_required
def user_create():
    if current_user:
        localei18.set_locale(current_user.lang)

    form = UserCreateForm(request.form, meta={'locales': [localei18.get_locale()]} )
    if form.validate_on_submit():
        if User.query.filter_by(username=form.username.data.strip()).first():
            flash("User already exist.", "error")
            return render_template("user_create.html", theme=current_user.theme, form=form, locale=localei18)


        user = User(
            username=form.username.data.strip(),

            role=form.role.data,
            theme = form.theme.data,
            lang = form.lang.data
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()

        flash(f"User « {user.username} » Created.", "success")
        return redirect(url_for("users_list"))

    return render_template("user_create.html", theme=current_user.theme, form=form, locale=localei18)

@app.route("/users/<int:user_id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def user_edit(user_id):

    user = db.session.get(User, user_id)
    print ("user edit", user)
    if user is None:
        abort(404)

    if current_user:
        localei18.set_locale(current_user.lang)

    form = UserEditForm(request.form, obj=user, meta={'locales': [localei18.get_locale()]})

    if form.validate_on_submit():
        duplicate_username = User.query.filter(
            User.username == form.username.data, User.id != user.id
        ).first()
        if duplicate_username:
            flash("User already exist.", "error")
            return render_template("user_form.html", theme=current_user.theme, form=form, user=user, locale=localei18)


        user.username = form.username.data.strip()
        user.role = form.role.data
        user.is_active_account = form.is_active_account.data
        user.theme = form.theme.data
        user.lang = form.lang.data
        print ("lang", user.lang)
        if form.new_password.data:
            user.set_password(form.new_password.data)

        db.session.commit()
        flash("User profile updated.", "success")
        return redirect(url_for("users_list"))

    return render_template("user_form.html", theme=current_user.theme, form=form, user=user, locale=localei18)

@app.route("/users/<int:user_id>/delete", methods=["POST"])
@login_required
@admin_required
def user_delete(user_id):
    if user_id == current_user.id:
        flash("You can't delete your account.", "error")
        return redirect(url_for("users_list"))

    user = db.session.get(User, user_id)
    if user is None:
        abort(404)

    db.session.delete(user)
    db.session.commit()
    flash("User deleted.", "success")
    return redirect(url_for("users_list"))

@app.route("/profile", methods=["GET", "POST"])
@login_required
def page_profile():
    if current_user:
        localei18.set_locale(current_user.lang)

    form = UserEditForm(request.form, obj=current_user, meta={'locales': [localei18.get_locale()]} )
    form.role.render_kw = {"disabled": True}  # user can't change their role

    if form.validate_on_submit():
        duplicate_username = User.query.filter(
            User.username == form.username.data, User.id != current_user.id
        ).first()

        if duplicate_username:
            flash("User already exist.", "error")
            return render_template("user_form.html", theme=current_user.theme, form=form, user=current_user, is_self=True, locale=localei18)

        current_user.username = form.username.data.strip()
        current_user.theme = form.theme.data
        current_user.lang = form.lang.data

        if form.new_password.data:
            current_user.set_password(form.new_password.data)
        db.session.commit()
        flash("User profile updated.", "success")
        return redirect(url_for("page_index"))

    return render_template("user_form.html", theme=current_user.theme, form=form, user=current_user, is_self=True, locale=localei18)


##############################################################
# portal API
##############################################################
@app.route('/local/ISO639_country_code')
@login_required
def api_country_code():
    listiso = osmbridge.GetISO639_country_code ()
    response = app.response_class(
                            response=json.dumps(listiso),
                            status=200,
                            mimetype='application/json'
                        )
    return response

@app.route('/local/cairosvg')
@login_required
def api_cairosvg_status():
    response = app.response_class(
                            response=json.dumps(cairosvg_available),
                            status=200,
                            mimetype='application/json'
                        )
    return response

@app.route('/local/gettransportdata', methods=['GET', 'POST'])
@login_required
def api_gettransportdata ():
    if request.method == "POST":
        print(request.json)
        print("request.json type", type(request.json))
        aparam = request.json
        print (aparam)

        ret = osmbridge.GetTransportData (aparam['linelist'], aparam['drawstation'],
                                           aparam['linestrategy'], aparam['polygon'])

        response = app.response_class(
                                response=ret,
                                status=200,
                                mimetype='application/json'
                            )

        return response
    return "error"

@app.route('/local/gettransportdatasvg', methods=['GET', 'POST'])
@login_required
def api_gettransportdatasvg ():
    if request.method == "POST":
        aparam = request.json

        ret = osmbridge.GetTransportDataSvg (aparam['linelist'], aparam['drawstation'],
                                           aparam['linestrategy'], aparam['polygon'])

        response = app.response_class(
                                response=json.dumps(ret),
                                status=200,
                                mimetype='application/json'
                            )

        return response
    return "error"

@app.route('/local/readtransportdata', methods=['GET', 'POST'])
@login_required
def api_readtransportdata ():
    if request.method == "POST":
        print(request.json)
        print("request.json type", type(request.json))
        aparam = request.json
        print (aparam)
        ret = osmbridge.ReadTransportData (aparam['cityName'], aparam['transportType'],
                                           aparam['iso639_city_code'], aparam['placeid'])

        response = app.response_class(
                                response=json.dumps(ret),
                                status=200,
                                mimetype='application/json'
                            )

        return response
    return "error"

@app.route('/local/gettransportline')
@login_required
def api_gettransportline ():
    ret = osmbridge.GetTransportLines ()
    response = app.response_class(
                            response=ret,
                            status=200,
                            mimetype='application/json'
                        )

    return response


@app.route('/local/readstreetmapdata', methods=['GET', 'POST'])
@login_required
def api_readstreetmapdata ():
    if request.method == "POST":
        aparam = request.json

        svg = osmbridge.ReadStreetMapData (aparam['latitude'], aparam['longitude'], aparam['radius'], aparam['building'],
                aparam['footpath'], aparam['polygon'], aparam['includeWater'], aparam['clipping'])

        response = app.response_class(
                                response=svg,
                                status=200,
                                mimetype='image/svg+xml'
                            )
        return response
    return "error"



@app.route('/local/gcode_set_parameters', methods=['GET', 'POST'])
@login_required
def gcode_set_parameters():
    """Set parameters value"""
    if request.method == "POST":
        aparam = request.json
        param = aparam["options"]

        print("parameters", aparam, type(aparam))
        if aparam['service'] == desktopbrap_service:
            try:
                for k, v in param.items():
                    if k in desktop_app_options:
                        desktop_app_options[k] = v

                save_parameters(aparam["service"], desktop_app_options)
            except Exception as e:
                print(e)

        elif aparam["service"] == accessbrap_service:
            try:
                for k, v in param.items():
                    if k in access_app_options:
                        access_app_options[k] = v

                save_parameters(aparam["service"], access_app_options)
            except Exception as e:
                print(e)

        elif aparam["service"] == openstreet_service:
            try:
                for k, v in param.items():
                    if k in openstreet_app_options:
                        openstreet_app_options[k] = v

                save_parameters(aparam["service"], openstreet_app_options)
            except Exception as e:
                print(e)

        status = PrintStatus ()
        response = app.response_class(
                        response=json.dumps(status.getjson()),
                        status=200,
                        mimetype='application/json'
                    )

        return response

@app.route('/local/gcode_print', methods=['GET', 'POST'])
@login_required
def gcode_print ():

    status = PrintStatus ()

    if request.method == "POST":
        print(request.json)
        print("request.json type", type(request.json))
        param = request.json
        status = local_ifx.PrintGcode (param['gcode'], param['port'])

    print ("print status ", json.dumps(status))
    response = app.response_class(
                response=json.dumps(status),
                status=200,
                mimetype='application/json'
            )


    return response


@app.route('/local/gcode_cancelprint', methods=['GET', 'POST'])
@login_required
def gcode_cancelprint ():

    status = {"error":1}

    if request.method == "POST":
        gcode = request.json
        print (gcode)
        local_ifx.CancelPrint ()
        status = {"error":0}

    response = app.response_class(
                response=json.dumps(status),
                status=200,
                mimetype='application/json'
            )
    return response

@app.route('/local/gcode_get_serial')
@login_required
def gcode_get_serial ():
    data = []
    try:
        ports = serial.tools.list_ports.comports()
        for port in ports:

            data.append(
                {
                    "device": port.device,
                    "description": port.description,
                    "name": port.name,
                    "product": port.product,
                    "manufacturer": port.manufacturer,
                }
            )
        print(data)
    except Exception as e:
        print(e)

    # check if com port in parameters is present in port enumeration
    if not any(d.get("device", "???") == desktop_app_options["comport"] for d in data):
        print("adding com port in parameters")
        data.append(
            {
                "device": desktop_app_options["comport"],
                "description": "????",
                "name": "????",
                "product": "????",
                "manufacturer": "????",
            }
        )

    # dump data in json format for frontend

    response = app.response_class(
            response=json.dumps(data),
            status=200,
            mimetype='application/json'
        )
    return response


@app.route('/desktopbrap/local/get_parameters')
@login_required
def desktop_get_parameters():
    try:
        fpath = get_parameter_fname(desktopbrap_service)
        print ("loading param from:", fpath)
        with open(fpath, "r", encoding="utf-8") as inf:
            data = json.load(inf)
            for k, v in data.items():
                if k in desktop_app_options:
                    desktop_app_options[k] = v

    except Exception as e:
        print(e)

    print ("backend get parameters: ", json.dumps(desktop_app_options))

    response = app.response_class(
        response=json.dumps(desktop_app_options),
        status=200,
        mimetype='application/json'
    )
    return response

@app.route('/accessbrap/local/get_parameters')
@login_required
def access_get_parameters():
    try:
        fpath = get_parameter_fname(accessbrap_service)
        print ("loading param from:", fpath)
        with open(fpath, "r", encoding="utf-8") as inf:
            data = json.load(inf)
            for k, v in data.items():
                if k in access_app_options:
                    access_app_options[k] = v

    except Exception as e:
        print(e)

    print ("backend get parameters: ", json.dumps(access_app_options))

    response = app.response_class(
        response=json.dumps(access_app_options),
        status=200,
        mimetype='application/json'
    )
    return response

@app.route('/openstreet/local/get_parameters')
@login_required
def openstreet_get_parameters():
    try:
        fpath = get_parameter_fname(openstreet_service)
        print ("loading param from:", fpath)
        with open(fpath, "r", encoding="utf-8") as inf:
            data = json.load(inf)
            for k, v in data.items():
                if k in access_app_options:
                    access_app_options[k] = v

    except Exception as e:
        print(e)

    print ("backend get parameters: ", json.dumps(openstreet_app_options))

    response = app.response_class(
        response=json.dumps(openstreet_app_options),
        status=200,
        mimetype='application/json'
    )
    return response

@app.route('/desktopbrap/local/get_runtime_options')
@login_required
def desktop_get_options():

    print ("backend get options: ", json.dumps(desktop_run_options))
    response = app.response_class(
        response=json.dumps(desktop_run_options),
        status=200,
        mimetype='application/json'
    )
    return response


@app.route('/openstreet/static/media/<path>')
@app.route('/openstreet/static/css/<path>')
@app.route('/openstreet/static/js/<path>')
@app.route('/openstreet/<path:path>')
@app.route('/openstreet/')
@app.route('/accessbrap/static/media/<path>')
@app.route('/accessbrap/static/css/<path>')
@app.route('/accessbrap/static/js/<path>')
@app.route('/accessbrap/<path:path>')
@app.route('/accessbrap/')
@app.route('/desktopbrap/static/media/<path>')
@app.route('/desktopbrap/static/css/<path>')
@app.route('/desktopbrap/static/js/<path>')
@app.route('/desktopbrap/<path:path>')
@app.route('/desktopbrap/')
@login_required
def app_serve(path=""):
    print ("path=", path, "request ", request.path, "try folder ", app.static_folder + request.path)

    if path != "" and os.path.exists(app.static_folder + request.path):
        print ("file exist, serving ", app.static_folder + request.path)
        return send_from_directory(app.static_folder + request.path, "")
    else:
        return send_from_directory(app.static_folder + request.path, 'index.html')

#
# redirection to home when page refesh on browser
#
@app.route ('/accessbrap/parameter')
@app.route ('/accessbrap/print')
@login_required
def access_redirect_to_root():
    return redirect("/accessbrap/index.html")

@app.route ('/openstreet/parameter')
@app.route ('/openstreet/transport')
@app.route ('/openstreet/cmap')
@login_required
def open_redirect_to_root():
    return redirect("/openstreet/index.html")

@app.route ('/desktopbrap/parameter')
@app.route ('/desktopbrap/print')
@app.route ('/desktopbrap/file')
@app.route ('/desktopbrap/addsvg')
@app.route ('/desktopbrap/addtext')
@app.route ('/desktopbrap/position')
@app.route ('/desktopbrap/pattern')
@app.route ('/desktopbrap/data')
@login_required
def desktop_redirect_to_root():
    return redirect("/desktopbrap/index.html")


@app.route('/')
@app.route('/index')
@login_required
def page_index():
    if current_user:
        localei18.set_locale(current_user.lang)
    return render_template ('index.html', theme=current_user.theme, locale=localei18)

@app.route("/sysinfo")
@login_required
def page_sysinfo ():
    if current_user:
        localei18.set_locale(current_user.lang)

    allif = netmanager.get_network_if ()
    netif = []
    #filter wifi and ethernet
    print (allif)
    if len(allif) > 0:
        if len(allif[0]) > 1:
            netif = [p for p in allif if p[1] == "wifi" or p[1] == "ethernet"]
    #return render_template ('sysinfo.html', locale=localei18, plist=ListProcess(), sysinfo=SystemInfo(), netif=netif)
    return render_template ('sysinfo.html', theme=current_user.theme, locale=localei18, sysinfo=SystemInfo(), netif=netif)

@app.route("/netmanager", methods=["GET", "POST"])
@login_required
@admin_required
def page_netmanager ():

    if current_user:
        localei18.set_locale(current_user.lang)

    networkinfo = {
        "enable": netmanager.is_enabled()
        }

    form = NetworkForm(request.form, meta={'locales': [localei18.get_locale()]})

    if form.validate_on_submit():
        restart_systemd = False
        if netmanager.get_hostname() != form.hostname.data.strip():
            netmanager.set_hostname (form.hostname.data.strip())
            restart_systemd = True


        appconfig.set_option ('WIFI_CLIENT', form.wifi_client.data)
        appconfig.set_option ('WIFI_CLIENT_SSID', form.wifi_ssid.data.strip())
        if len (form.wifi_pwd.data.strip()):
            appconfig.set_option ('WIFI_CLIENT_PASSWORD', form.wifi_pwd.data.strip())

        appconfig.set_option ('WIFI_AP', form.wifi_ap.data)
        appconfig.set_option ('WIFI_AP_SSID', form.wifi_apname.data.strip())

        if len(form.wifi_appwd.data.strip()) > 0:
            appconfig.set_option ('WIFI_AP_PASSWORD', form.wifi_appwd.data.strip())

        if appconfig.is_needsave ():
            appconfig.save ()

            # apply network setting
            netmanager.apply_wifi_setting (
            appconfig.get_option ('WIFI_CLIENT'),
                "wlan0",
                appconfig.get_option ('WIFI_CLIENT_SSID'),
                appconfig.get_option ('WIFI_CLIENT_PASSWORD'),
                appconfig.get_option ('WIFI_CLIENT_HIDDEN'),
                appconfig.get_option ('WIFI_AP'),
                appconfig.get_option ('WIFI_AP_SSID'),
                appconfig.get_option ('WIFI_AP_PASSWORD'),
                "10.42.0.1/24"
                )

        if restart_systemd:
            netmanager.restart_avahi ()

        return redirect(url_for('page_index'))
    elif request.method == 'POST':
        print (form)

    form.hostname.data = netmanager.get_hostname()
    form.wifi_client.data = appconfig.get_option('WIFI_CLIENT')
    form.wifi_ssid.data = appconfig.get_option('WIFI_CLIENT_SSID')
    form.wifi_pwd.data = appconfig.get_option('WIFI_CLIENT_PASSWORD')

    form.wifi_ap.data = appconfig.get_option('WIFI_AP')
    form.wifi_apname.data = appconfig.get_option('WIFI_AP_SSID')
    form.wifi_appwd.data = appconfig.get_option('WIFI_AP_PASSWORD')

    return render_template ('network.html', theme=current_user.theme, form=form, locale=localei18, netinfo=networkinfo)



@app.errorhandler(403)
def forbidden(_e):
    return render_template("error.html", theme=appconfig.get_option("DEFAULT_THEME"), locale=localei18,  code=403, message="Access denied."), 403

@app.errorhandler(404)
def not_found(_e):
    return render_template("error.html", theme=appconfig.get_option("DEFAULT_THEME"), locale=localei18, code=404, message="Page does not exist."), 404
