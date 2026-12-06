from app import app
from models import db, User

with app.app_context():
    email = input("Enter your registered email: ")

    user = User.query.filter_by(email=email).first()

    if user:
        user.role = 'admin'
        db.session.commit()
        print("Account successfully changed to ADMIN!")
    else:
        print("User not found!")