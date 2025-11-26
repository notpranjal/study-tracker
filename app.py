from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_mail import Mail, Message
from werkzeug.security import generate_password_hash, check_password_hash
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta
import json
from models import db, User, Subject, Topic, StudySession, CompletionLog
from forms import LoginForm, RegisterForm, SubjectForm, TopicForm
from ai_scheduler import SmartScheduler
from chatbot import StudyChatbot
from calendar_integration import GoogleCalendar
import traceback

# Optional imports for analytics
try:
    import pandas as pd
    import numpy as np
    import matplotlib
    matplotlib.use('Agg')  # Use non-interactive backend
    import matplotlib.pyplot as plt
    ANALYTICS_AVAILABLE = True
except ImportError:
    ANALYTICS_AVAILABLE = False
    print("Warning: Analytics libraries not available. Charts will be disabled.")

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///study_planner.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Email configuration
app.config['MAIL_SERVER'] = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
app.config['MAIL_PORT'] = int(os.getenv('MAIL_PORT', 587))
app.config['MAIL_USE_TLS'] = os.getenv('MAIL_USE_TLS', 'True').lower() == 'true'
app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')

# Initialize extensions
db.init_app(app)
mail = Mail(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'

# Initialize AI components
scheduler = SmartScheduler()
chatbot = StudyChatbot()
calendar = GoogleCalendar()

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Create database tables
with app.app_context():
    db.create_all()

# Routes
@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        if User.query.filter_by(email=form.email.data).first():
            flash('Email already registered', 'danger')
            return render_template('register.html', form=form)
        
        user = User(
            username=form.username.data,
            email=form.email.data,
            password_hash=generate_password_hash(form.password.data)
        )
        db.session.add(user)
        db.session.commit()
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and check_password_hash(user.password_hash, form.password.data):
            login_user(user, remember=form.remember.data)
            flash('Login successful!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('dashboard'))
        flash('Invalid email or password', 'danger')
    return render_template('login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    # Get user's subjects and topics
    subjects = Subject.query.filter_by(user_id=current_user.id).all()
    
    # Get scheduled sessions
    upcoming_sessions = StudySession.query.filter_by(
        user_id=current_user.id,
        completed=False
    ).order_by(StudySession.scheduled_time).limit(5).all()
    
    # Get completion statistics
    total_completed = CompletionLog.query.filter_by(user_id=current_user.id).count()
    total_tasks = StudySession.query.filter_by(user_id=current_user.id).count()
    completion_rate = (total_completed / total_tasks * 100) if total_tasks > 0 else 0
    
    # Get weekly productivity data
    week_start = datetime.now() - timedelta(days=datetime.now().weekday())
    week_logs = CompletionLog.query.filter(
        CompletionLog.user_id == current_user.id,
        CompletionLog.completed_at >= week_start
    ).all()
    
    # Group by day
    daily_productivity = {}
    for i in range(7):
        day = week_start + timedelta(days=i)
        daily_productivity[day.strftime('%A')] = len([log for log in week_logs if log.completed_at.date() == day.date()])
    
    return render_template('dashboard.html',
                         subjects=subjects,
                         upcoming_sessions=upcoming_sessions,
                         total_completed=total_completed,
                         completion_rate=round(completion_rate, 1),
                         daily_productivity=daily_productivity,
                         total_tasks=total_tasks)

@app.route('/subjects', methods=['GET', 'POST'])
@login_required
def subjects():
    form = SubjectForm()
    if form.validate_on_submit():
        subject = Subject(
            name=form.name.data,
            exam_date=form.exam_date.data,
            user_id=current_user.id
        )
        db.session.add(subject)
        db.session.commit()
        flash('Subject added successfully!', 'success')
        return redirect(url_for('subjects'))
    
    user_subjects = Subject.query.filter_by(user_id=current_user.id).all()
    return render_template('subjects.html', form=form, subjects=user_subjects)

@app.route('/subjects/<int:subject_id>/topics', methods=['GET', 'POST'])
@login_required
def topics(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    
    # Verify ownership
    if subject.user_id != current_user.id:
        flash('Unauthorized access', 'danger')
        return redirect(url_for('subjects'))
    
    form = TopicForm()
    if form.validate_on_submit():
        topic = Topic(
            name=form.name.data,
            difficulty=form.difficulty.data,
            estimated_hours=form.estimated_hours.data,
            subject_id=subject_id
        )
        db.session.add(topic)
        db.session.commit()
        flash('Topic added successfully!', 'success')
        return redirect(url_for('topics', subject_id=subject_id))
    
    topics = Topic.query.filter_by(subject_id=subject_id).all()
    return render_template('topics.html', form=form, subject=subject, topics=topics)

@app.route('/delete_subject/<int:subject_id>')
@login_required
def delete_subject(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    if subject.user_id != current_user.id:
        flash('Unauthorized access', 'danger')
        return redirect(url_for('subjects'))
    
    db.session.delete(subject)
    db.session.commit()
    flash('Subject deleted successfully!', 'success')
    return redirect(url_for('subjects'))

@app.route('/delete_topic/<int:topic_id>')
@login_required
def delete_topic(topic_id):
    topic = Topic.query.get_or_404(topic_id)
    subject = topic.subject
    if subject.user_id != current_user.id:
        flash('Unauthorized access', 'danger')
        return redirect(url_for('subjects'))
    
    db.session.delete(topic)
    db.session.commit()
    flash('Topic deleted successfully!', 'success')
    return redirect(url_for('topics', subject_id=subject.id))

@app.route('/generate_schedule', methods=['GET', 'POST'])
@login_required
def generate_schedule():
    if request.method == 'POST':
        try:
            available_hours = float(request.json.get('available_hours', 4))
            days_ahead = int(request.json.get('days_ahead', 7))
            
            # Get user's subjects and topics
            subjects = Subject.query.filter_by(user_id=current_user.id).all()
            
            if not subjects:
                return jsonify({'error': 'Please add subjects and topics first'}), 400
            
            # Collect all topics with their subjects
            all_topics = []
            for subject in subjects:
                topics = Topic.query.filter_by(subject_id=subject.id).all()
                for topic in topics:
                    all_topics.append({
                        'topic_id': topic.id,
                        'subject': subject.name,
                        'topic': topic.name,
                        'difficulty': topic.difficulty,
                        'exam_date': subject.exam_date.isoformat() if subject.exam_date else None,
                        'estimated_hours': topic.estimated_hours
                    })
            
            # Generate schedule using AI scheduler
            schedule = scheduler.generate_schedule(all_topics, available_hours, days_ahead)
            
            # Save schedule to database
            StudySession.query.filter_by(user_id=current_user.id, completed=False).delete()
            
            for session in schedule:
                # Parse topic_id from the session data
                topic_obj = Topic.query.get(session['topic_id'])
                if topic_obj and topic_obj.subject.user_id == current_user.id:
                    study_session = StudySession(
                        user_id=current_user.id,
                        topic_id=session['topic_id'],
                        scheduled_time=datetime.fromisoformat(session['datetime']),
                        duration=session['duration'],
                        priority=session['priority'],
                        completed=False
                    )
                    db.session.add(study_session)
            
            db.session.commit()
            
            return jsonify({'success': True, 'schedule': schedule})
        except Exception as e:
            print(traceback.format_exc())
            return jsonify({'error': str(e)}), 500
    
    return render_template('generate_schedule.html')

@app.route('/schedule')
@login_required
def view_schedule():
    sessions = StudySession.query.filter_by(
        user_id=current_user.id,
        completed=False
    ).order_by(StudySession.scheduled_time).all()
    
    return render_template('schedule.html', sessions=sessions)

@app.route('/complete_session/<int:session_id>')
@login_required
def complete_session(session_id):
    session = StudySession.query.get_or_404(session_id)
    
    if session.user_id != current_user.id:
        flash('Unauthorized access', 'danger')
        return redirect(url_for('view_schedule'))
    
    session.completed = True
    
    # Create completion log
    log = CompletionLog(
        user_id=current_user.id,
        topic_id=session.topic_id,
        study_session_id=session_id,
        duration_actual=session.duration,
        completed_at=datetime.now()
    )
    db.session.add(log)
    db.session.commit()
    
    flash('Session marked as complete!', 'success')
    return redirect(url_for('view_schedule'))

@app.route('/chatbot', methods=['POST'])
@login_required
def chatbot_endpoint():
    try:
        user_message = request.json.get('message', '')
        response = chatbot.process_message(user_message, current_user.id)
        return jsonify({'response': response})
    except Exception as e:
        print(traceback.format_exc())
        return jsonify({'error': str(e)}), 500

@app.route('/calendar')
@login_required
def calendar_page():
    return render_template('calendar.html')

@app.route('/sync_calendar')
@login_required
def sync_calendar():
    try:
        sessions = StudySession.query.filter_by(
            user_id=current_user.id,
            completed=False
        ).all()
        
        # Get access token from session or request new one
        access_token = session.get('google_access_token')
        if not access_token:
            auth_url = calendar.get_authorization_url()
            return jsonify({'auth_required': True, 'auth_url': auth_url})
        
        calendar.set_access_token(access_token)
        
        # Sync sessions to Google Calendar
        synced_count = 0
        for session_obj in sessions:
            try:
                calendar.create_event(
                    session_obj.topic.name,
                    session_obj.scheduled_time,
                    session_obj.duration,
                    f"Study session for {session_obj.topic.subject.name}"
                )
                synced_count += 1
            except Exception as e:
                print(f"Error syncing session {session_obj.id}: {str(e)}")
        
        return jsonify({
            'success': True,
            'synced_count': synced_count,
            'message': f'Successfully synced {synced_count} sessions to Google Calendar'
        })
    except Exception as e:
        print(traceback.format_exc())
        return jsonify({'error': str(e)}), 500

@app.route('/callback')
@login_required
def oauth_callback():
    try:
        code = request.args.get('code')
        if code:
            token = calendar.handle_callback(code)
            session['google_access_token'] = token
            flash('Google Calendar connected successfully!', 'success')
        return redirect(url_for('calendar_page'))
    except Exception as e:
        flash(f'Error connecting to Google Calendar: {str(e)}', 'danger')
        return redirect(url_for('calendar_page'))

@app.route('/send_reminders')
@login_required
def send_reminders():
    try:
        # Get upcoming sessions in the next 24 hours
        upcoming = StudySession.query.filter(
            StudySession.user_id == current_user.id,
            StudySession.completed == False,
            StudySession.scheduled_time >= datetime.now(),
            StudySession.scheduled_time <= datetime.now() + timedelta(hours=24)
        ).all()
        
        sent_count = 0
        for session_obj in upcoming:
            try:
                subject_name = session_obj.topic.subject.name
                topic_name = session_obj.topic.name
                scheduled_time = session_obj.scheduled_time.strftime('%Y-%m-%d %H:%M')
                
                msg = Message(
                    'Study Session Reminder',
                    sender=app.config['MAIL_USERNAME'],
                    recipients=[current_user.email]
                )
                msg.body = f'''
Hello {current_user.username},

This is a reminder that you have a study session scheduled:

Subject: {subject_name}
Topic: {topic_name}
Time: {scheduled_time}
Duration: {session_obj.duration} hours

Stay focused and productive!
'''
                mail.send(msg)
                sent_count += 1
            except Exception as e:
                print(f"Error sending email: {str(e)}")
        
        return jsonify({
            'success': True,
            'sent_count': sent_count,
            'message': f'Sent {sent_count} reminder emails'
        })
    except Exception as e:
        print(traceback.format_exc())
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

