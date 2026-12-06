from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import InputRequired, Email, Length


class RegisterForm(FlaskForm):
    # Add Max Length to Email Field in RegisterForm
    # Add Field Description to Email Input
    email = StringField(
        'Email',
        validators=[InputRequired(), Email(), Length(max=50)],
        description="Your school email address"
    )

    password = PasswordField('Password', validators=[InputRequired(), Length(min=4)])
    submit = SubmitField('Register')


class LoginForm(FlaskForm):
    email = StringField('Email', validators=[InputRequired(), Email()])
    password = PasswordField('Password', validators=[InputRequired()])
    submit = SubmitField('Login')

