import sqlite3
import os
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

class Database:
    def __init__(self, db_path='study_planner.db'):
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Enable column access by name
        return conn
    
    def init_database(self):
        """Initialize database tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Create users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create subjects table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS subjects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                exam_date DATE,
                user_id INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            )
        ''')
        
        # Create topics table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS topics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                difficulty INTEGER DEFAULT 3,
                estimated_hours REAL DEFAULT 2.0,
                subject_id INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (subject_id) REFERENCES subjects (id) ON DELETE CASCADE
            )
        ''')
        
        # Create study_sessions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS study_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                topic_id INTEGER NOT NULL,
                scheduled_time TIMESTAMP NOT NULL,
                duration REAL DEFAULT 2.0,
                priority INTEGER DEFAULT 1,
                completed BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
                FOREIGN KEY (topic_id) REFERENCES topics (id) ON DELETE CASCADE
            )
        ''')
        
        # Create completion_logs table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS completion_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                topic_id INTEGER NOT NULL,
                study_session_id INTEGER,
                duration_actual REAL,
                completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                notes TEXT,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
                FOREIGN KEY (topic_id) REFERENCES topics (id) ON DELETE CASCADE,
                FOREIGN KEY (study_session_id) REFERENCES study_sessions (id) ON DELETE SET NULL
            )
        ''')
        
        conn.commit()
        conn.close()
    
    # User operations
    def create_user(self, username, email, password):
        """Create a new user"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        password_hash = generate_password_hash(password)
        cursor.execute('''
            INSERT INTO users (username, email, password_hash)
            VALUES (?, ?, ?)
        ''', (username, email, password_hash))
        
        user_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return user_id
    
    def get_user_by_email(self, email):
        """Get user by email"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
        user = cursor.fetchone()
        conn.close()
        return user
    
    def get_user_by_id(self, user_id):
        """Get user by ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
        user = cursor.fetchone()
        conn.close()
        return user
    
    def verify_password(self, password_hash, password):
        """Verify password"""
        return check_password_hash(password_hash, password)
    
    # Subject operations
    def create_subject(self, name, exam_date, user_id):
        """Create a new subject"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO subjects (name, exam_date, user_id)
            VALUES (?, ?, ?)
        ''', (name, exam_date, user_id))
        
        subject_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return subject_id
    
    def get_subjects_by_user(self, user_id):
        """Get all subjects for a user"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM subjects 
            WHERE user_id = ? 
            ORDER BY created_at DESC
        ''', (user_id,))
        subjects = cursor.fetchall()
        conn.close()
        return subjects
    
    def get_subject_by_id(self, subject_id, user_id):
        """Get subject by ID (with user verification)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM subjects 
            WHERE id = ? AND user_id = ?
        ''', (subject_id, user_id))
        subject = cursor.fetchone()
        conn.close()
        return subject
    
    def delete_subject(self, subject_id, user_id):
        """Delete subject (with user verification)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            DELETE FROM subjects 
            WHERE id = ? AND user_id = ?
        ''', (subject_id, user_id))
        
        deleted = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return deleted
    
    # Topic operations
    def create_topic(self, name, difficulty, estimated_hours, subject_id):
        """Create a new topic"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO topics (name, difficulty, estimated_hours, subject_id)
            VALUES (?, ?, ?, ?)
        ''', (name, difficulty, estimated_hours, subject_id))
        
        topic_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return topic_id
    
    def get_topics_by_subject(self, subject_id):
        """Get all topics for a subject"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM topics 
            WHERE subject_id = ? 
            ORDER BY created_at DESC
        ''', (subject_id,))
        topics = cursor.fetchall()
        conn.close()
        return topics
    
    def get_topic_by_id(self, topic_id):
        """Get topic by ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM topics WHERE id = ?', (topic_id,))
        topic = cursor.fetchone()
        conn.close()
        return topic
    
    def delete_topic(self, topic_id):
        """Delete topic"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM topics WHERE id = ?', (topic_id,))
        deleted = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return deleted
    
    # Study session operations
    def create_study_session(self, user_id, topic_id, scheduled_time, duration, priority):
        """Create a new study session"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO study_sessions (user_id, topic_id, scheduled_time, duration, priority)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, topic_id, scheduled_time, duration, priority))
        
        session_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return session_id
    
    def get_study_sessions_by_user(self, user_id, completed=None):
        """Get study sessions for a user"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if completed is not None:
            cursor.execute('''
                SELECT ss.*, t.name as topic_name, s.name as subject_name
                FROM study_sessions ss
                JOIN topics t ON ss.topic_id = t.id
                JOIN subjects s ON t.subject_id = s.id
                WHERE ss.user_id = ? AND ss.completed = ?
                ORDER BY ss.scheduled_time
            ''', (user_id, completed))
        else:
            cursor.execute('''
                SELECT ss.*, t.name as topic_name, s.name as subject_name
                FROM study_sessions ss
                JOIN topics t ON ss.topic_id = t.id
                JOIN subjects s ON t.subject_id = s.id
                WHERE ss.user_id = ?
                ORDER BY ss.scheduled_time
            ''', (user_id,))
        
        sessions = cursor.fetchall()
        conn.close()
        return sessions
    
    def get_upcoming_sessions(self, user_id, limit=5):
        """Get upcoming study sessions"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT ss.*, t.name as topic_name, s.name as subject_name
            FROM study_sessions ss
            JOIN topics t ON ss.topic_id = t.id
            JOIN subjects s ON t.subject_id = s.id
            WHERE ss.user_id = ? AND ss.completed = 0 AND ss.scheduled_time >= datetime('now')
            ORDER BY ss.scheduled_time
            LIMIT ?
        ''', (user_id, limit))
        
        sessions = cursor.fetchall()
        conn.close()
        return sessions
    
    def mark_session_complete(self, session_id, user_id):
        """Mark a study session as complete"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Update session
        cursor.execute('''
            UPDATE study_sessions 
            SET completed = 1 
            WHERE id = ? AND user_id = ?
        ''', (session_id, user_id))
        
        if cursor.rowcount > 0:
            # Get session details for completion log
            cursor.execute('''
                SELECT topic_id, duration FROM study_sessions 
                WHERE id = ?
            ''', (session_id,))
            session = cursor.fetchone()
            
            if session:
                # Create completion log
                cursor.execute('''
                    INSERT INTO completion_logs (user_id, topic_id, study_session_id, duration_actual)
                    VALUES (?, ?, ?, ?)
                ''', (user_id, session['topic_id'], session_id, session['duration']))
        
        conn.commit()
        conn.close()
        return cursor.rowcount > 0
    
    def delete_user_sessions(self, user_id):
        """Delete all incomplete sessions for a user"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            DELETE FROM study_sessions 
            WHERE user_id = ? AND completed = 0
        ''', (user_id,))
        
        deleted = cursor.rowcount
        conn.commit()
        conn.close()
        return deleted
    
    # Statistics operations
    def get_user_stats(self, user_id):
        """Get user statistics"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Total sessions
        cursor.execute('SELECT COUNT(*) as total FROM study_sessions WHERE user_id = ?', (user_id,))
        total_sessions = cursor.fetchone()['total']
        
        # Completed sessions
        cursor.execute('SELECT COUNT(*) as completed FROM completion_logs WHERE user_id = ?', (user_id,))
        completed_sessions = cursor.fetchone()['completed']
        
        # Subjects count
        cursor.execute('SELECT COUNT(*) as subjects FROM subjects WHERE user_id = ?', (user_id,))
        subjects_count = cursor.fetchone()['subjects']
        
        # Completion rate
        completion_rate = (completed_sessions / total_sessions * 100) if total_sessions > 0 else 0
        
        conn.close()
        return {
            'total_sessions': total_sessions,
            'completed_sessions': completed_sessions,
            'subjects_count': subjects_count,
            'completion_rate': round(completion_rate, 1)
        }
    
    def get_weekly_productivity(self, user_id):
        """Get weekly productivity data"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Get completion logs from the last 7 days
        cursor.execute('''
            SELECT DATE(completed_at) as date, COUNT(*) as count
            FROM completion_logs 
            WHERE user_id = ? AND completed_at >= date('now', '-7 days')
            GROUP BY DATE(completed_at)
            ORDER BY date
        ''', (user_id,))
        
        results = cursor.fetchall()
        conn.close()
        
        # Create daily productivity dict
        daily_productivity = {}
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        
        for day in days:
            daily_productivity[day] = 0
        
        for result in results:
            date_obj = datetime.strptime(result['date'], '%Y-%m-%d')
            day_name = days[date_obj.weekday()]
            daily_productivity[day_name] = result['count']
        
        return daily_productivity
    
    def get_all_topics_for_scheduling(self, user_id):
        """Get all topics with subject info for scheduling"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT t.id as topic_id, s.name as subject, t.name as topic, 
                   t.difficulty, s.exam_date, t.estimated_hours
            FROM topics t
            JOIN subjects s ON t.subject_id = s.id
            WHERE s.user_id = ?
        ''', (user_id,))
        
        topics = cursor.fetchall()
        conn.close()
        return topics

