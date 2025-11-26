#!/usr/bin/env python3
"""
Test script to verify the Smart Study Planner SQL app works correctly
"""

import sys
import os

def test_imports():
    """Test if all modules can be imported"""
    print("Testing imports...")
    
    try:
        from database import Database
        print("[OK] Database module imported successfully")
    except Exception as e:
        print(f"[ERROR] Error importing database: {e}")
        return False
    
    try:
        from forms import LoginForm, RegisterForm, SubjectForm, TopicForm
        print("[OK] Forms imported successfully")
    except Exception as e:
        print(f"[ERROR] Error importing forms: {e}")
        return False
    
    try:
        from ai_scheduler import SmartScheduler
        print("[OK] AI scheduler imported successfully")
    except Exception as e:
        print(f"[ERROR] Error importing AI scheduler: {e}")
        return False
    
    try:
        from chatbot_sql import StudyChatbot
        print("[OK] SQL chatbot imported successfully")
    except Exception as e:
        print(f"[ERROR] Error importing SQL chatbot: {e}")
        return False
    
    try:
        from calendar_integration import GoogleCalendar
        print("[OK] Calendar integration imported successfully")
    except Exception as e:
        print(f"[ERROR] Error importing calendar integration: {e}")
        return False
    
    return True

def test_database():
    """Test database operations"""
    print("\nTesting database operations...")
    
    try:
        from database import Database
        db = Database('test_study_planner.db')
        print("[OK] Database initialized successfully")
        
        # Test user creation
        user_id = db.create_user('testuser', 'test@example.com', 'testpass')
        if user_id:
            print("[OK] User creation works")
        else:
            print("[ERROR] User creation failed")
            return False
        
        # Test user retrieval
        user = db.get_user_by_email('test@example.com')
        if user:
            print("[OK] User retrieval works")
        else:
            print("[ERROR] User retrieval failed")
            return False
        
        # Test subject creation
        subject_id = db.create_subject('Test Subject', '2024-12-31', user_id)
        if subject_id:
            print("[OK] Subject creation works")
        else:
            print("[ERROR] Subject creation failed")
            return False
        
        # Test topic creation
        topic_id = db.create_topic('Test Topic', 3, 2.0, subject_id)
        if topic_id:
            print("[OK] Topic creation works")
        else:
            print("[ERROR] Topic creation failed")
            return False
        
        # Test study session creation
        session_id = db.create_study_session(user_id, topic_id, '2024-01-01 10:00:00', 2.0, 3)
        if session_id:
            print("[OK] Study session creation works")
        else:
            print("[ERROR] Study session creation failed")
            return False
        
        # Test statistics
        stats = db.get_user_stats(user_id)
        if stats['total_sessions'] > 0:
            print("[OK] Statistics calculation works")
        else:
            print("[ERROR] Statistics calculation failed")
            return False
        
        # Clean up test database
        os.remove('test_study_planner.db')
        print("[OK] Database cleanup completed")
        
        return True
    except Exception as e:
        print(f"[ERROR] Error testing database: {e}")
        return False

def test_flask_app():
    """Test if Flask app can be created"""
    print("\nTesting Flask app creation...")
    
    try:
        from app_sql import app
        print("[OK] Flask app created successfully")
        
        # Test if we can get the app context
        with app.app_context():
            print("[OK] App context works")
        
        return True
    except Exception as e:
        print(f"[ERROR] Error creating Flask app: {e}")
        return False

def test_ai_scheduler():
    """Test AI scheduler functionality"""
    print("\nTesting AI scheduler...")
    
    try:
        from ai_scheduler import SmartScheduler
        scheduler = SmartScheduler()
        
        # Test with sample data
        topics = [
            {
                'topic_id': 1,
                'subject': 'Math',
                'topic': 'Algebra',
                'difficulty': 3,
                'exam_date': '2024-12-15',
                'estimated_hours': 4
            }
        ]
        
        schedule = scheduler.generate_schedule(topics, 4, 7)
        print(f"[OK] AI scheduler generated {len(schedule)} sessions")
        return True
    except Exception as e:
        print(f"[ERROR] Error testing AI scheduler: {e}")
        return False

def test_chatbot():
    """Test chatbot functionality"""
    print("\nTesting chatbot...")
    
    try:
        from chatbot_sql import StudyChatbot
        from app_sql import app
        
        chatbot = StudyChatbot()
        
        # Test simple command with app context
        with app.app_context():
            response = chatbot.process_message("show today's schedule", 1)
            print(f"[OK] Chatbot responded: {response[:50]}...")
        return True
    except Exception as e:
        print(f"[ERROR] Error testing chatbot: {e}")
        return False

def main():
    """Run all tests"""
    print("Smart Study Planner SQL - Test Suite")
    print("=" * 45)
    
    tests = [
        test_imports,
        test_database,
        test_flask_app,
        test_ai_scheduler,
        test_chatbot
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 45)
    print(f"Tests passed: {passed}/{total}")
    
    if passed == total:
        print("[SUCCESS] All tests passed! The SQL app is ready to use.")
        print("\nTo run the SQL app:")
        print("1. Create a .env file with your configuration")
        print("2. Run: python app_sql.py")
        print("3. Open: http://localhost:5000")
    else:
        print("[FAILED] Some tests failed. Please check the errors above.")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())

