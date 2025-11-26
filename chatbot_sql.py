import os
import json
from database import Database
from datetime import datetime

class StudyChatbot:
    """
    AI-powered chatbot using OpenAI API for natural language interaction
    """
    
    def __init__(self):
        self.api_key = os.getenv('OPENAI_API_KEY')
        self.conversation_history = {}
        self.db = Database()
    
    def process_message(self, user_message, user_id):
        """
        Process user message and return appropriate response
        """
        user_message_lower = user_message.lower().strip()
        
        # Store conversation context for this user
        if user_id not in self.conversation_history:
            self.conversation_history[user_id] = []
        
        # Check for common commands (fallback to OpenAI if not matched)
        response = self._handle_simple_commands(user_message_lower, user_id)
        
        if response:
            return response
        
        # If OpenAI API key is available, use GPT for more complex queries
        if self.api_key:
            try:
                return self._process_with_openai(user_message, user_id)
            except Exception as e:
                print(f"OpenAI error: {str(e)}")
                return self._get_fallback_response(user_message, user_id)
        
        return self._get_fallback_response(user_message, user_id)
    
    def _handle_simple_commands(self, message, user_id):
        """
        Handle simple command patterns without needing AI
        """
        # Get today's schedule
        if any(phrase in message for phrase in ["today", "today's schedule", "show today", "what today"]):
            sessions = self.db.get_study_sessions_by_user(user_id, completed=False)
            
            # Filter for today
            today_sessions = []
            today = datetime.now().date()
            for session in sessions:
                session_date = datetime.fromisoformat(session['scheduled_time']).date()
                if session_date == today:
                    today_sessions.append(session)
            
            if not today_sessions:
                return "You have no study sessions scheduled for today. Would you like to generate a schedule?"
            
            response = "Here's your schedule for today:\n\n"
            for session in today_sessions[:5]:
                session_time = datetime.fromisoformat(session['scheduled_time'])
                response += f"• {session['subject_name']} - {session['topic_name']}\n"
                response += f"  Time: {session_time.strftime('%I:%M %p')}\n"
                response += f"  Duration: {session['duration']} hours\n\n"
            
            return response
        
        # Show upcoming exams
        if any(phrase in message for phrase in ["upcoming exams", "exams coming", "exam dates"]):
            subjects = self.db.get_subjects_by_user(user_id)
            
            upcoming_exams = []
            today = datetime.now().date()
            for subject in subjects:
                if subject['exam_date'] and subject['exam_date'] >= today:
                    upcoming_exams.append(subject)
            
            if not upcoming_exams:
                return "No upcoming exams scheduled."
            
            response = "Upcoming exams:\n\n"
            for subject in upcoming_exams[:5]:
                exam_date = datetime.fromisoformat(subject['exam_date']).strftime('%B %d, %Y')
                response += f"• {subject['name']}: {exam_date}\n"
            
            return response
        
        # Show completion rate
        if any(phrase in message for phrase in ["progress", "completion", "how many completed", "productivity"]):
            stats = self.db.get_user_stats(user_id)
            
            return f"Your completion rate: {stats['completed_sessions']}/{stats['total_sessions']} sessions ({stats['completion_rate']}%)\nKeep up the great work!"
        
        # What should I study next
        if any(phrase in message for phrase in ["what next", "study next", "next topic", "should i revise"]):
            upcoming_sessions = self.db.get_upcoming_sessions(user_id, 1)
            
            if upcoming_sessions:
                session = upcoming_sessions[0]
                session_time = datetime.fromisoformat(session['scheduled_time'])
                return f"Your next study session is:\n{session['subject_name']} - {session['topic_name']}\nTime: {session_time.strftime('%I:%M %p')}"
            else:
                return "No upcoming sessions. Would you like to generate a new schedule?"
        
        return None
    
    def _process_with_openai(self, message, user_id):
        """
        Process complex queries using OpenAI API
        """
        try:
            import openai
            
            openai.api_key = self.api_key
            
            # Build context from user's data
            context = self._build_context(user_id)
            
            system_prompt = f"""You are a helpful study assistant. You have access to the following information about the user's study schedule:

{context}

Respond naturally and helpfully to the user's queries about their schedule, progress, or study plans."""
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": message}
                ],
                max_tokens=200,
                temperature=0.7
            )
            
            return response.choices[0].message.content
        except Exception as e:
            print(f"OpenAI API error: {str(e)}")
            raise
    
    def _build_context(self, user_id):
        """
        Build context string from user's study data
        """
        sessions = self.db.get_upcoming_sessions(user_id, 5)
        
        context = "Upcoming sessions:\n"
        for session in sessions:
            session_time = datetime.fromisoformat(session['scheduled_time'])
            context += f"- {session['subject_name']}: {session['topic_name']} at {session_time.strftime('%I:%M %p')}\n"
        
        return context
    
    def _get_fallback_response(self, message, user_id):
        """
        Fallback response when OpenAI is not available
        """
        return """I can help you with:
• Viewing today's schedule
• Checking upcoming exams
• Viewing your progress
• Finding your next study topic

Try asking: "Show today's schedule" or "What should I study next?" """

