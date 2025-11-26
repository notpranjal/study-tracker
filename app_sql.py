from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user, UserMixin
from flask_mail import Mail, Message
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta
import json
from database import Database
from forms import LoginForm, RegisterForm, SubjectForm, TopicForm
from ai_scheduler import SmartScheduler
from chatbot_sql import StudyChatbot
from calendar_integration import GoogleCalendar
import traceback

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')

# Email configuration
app.config['MAIL_SERVER'] = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
app.config['MAIL_PORT'] = int(os.getenv('MAIL_PORT', 587))
app.config['MAIL_USE_TLS'] = os.getenv('MAIL_USE_TLS', 'True').lower() == 'true'
app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')

# Initialize extensions
db = Database()
mail = Mail(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'

# Initialize AI components
scheduler = SmartScheduler()
chatbot = StudyChatbot()
calendar = GoogleCalendar()

class User(UserMixin):
    def __init__(self, user_data):
        self.id = user_data['id']
        self.username = user_data['username']
        self.email = user_data['email']
        self.password_hash = user_data['password_hash']

@login_manager.user_loader
def load_user(user_id):
    user_data = db.get_user_by_id(int(user_id))
    if user_data:
        return User(user_data)
    return None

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
        # Check if email already exists
        existing_user = db.get_user_by_email(form.email.data)
        if existing_user:
            flash('Email already registered', 'danger')
            return render_template('register.html', form=form)
        
        # Create new user
        user_id = db.create_user(
            form.username.data,
            form.email.data,
            form.password.data
        )
        
        if user_id:
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        else:
            flash('Registration failed. Please try again.', 'danger')
    
    return render_template('register.html', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user_data = db.get_user_by_email(form.email.data)
        if user_data and db.verify_password(user_data['password_hash'], form.password.data):
            user = User(user_data)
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
    # Get user statistics
    stats = db.get_user_stats(current_user.id)
    
    # Get subjects
    subjects = db.get_subjects_by_user(current_user.id)
    
    # Get upcoming sessions
    upcoming_sessions_raw = db.get_upcoming_sessions(current_user.id, 5)
    
    # Convert Row objects to dictionaries and format dates
    upcoming_sessions = []
    for session in upcoming_sessions_raw:
        session_dict = dict(session)
        # Format scheduled_time
        if session_dict['scheduled_time']:
            try:
                dt = datetime.fromisoformat(session_dict['scheduled_time'])
                # store datetime object back so templates that expect a datetime can use strftime
                session_dict['scheduled_time'] = dt
                session_dict['formatted_time'] = dt.strftime('%I:%M %p')
            except:
                session_dict['formatted_time'] = session_dict['scheduled_time']
        upcoming_sessions.append(session_dict)

    # Build reminders list (sessions in the next 24 hours)
    reminders = []
    try:
        now = datetime.now()
        horizon = now + timedelta(hours=24)
        for s in upcoming_sessions:
            sched = s.get('scheduled_time')
            sched_dt = None
            if isinstance(sched, str):
                try:
                    sched_dt = datetime.fromisoformat(sched)
                except Exception:
                    try:
                        sched_dt = datetime.strptime(sched, '%Y-%m-%d %H:%M:%S')
                    except Exception:
                        sched_dt = None
            else:
                sched_dt = sched

            if sched_dt and now <= sched_dt <= horizon:
                # include a display-friendly formatted_time
                s['scheduled_time'] = sched_dt
                s['formatted_time'] = sched_dt.strftime('%I:%M %p')
                reminders.append(s)
    except Exception:
        # On any parsing error, leave reminders empty
        reminders = []
    
    # Get weekly productivity data
    daily_productivity = db.get_weekly_productivity(current_user.id)
    
    return render_template('dashboard.html',
                         subjects=subjects,
                         upcoming_sessions=upcoming_sessions,
                         reminders=reminders,
                         total_completed=stats['completed_sessions'],
                         completion_rate=stats['completion_rate'],
                         daily_productivity=daily_productivity,
                         total_tasks=stats['total_sessions'])


@app.route('/api/upcoming_reminders')
@login_required
def api_upcoming_reminders():
    """Return upcoming study sessions for the current user as JSON.
    This endpoint is used by the frontend to show reminder notifications.
    """
    try:
        # Fetch upcoming sessions (use a reasonable limit)
        rows = db.get_upcoming_sessions(current_user.id, 50)
        sessions = []
        for r in rows:
            s = dict(r)
            # Normalize scheduled_time to ISO string when possible
            sched = s.get('scheduled_time')
            iso_time = None
            if sched:
                if isinstance(sched, str):
                    # try parsing string and then reformat
                    try:
                        from datetime import datetime
                        dt = datetime.fromisoformat(sched)
                        iso_time = dt.isoformat()
                    except Exception:
                        iso_time = sched
                else:
                    try:
                        iso_time = sched.isoformat()
                    except Exception:
                        iso_time = str(sched)

            sessions.append({
                'id': s.get('id'),
                'subject_name': s.get('subject_name'),
                'topic_name': s.get('topic_name'),
                'scheduled_time': iso_time,
                'duration': s.get('duration'),
                'priority': s.get('priority')
            })

        return jsonify({'count': len(sessions), 'sessions': sessions})
    except Exception as e:
        print(traceback.format_exc())
        return jsonify({'error': str(e)}), 500

@app.route('/subjects', methods=['GET', 'POST'])
@login_required
def subjects():
    form = SubjectForm()
    if form.validate_on_submit():
        subject_id = db.create_subject(
            form.name.data,
            form.exam_date.data,
            current_user.id
        )
        if subject_id:
            flash('Subject added successfully!', 'success')
            return redirect(url_for('subjects'))
        else:
            flash('Failed to add subject. Please try again.', 'danger')
    
    user_subjects = db.get_subjects_by_user(current_user.id)
    # Convert subjects to dict and format dates
    formatted_subjects = []
    for subj in user_subjects:
        subj_dict = dict(subj)
        # Format exam_date if it exists
        if subj_dict['exam_date']:
            try:
                # Try to parse and reformat the date
                date_obj = datetime.strptime(subj_dict['exam_date'], '%Y-%m-%d')
                subj_dict['exam_date'] = date_obj.strftime('%B %d, %Y')
            except:
                # Keep original if parsing fails
                pass
        # Get topic count for this subject
        topics = db.get_topics_by_subject(subj_dict['id'])
        subj_dict['topic_count'] = len(topics)
        formatted_subjects.append(subj_dict)
    
    return render_template('subjects.html', form=form, subjects=formatted_subjects)

@app.route('/subjects/<int:subject_id>/topics', methods=['GET', 'POST'])
@login_required
def topics(subject_id):
    # Verify subject ownership
    subject = db.get_subject_by_id(subject_id, current_user.id)
    if not subject:
        flash('Subject not found or unauthorized access', 'danger')
        return redirect(url_for('subjects'))
    
    form = TopicForm()
    if form.validate_on_submit():
        topic_id = db.create_topic(
            form.name.data,
            form.difficulty.data,
            form.estimated_hours.data,
            subject_id
        )
        if topic_id:
            flash('Topic added successfully!', 'success')
            return redirect(url_for('topics', subject_id=subject_id))
        else:
            flash('Failed to add topic. Please try again.', 'danger')
    
    topics_raw = db.get_topics_by_subject(subject_id)
    # Convert Row objects to dictionaries
    topics = [dict(topic) for topic in topics_raw]
    
    # Convert subject to dict as well
    subject_dict = dict(subject)
    
    return render_template('topics.html', form=form, subject=subject_dict, topics=topics)

@app.route('/delete_subject/<int:subject_id>')
@login_required
def delete_subject(subject_id):
    if db.delete_subject(subject_id, current_user.id):
        flash('Subject deleted successfully!', 'success')
    else:
        flash('Subject not found or unauthorized access', 'danger')
    return redirect(url_for('subjects'))

@app.route('/delete_topic/<int:topic_id>')
@login_required
def delete_topic(topic_id):
    if db.delete_topic(topic_id):
        flash('Topic deleted successfully!', 'success')
    else:
        flash('Topic not found', 'danger')
    return redirect(url_for('subjects'))

@app.route('/generate_schedule', methods=['GET', 'POST'])
@login_required
def generate_schedule():
    if request.method == 'POST':
        try:
            available_hours = float(request.json.get('available_hours', 4))
            days_ahead = int(request.json.get('days_ahead', 7))
            
            # Get user's topics
            topics_data = db.get_all_topics_for_scheduling(current_user.id)
            
            if not topics_data:
                return jsonify({'error': 'Please add subjects and topics first'}), 400
            
            # Convert to list of dicts for scheduler
            topics = []
            for topic in topics_data:
                # Handle exam_date - it's already a string from SQLite
                exam_date = topic['exam_date']
                if exam_date and isinstance(exam_date, str):
                    # Already a string from SQLite, use as is
                    exam_date_str = exam_date
                elif exam_date:
                    # It's a date object, convert to string
                    exam_date_str = exam_date.isoformat()
                else:
                    exam_date_str = None
                
                topics.append({
                    'topic_id': topic['topic_id'],
                    'subject': topic['subject'],
                    'topic': topic['topic'],
                    'difficulty': topic['difficulty'],
                    'exam_date': exam_date_str,
                    'estimated_hours': topic['estimated_hours']
                })
            
            # Generate schedule using AI scheduler
            schedule = scheduler.generate_schedule(topics, available_hours, days_ahead)
            
            # Delete existing incomplete sessions
            db.delete_user_sessions(current_user.id)
            
            # Save new schedule to database
            for session in schedule:
                db.create_study_session(
                    current_user.id,
                    session['topic_id'],
                    session['datetime'],
                    session['duration'],
                    session['priority']
                )
            
            return jsonify({'success': True, 'schedule': schedule})
        except Exception as e:
            print(traceback.format_exc())
            return jsonify({'error': str(e)}), 500
    
    return render_template('generate_schedule.html')

@app.route('/schedule')
@login_required
def view_schedule():
    sessions = db.get_study_sessions_by_user(current_user.id, completed=False)
    # Convert Row objects to dictionaries
    formatted_sessions = []
    for session in sessions:
        session_dict = dict(session)
        # Parse and format scheduled_time
        if session_dict['scheduled_time']:
            try:
                dt = datetime.fromisoformat(session_dict['scheduled_time'])
                session_dict['scheduled_time'] = dt
                session_dict['formatted_time'] = dt.strftime('%B %d, %Y')
                session_dict['formatted_time_short'] = dt.strftime('%I:%M %p')
            except:
                session_dict['formatted_time'] = session_dict['scheduled_time']
                session_dict['formatted_time_short'] = session_dict['scheduled_time']
        formatted_sessions.append(session_dict)
    return render_template('schedule.html', sessions=formatted_sessions)

@app.route('/complete_session/<int:session_id>')
@login_required
def complete_session(session_id):
    if db.mark_session_complete(session_id, current_user.id):
        flash('Session marked as complete!', 'success')
    else:
        flash('Session not found or unauthorized access', 'danger')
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
        sessions = db.get_study_sessions_by_user(current_user.id, completed=False)
        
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
                # Parse scheduled_time - handle both string and datetime formats
                scheduled_time_str = session_obj['scheduled_time']
                if isinstance(scheduled_time_str, str):
                    # Try parsing different datetime formats
                    try:
                        session_time = datetime.fromisoformat(scheduled_time_str)
                    except ValueError:
                        # Try other common formats
                        try:
                            session_time = datetime.strptime(scheduled_time_str, '%Y-%m-%d %H:%M:%S')
                        except ValueError:
                            session_time = datetime.strptime(scheduled_time_str, '%Y-%m-%d %H:%M')
                else:
                    session_time = scheduled_time_str
                
                calendar.create_event(
                    session_obj['topic_name'],
                    session_time,
                    session_obj['duration'],
                    f"Study session for {session_obj['subject_name']}"
                )
                synced_count += 1
            except Exception as e:
                print(f"Error syncing session {session_obj['id']}: {str(e)}")
        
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
        upcoming = db.get_study_sessions_by_user(current_user.id, completed=False)
        
        # Filter for next 24 hours
        now = datetime.now()
        next_24h = now + timedelta(hours=24)
        
        upcoming_24h = []
        for session in upcoming:
            # Parse scheduled_time - handle string format from SQLite
            scheduled_time_str = session['scheduled_time']
            if isinstance(scheduled_time_str, str):
                try:
                    session_time = datetime.fromisoformat(scheduled_time_str)
                except ValueError:
                    # Try alternative datetime formats
                    try:
                        session_time = datetime.strptime(scheduled_time_str, '%Y-%m-%d %H:%M:%S')
                    except ValueError:
                        session_time = datetime.strptime(scheduled_time_str, '%Y-%m-%d %H:%M')
            else:
                session_time = scheduled_time_str
            
            if now <= session_time <= next_24h:
                upcoming_24h.append(session)
        
        sent_count = 0
        for session_obj in upcoming_24h:
            try:
                subject_name = session_obj['subject_name']
                topic_name = session_obj['topic_name']
                
                # Parse scheduled_time and format it
                scheduled_time_str = session_obj['scheduled_time']
                if isinstance(scheduled_time_str, str):
                    try:
                        scheduled_time = datetime.fromisoformat(scheduled_time_str).strftime('%Y-%m-%d %H:%M')
                    except ValueError:
                        try:
                            scheduled_time = datetime.strptime(scheduled_time_str, '%Y-%m-%d %H:%M:%S').strftime('%Y-%m-%d %H:%M')
                        except ValueError:
                            scheduled_time = datetime.strptime(scheduled_time_str, '%Y-%m-%d %H:%M').strftime('%Y-%m-%d %H:%M')
                else:
                    scheduled_time = scheduled_time_str.strftime('%Y-%m-%d %H:%M')
                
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
Duration: {session_obj['duration']} hours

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
