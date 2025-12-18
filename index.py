from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session, g
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from flask_babel import Babel, _, get_locale, ngettext
from flask_moment import Moment
from werkzeug.security import generate_password_hash, check_password_hash
from pymongo import MongoClient
from bson.objectid import ObjectId
import qrcode
import io
import base64
import os
from datetime import datetime
import json
from dotenv import load_dotenv
from functools import wraps

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'default-secret-key')

# MongoDB setup
mongo_uri = os.getenv('MONGODB_URI')
client = MongoClient(mongo_uri)
db = client.get_database()

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Initialize Flask-Babel
babel = Babel(app)

# Initialize Flask-Moment
moment = Moment(app)

# Import all routes and models from app.py
from app import User, Animal, requires_roles, get_locale
import app

# Register all routes from app.py
for rule in app.app.url_map.iter_rules():
    app.view_functions[rule.endpoint] = app.app.view_functions[rule.endpoint]

@login_manager.user_loader
def load_user(user_id):
    user_data = db.users.find_one({'_id': ObjectId(user_id)})
    if user_data:
        return User(user_data)
    return None

@babel.localeselector
def get_locale():
    if 'language' in session:
        return session['language']
    return request.accept_languages.best_match(['en', 'es', 'fr', 'de', 'hi', 'zh'])

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.getenv('PORT', 5002)))
