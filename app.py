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
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-change-this')

# Babel configuration for multi-language support
app.config['LANGUAGES'] = {
    'en': 'English',
    'hi': 'हिन्दी'
}
app.config['BABEL_DEFAULT_LOCALE'] = 'en'
app.config['BABEL_DEFAULT_TIMEZONE'] = 'UTC'

# Initialize Babel and Moment
babel = Babel()
moment = Moment()

# MongoDB connection with error handling
MONGODB_URI = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/')
try:
    client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=5000)
    # Test the connection
    client.server_info()
    db = client.farm_management
    print("✅ Connected to MongoDB successfully!")
except Exception as e:
    print(f"❌ MongoDB connection failed: {e}")
    print("💡 The app will still run, but you'll need to set up MongoDB Atlas for data storage.")
    print("📖 See MONGODB_SETUP.md for instructions.")
    # Create a mock database for testing
    db = None

# Flask-Login setup
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

class User(UserMixin):
    def __init__(self, user_data):
        self.id = str(user_data['_id'])
        self.name = user_data['name']
        self.email = user_data['email']
        self.location = user_data.get('location', '')
        self.farm_details = user_data.get('farm_details', '')
        self.is_admin = user_data.get('is_admin', False)
        self.created_at = user_data.get('created_at', datetime.utcnow())

    def has_permission(self, permission):
        """Check if user has specific permission"""
        if self.is_admin:
            return True
        # Add more granular permissions here if needed
        return False

# Babel locale selector
def get_locale():
    # 1. URL parameter
    if request.args.get('lang'):
        session['language'] = request.args.get('lang')
        print(f"🌐 Language set from URL param: {session['language']}")
    
    # 2. Session stored language
    if 'language' in session and session['language'] in app.config['LANGUAGES']:
        current_lang = session['language']
        print(f"🔄 Using session language: {current_lang}")
        return current_lang
    
    # 3. User's browser preference
    browser_lang = request.accept_languages.best_match(app.config['LANGUAGES'].keys()) or 'en'
    print(f"🌍 Using browser language: {browser_lang}")
    return browser_lang

# Initialize Babel and Moment with app
babel.init_app(app, locale_selector=get_locale)
moment.init_app(app)

# Context processor to make current language and datetime available in templates
@app.context_processor
def inject_conf_vars():
    return {
        'LANGUAGES': app.config['LANGUAGES'],
        'CURRENT_LANGUAGE': session.get('language', 'en'),
        'current_datetime': datetime.utcnow()
    }

