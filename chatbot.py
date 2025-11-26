import os
import json
from models import db, StudySession, CompletionLog, Topic, Subject
from datetime import datetime

class StudyChatbot:
    """
    AI-powered chatbot using OpenAI API for natural language interaction
    """
    
    def __init__(self):
        self.api_key = os.getenv('OPENAI_API_KEY')
        self.conversation_history = {}
    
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
            sessions = StudySession.query.filter_by(
                user_id=user_id,
                completed=False
            ).filter(
                StudySession.scheduled_time >= datetime.now().date()
            ).order_by(StudySession.scheduled_time).all()
            
            if not sessions:
                return "You have no study sessions scheduled for today. Would you like to generate a schedule?"
            
            response = "Here's your schedule for today:\n\n"
            for session in sessions[:5]:
                response += f"• {session.topic.subject.name} - {session.topic.name}\n"
                response += f"  Time: {session.scheduled_time.strftime('%I:%M %p')}\n"
                response += f"  Duration: {session.duration} hours\n\n"
            
            return response
        
        # Show upcoming exams
        if any(phrase in message for phrase in ["upcoming exams", "exams coming", "exam dates"]):
            from models import Subject
            subjects = Subject.query.filter_by(user_id=user_id).filter(
                Subject.exam_date >= datetime.now().date()
            ).order_by(Subject.exam_date).limit(5).all()
            
            if not subjects:
                return "No upcoming exams scheduled."
            
            response = "Upcoming exams:\n\n"
            for subject in subjects:
                response += f"• {subject.name}: {subject.exam_date.strftime('%B %d, %Y')}\n"
            
            return response
        
        # Show completion rate
        if any(phrase in message for phrase in ["progress", "completion", "how many completed", "productivity"]):
            completed = CompletionLog.query.filter_by(user_id=user_id).count()
            total = StudySession.query.filter_by(user_id=user_id).count()
            rate = (completed / total * 100) if total > 0 else 0
            
            return f"Your completion rate: {completed}/{total} sessions ({rate:.1f}%)\nKeep up the great work!"
        
        # What should I study next
        if any(phrase in message for phrase in ["what next", "study next", "next topic", "should i revise"]):
            next_session = StudySession.query.filter_by(
                user_id=user_id,
                completed=False
            ).filter(
                StudySession.scheduled_time > datetime.now()
            ).order_by(StudySession.scheduled_time).first()
            
            if next_session:
                return f"Your next study session is:\n{next_session.topic.subject.name} - {next_session.topic.name}\nTime: {next_session.scheduled_time.strftime('%I:%M %p')}"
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
        sessions = StudySession.query.filter_by(
            user_id=user_id,
            completed=False
        ).limit(5).all()
        
        context = "Upcoming sessions:\n"
        for session in sessions:
            context += f"- {session.topic.subject.name}: {session.topic.name} at {session.scheduled_time}\n"
        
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

