
# Step 1: Import necessary libraries and modules
from flask import Flask, render_template, redirect, url_for, request, flash
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from PIL import Image
import os
import uuid

# Step 2: Import forms and models
from forms import RegisterForm, LoginForm
from models import db, User, Student

# Step 3: Initialize Flask app
app = Flask(__name__, instance_relative_config=True)

# Profile Image Upload Configuration
UPLOAD_FOLDER = os.path.join(app.static_folder, 'uploads')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png'}
ALLOWED_MIME_TYPES = {'image/jpeg', 'image/png'}
app.config['MAX_CONTENT_LENGTH'] = 2 * 1024 * 1024

# Step 4: Debug logs
current_working_directory = os.getcwd()
static_folder_path = app.static_folder

print(f"DEBUG: Current working directory: {current_working_directory}")
print(f"DEBUG: Flask static folder: {static_folder_path}")
print(f"DEBUG: Does static folder exist? {os.path.isdir(static_folder_path)}")

css_file_path = os.path.join(static_folder_path, 'css', 'style.css')
image_file_path = os.path.join(static_folder_path, 'images', 'TUP.png')

print(f"DEBUG: Expected style.css path: {css_file_path}")
print(f"DEBUG: Does style.css exist? {os.path.exists(css_file_path)}")
print(f"DEBUG: Expected TUP.png path: {image_file_path}")
print(f"DEBUG: Does TUP.png exist? {os.path.exists(image_file_path)}")

# Step 5: Configuration settings
app.config['SECRET_KEY'] = 'my-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(app.instance_path, 'app.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Step 6: Initialize database and login manager
db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'

# Step 7: User loader function
@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

# Check allowed image extensions
def allowed_file(filename):
    return (
        '.' in filename
        and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS
    )

# Step 8: Define app routes

# Home route
@app.route('/')
def home():
    return render_template(
        'home.html',
        name="Jerome Carlo M. Sunga",
        section="BSECE-1D",
        user=current_user if current_user.is_authenticated else None
    )

    

# About page
@app.route('/about')
def about():
    return render_template('about.html')

# Contact page
@app.route('/contact')
def contact():
    return render_template('contact.html')

# Register new user
@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()

    if form.validate_on_submit():
        print("Form submitted!")

        existing_user = User.query.filter_by(email=form.email.data).first()

        if existing_user:
            flash("Email already registered.")
            return redirect(url_for('register'))

        hashed_pw = generate_password_hash(form.password.data)

        user = User(
            email=form.email.data,
            password=hashed_pw,
            role='viewer'
        )

        db.session.add(user)
        db.session.commit()
        flash("Registration successful!")
        return redirect(url_for('login'))

    else:
        if request.method == 'POST':
            print("Validation failed.")

    return render_template('register.html', form=form)

# Login existing user
@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()

    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()

        if user and check_password_hash(user.password, form.password.data):
            login_user(user)
            flash("Logged in successfully.")
            return redirect(url_for('students'))
        else:
            flash("Invalid email or password.")

    return render_template('login.html', form=form)

# Logout user
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash("You have been logged out.")
    return redirect(url_for('home'))

# Display all students
@app.route('/students')
@login_required
def students():
    student_list = Student.query.order_by(Student.full_name).all()
    return render_template('students.html', students=student_list)

# Add new student (Admin Only)
@app.route('/add-student', methods=['POST'])
@login_required
def add_student():
    if current_user.role != 'admin':
        flash("Access denied. Admins only.")
        return redirect(url_for('students'))

    name = request.form['name']
    email = request.form['email']

    student = Student(full_name=name, email=email)
    db.session.add(student)
    db.session.commit()

    flash("Student added successfully!")
    return redirect(url_for('students'))

# Delete a student (Admin Only)
@app.route('/delete-student/<int:id>')
@login_required
def delete_student(id):
    if current_user.role != 'admin':
        flash("Access denied. Admins only.")
        return redirect(url_for('students'))

    student = Student.query.get_or_404(id)
    db.session.delete(student)
    db.session.commit()

    flash("Student deleted successfully!")
    return redirect(url_for('students'))

# Profile Management
@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        display_name = request.form.get('display_name', '').strip()
        image = request.files.get('profile_image')

        if not display_name:
            flash("Display name is required.")
            return redirect(url_for('profile'))

        if image and image.filename:
            if not allowed_file(image.filename):
                flash("Only JPG, JPEG, and PNG files are allowed.")
                return redirect(url_for('profile'))

            # Validate MIME type
            if image.mimetype not in ALLOWED_MIME_TYPES:
                flash("Invalid image MIME type.")
                return redirect(url_for('profile'))

            # Validate actual image format
            try:
                image.stream.seek(0)
                picture = Image.open(image.stream)
                picture.verify()
                image.stream.seek(0)

                if picture.format not in {'JPEG', 'PNG'}:
                    flash("Invalid image format.")
                    return redirect(url_for('profile'))

            except Exception:
                flash("The uploaded file is not a valid image.")
                return redirect(url_for('profile'))

            # Generate secure unique filename
            extension = image.filename.rsplit('.', 1)[1].lower()
            filename = secure_filename(
                f"{uuid.uuid4().hex}.{extension}"
            )

            # Save image in static/uploads
            os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
            image.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

            current_user.image_filename = filename

        # Update only the logged-in user's profile
        current_user.display_name = display_name

        db.session.commit()

        flash("Profile updated successfully!")
        return redirect(url_for('profile'))

    return render_template('profile.html', user=current_user)

# 404 Error Handler
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

# Step 9: Run application
if __name__ == '__main__':
    os.makedirs(app.instance_path, exist_ok=True)
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    with app.app_context():
        db.create_all()

    app.run(debug=True)