# Admin required decorator
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash(_('Admin access required.'), 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

# Language switching route
@app.route('/set_language/<language>')
def set_language(language=None):
    print(f"🔄 Language switch requested: {language}")
    print(f"📋 Available languages: {app.config['LANGUAGES'].keys()}")
    
    # Validate language is supported
    if language in app.config['LANGUAGES']:
        session['language'] = language
        print(f"✅ Language set to: {language}")
    else:
        # Default to English if invalid language
        session['language'] = 'en'
        print(f"⚠️  Invalid language '{language}', defaulting to English")
    
    print(f"🗂️ Session language after setting: {session.get('language')}")
    return redirect(request.referrer or url_for('index'))

@login_manager.user_loader
def load_user(user_id):
    if db is None:
        return None
    user_data = db.users.find_one({'_id': ObjectId(user_id)})
    if user_data:
        return User(user_data)
    return None

@app.route('/')
def index():
    if current_user.is_authenticated and request.args.get('page') != 'home':
        return redirect(url_for('dashboard'))
    
    # Check MongoDB connection status
    mongodb_status = "connected" if db is not None else "disconnected"
    return render_template('index.html', mongodb_status=mongodb_status)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        location = request.form['location']
        farm_details = request.form['farm_details']
        
        # Check if user already exists
        if db.users.find_one({'email': email}):
            flash('Email already registered. Please login.', 'error')
            return redirect(url_for('register'))
        
        # Create new user
        hashed_password = generate_password_hash(password)
        user_data = {
            'name': name,
            'email': email,
            'password': hashed_password,
            'location': location,
            'farm_details': farm_details,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        
        result = db.users.insert_one(user_data)
        user_data['_id'] = result.inserted_id
        user = User(user_data)
        login_user(user)
        
        # Log user registration activity
        log_user_activity(user.id, 'user_registered', {
            'email': email,
            'location': location
        })
        
        flash('Registration successful! Welcome to Digital Farm Management Portal.', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        user_data = db.users.find_one({'email': email})
        
        if user_data and check_password_hash(user_data['password'], password):
            user = User(user_data)
            login_user(user)
            
            # Log user login activity
            log_user_activity(user.id, 'user_login')
            
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password.', 'error')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    # Get user's animals
    animals = list(db.animals.find({'owner_id': ObjectId(current_user.id)}))
    
    # Calculate statistics
    total_animals = len(animals)
    pigs = len([a for a in animals if a.get('type') == 'pig'])
    poultry = len([a for a in animals if a.get('type') == 'poultry'])
    
    # Recent vaccinations (within last 30 days)
    recent_vaccinations = 0
    for animal in animals:
        last_vaccination = animal.get('last_vaccination_date')
        if last_vaccination:
            days_since = (datetime.now() - last_vaccination).days
            if days_since <= 30:
                recent_vaccinations += 1
    
    stats = {
        'total_animals': total_animals,
        'pigs': pigs,
        'poultry': poultry,
        'recent_vaccinations': recent_vaccinations
    }
    
    return render_template('dashboard.html', animals=animals, stats=stats)

@app.route('/add_animal', methods=['GET', 'POST'])
@login_required
def add_animal():
    if request.method == 'POST':
        animal_data = {
            'animal_id': request.form['animal_id'],
            'type': request.form['type'],
            'breed': request.form['breed'],
            'age': int(request.form['age']),
            'last_vaccination_date': datetime.strptime(request.form['last_vaccination_date'], '%Y-%m-%d') if request.form['last_vaccination_date'] else None,
            'existing_diseases': request.form['existing_diseases'],
            'owner_id': ObjectId(current_user.id),
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        
        # Generate QR code
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr_data = f"Animal ID: {animal_data['animal_id']}\nType: {animal_data['type']}\nBreed: {animal_data['breed']}\nOwner: {current_user.name}"
        qr.add_data(qr_data)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        qr_code_base64 = base64.b64encode(buffer.getvalue()).decode()
        
        animal_data['qr_code'] = qr_code_base64
        
        result = db.animals.insert_one(animal_data)
        
        # Log animal addition activity
        log_user_activity(current_user.id, 'animal_added', {
            'animal_id': animal_data['animal_id'],
            'type': animal_data['type'],
            'breed': animal_data['breed']
        })
        
        flash('Animal added successfully!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('add_animal.html')

@app.route('/animal/<animal_id>')
@login_required
def view_animal(animal_id):
    animal = db.animals.find_one({'_id': ObjectId(animal_id), 'owner_id': ObjectId(current_user.id)})
    if not animal:
        flash('Animal not found.', 'error')
        return redirect(url_for('dashboard'))
    
    return render_template('view_animal.html', animal=animal)

@app.route('/analytics')
@login_required
def analytics():
    # Get user's animals for analytics
    animals = list(db.animals.find({'owner_id': ObjectId(current_user.id)}))
    
    # Prepare data for charts
    animal_types = {}
    breeds = {}
    age_groups = {'0-6 months': 0, '6-12 months': 0, '1-2 years': 0, '2+ years': 0}
    
    for animal in animals:
        # Animal types
        animal_type = animal.get('type', 'unknown')
        animal_types[animal_type] = animal_types.get(animal_type, 0) + 1
        
        # Breeds
        breed = animal.get('breed', 'unknown')
        breeds[breed] = breeds.get(breed, 0) + 1
        
        # Age groups
        age = animal.get('age', 0)
        if age < 6:
            age_groups['0-6 months'] += 1
        elif age < 12:
            age_groups['6-12 months'] += 1
        elif age < 24:
            age_groups['1-2 years'] += 1
        else:
            age_groups['2+ years'] += 1
    
    chart_data = {
        'animal_types': animal_types,
        'breeds': breeds,
        'age_groups': age_groups
    }
    
    return render_template('analytics.html', animals=animals, chart_data=json.dumps(chart_data))

@app.route('/print_qr/<animal_id>')
@login_required
def print_qr(animal_id):
    animal = db.animals.find_one({'_id': ObjectId(animal_id), 'owner_id': ObjectId(current_user.id)})
    if not animal:
        flash('Animal not found.', 'error')
        return redirect(url_for('dashboard'))
    
    return render_template('print_qr.html', animal=animal)

# Admin routes
@app.route('/admin')
@login_required
@admin_required
def admin_dashboard():
    # Get statistics
    total_users = db.users.count_documents({}) if db else 0
    total_animals = db.animals.count_documents({}) if db else 0
    recent_registrations = list(db.users.find({}).sort('created_at', -1).limit(5)) if db else []
    recent_activities = list(db.activity_log.find({}).sort('timestamp', -1).limit(10)) if db else []
    
    stats = {
        'total_users': total_users,
        'total_animals': total_animals,
        'admin_users': db.users.count_documents({'is_admin': True}) if db else 0,
        'recent_registrations': len(recent_registrations)
    }
    
    return render_template('admin/dashboard.html', 
                         stats=stats, 
                         recent_registrations=recent_registrations,
                         recent_activities=recent_activities)

@app.route('/admin/users')
@login_required
@admin_required
def admin_users():
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    if db:
        total_users = db.users.count_documents({})
        users = list(db.users.find({}).skip((page - 1) * per_page).limit(per_page).sort('created_at', -1))
    else:
        total_users = 0
        users = []
    
    return render_template('admin/users.html', 
                         users=users, 
                         total_users=total_users, 
                         page=page, 
                         per_page=per_page)

@app.route('/admin/users/<user_id>/toggle_admin', methods=['POST'])
@login_required
@admin_required
def toggle_user_admin(user_id):
    if db:
        user = db.users.find_one({'_id': ObjectId(user_id)})
        if user:
            new_admin_status = not user.get('is_admin', False)
            db.users.update_one(
                {'_id': ObjectId(user_id)},
                {
                    '$set': {
                        'is_admin': new_admin_status,
                        'updated_at': datetime.utcnow()
                    }
                }
            )
            
            # Log admin change
            log_user_activity(current_user.id, 'admin_status_changed', {
                'target_user_id': user_id,
                'new_admin_status': new_admin_status,
                'target_email': user['email']
            })
            
            action = _('granted admin access to') if new_admin_status else _('removed admin access from')
            flash(_('Successfully %(action)s %(email)s', action=action, email=user['email']), 'success')
        else:
            flash(_('User not found.'), 'error')
    
    return redirect(url_for('admin_users'))

@app.route('/admin/users/<user_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):
    if db:
        user = db.users.find_one({'_id': ObjectId(user_id)})
        if user:
            if user['email'] == 'farmbotics@gmail.com':
                flash(_('Cannot delete the default admin user.'), 'error')
            elif user_id == current_user.id:
                flash(_('Cannot delete your own account.'), 'error')
            else:
                # Delete user's animals first
                db.animals.delete_many({'owner_id': ObjectId(user_id)})
                
                # Delete user
                db.users.delete_one({'_id': ObjectId(user_id)})
                
                # Log user deletion
                log_user_activity(current_user.id, 'user_deleted', {
                    'deleted_user_email': user['email'],
                    'deleted_user_id': user_id
                })
                
                flash(_('User %(email)s has been deleted successfully.', email=user['email']), 'success')
        else:
            flash(_('User not found.'), 'error')
    
    return redirect(url_for('admin_users'))

@app.route('/admin/animals')
@login_required
@admin_required
def admin_animals():
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    if db:
        # Aggregate animals with user information
        pipeline = [
            {
                '$lookup': {
                    'from': 'users',
                    'localField': 'owner_id',
                    'foreignField': '_id',
                    'as': 'owner'
                }
            },
            {'$unwind': '$owner'},
            {'$sort': {'created_at': -1}},
            {'$skip': (page - 1) * per_page},
            {'$limit': per_page}
        ]
        animals = list(db.animals.aggregate(pipeline))
        total_animals = db.animals.count_documents({})
    else:
        animals = []
        total_animals = 0
    
    return render_template('admin/animals.html', 
                         animals=animals, 
                         total_animals=total_animals, 
                         page=page, 
                         per_page=per_page)

@app.route('/admin/animals/<animal_id>/delete', methods=['POST'])
@login_required
@admin_required
def admin_delete_animal(animal_id):
    if db:
        animal = db.animals.find_one({'_id': ObjectId(animal_id)})
        if animal:
            db.animals.delete_one({'_id': ObjectId(animal_id)})
            
            # Log animal deletion
            log_user_activity(current_user.id, 'admin_animal_deleted', {
                'animal_id': animal['animal_id'],
                'animal_type': animal['type'],
                'original_owner_id': str(animal['owner_id'])
            })
            
            flash(_('Animal %(animal_id)s has been deleted successfully.', animal_id=animal['animal_id']), 'success')
        else:
            flash(_('Animal not found.'), 'error')
    
    return redirect(url_for('admin_animals'))

# Helper functions for database operations
def log_user_activity(user_id, action, details=None, ip_address=None):
    """Log user activity to activity_log collection"""
    if db is not None:
        try:
            activity_record = {
                'user_id': ObjectId(user_id),
                'action': action,
                'details': details or {},
                'ip_address': ip_address or request.remote_addr,
                'timestamp': datetime.utcnow()
            }
            db.activity_log.insert_one(activity_record)
        except Exception as e:
            print(f"Failed to log activity: {e}")

def get_user_settings(user_id, setting_key, default_value=None):
    """Get user setting from farm_settings collection"""
    if db is not None:
        try:
            setting = db.farm_settings.find_one({
                'user_id': ObjectId(user_id),
                'setting_key': setting_key
            })
            return setting['setting_value'] if setting else default_value
        except Exception as e:
            print(f"Failed to get user setting: {e}")
            return default_value
    return default_value

def set_user_setting(user_id, setting_key, setting_value):
    """Set user setting in farm_settings collection"""
    if db is not None:
        try:
            db.farm_settings.update_one(
                {'user_id': ObjectId(user_id), 'setting_key': setting_key},
                {
                    '$set': {
                        'setting_value': setting_value,
                        'updated_at': datetime.utcnow()
                    },
                    '$setOnInsert': {
                        'user_id': ObjectId(user_id),
                        'setting_key': setting_key,
                        'created_at': datetime.utcnow()
                    }
                },
                upsert=True
            )
        except Exception as e:
            print(f"Failed to set user setting: {e}")

def create_default_admin():
    """Create default admin user if it doesn't exist"""
    if db is not None:
        try:
            # Check if admin user already exists
            admin_user = db.users.find_one({'email': 'farmbotics@gmail.com'})
            if not admin_user:
                # Create default admin user
                admin_data = {
                    'name': 'System Administrator',
                    'email': 'farmbotics@gmail.com',
                    'password': generate_password_hash('admin@123'),
                    'location': 'System',
                    'farm_details': 'System Administrator Account',
                    'is_admin': True,
                    'created_at': datetime.utcnow(),
                    'updated_at': datetime.utcnow()
                }
                db.users.insert_one(admin_data)
                print("✅ Default admin user created: farmbotics@gmail.com / admin@123")
                
                # Log admin creation
                log_activity = {
                    'user_id': None,
                    'action': 'admin_user_created',
                    'details': {'email': 'farmbotics@gmail.com'},
                    'ip_address': '127.0.0.1',
                    'timestamp': datetime.utcnow()
                }
                db.activity_log.insert_one(log_activity)
            else:
                print("ℹ️  Admin user already exists")
        except Exception as e:
            print(f"❌ Failed to create admin user: {e}")

def create_app():
    # Create default admin user on startup if needed
    try:
        create_default_admin()
    except Exception as e:
        print(f"Warning: Could not create admin user: {e}")
    return app

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5002))
    create_app().run(host='0.0.0.0', port=port)
