#!/usr/bin/env python3
"""
Test script to verify the Smart Study Planner app works correctly
"""

import sys
import os

def test_imports():
    """Test if all modules can be imported"""
    print("Testing imports...")
    
    try:
        from models import db, User, Subject, Topic, StudySession, CompletionLog
        print("[OK] Database models imported successfully")
    except Exception as e:
        print(f"[ERROR] Error importing models: {e}")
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
        from chatbot import StudyChatbot
        print("[OK] Chatbot imported successfully")
    except Exception as e:
        print(f"[ERROR] Error importing chatbot: {e}")
        return False
    
    try:
        from calendar_integration import GoogleCalendar
        print("[OK] Calendar integration imported successfully")
    except Exception as e:
        print(f"[ERROR] Error importing calendar integration: {e}")
        return False
    
    return True

def test_flask_app():
    """Test if Flask app can be created"""
    print("\nTesting Flask app creation...")
    
    try:
        from app import app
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
        from chatbot import StudyChatbot
        from app import app
        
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
    print("Smart Study Planner - Test Suite")
    print("=" * 40)
    
    tests = [
        test_imports,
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
    
    print("=" * 40)
    print(f"Tests passed: {passed}/{total}")
    
    if passed == total:
        print("[SUCCESS] All tests passed! The app is ready to use.")
        print("\nTo run the app:")
        print("1. Create a .env file with your configuration")
        print("2. Run: python app.py")
        print("3. Open: http://localhost:5000")
    else:
        print("[FAILED] Some tests failed. Please check the errors above.")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
