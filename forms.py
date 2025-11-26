from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, BooleanField, IntegerField, FloatField, DateField, SelectField
from wtforms.validators import DataRequired, Email, EqualTo, Length, NumberRange

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember = BooleanField('Remember Me')
    submit = SubmitField('Login')

class RegisterForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=20)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Register')

class SubjectForm(FlaskForm):
    name = StringField('Subject Name', validators=[DataRequired(), Length(max=100)])
    exam_date = DateField('Exam Date (optional)', validators=[])
    submit = SubmitField('Add Subject')

class TopicForm(FlaskForm):
    name = StringField('Topic Name', validators=[DataRequired(), Length(max=200)])
    difficulty = SelectField('Difficulty', choices=[
        (1, 'Very Easy'),
        (2, 'Easy'),
        (3, 'Medium'),
        (4, 'Hard'),
        (5, 'Very Hard')
    ], coerce=int, default=3, validators=[DataRequired()])
    estimated_hours = FloatField('Estimated Hours', validators=[DataRequired(), NumberRange(min=0.5, max=10)])
    submit = SubmitField('Add Topic')


