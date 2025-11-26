from datetime import datetime, timedelta
import math

class SmartScheduler:
    """
    AI-powered scheduling algorithm that optimizes study plans based on:
    - Topic difficulty
    - Exam dates (urgency)
    - Available time slots
    - Priority balancing
    """
    
    def __init__(self):
        pass
    
    def generate_schedule(self, topics, available_hours_per_day, days_ahead=7):
        """
        Generate an optimized study schedule
        
        Args:
            topics: List of dictionaries with topic info
            available_hours_per_day: Hours available per day
            days_ahead: Number of days to schedule ahead
        
        Returns:
            List of scheduled sessions with datetime, topic, duration, priority
        """
        if not topics:
            return []
        
        schedule = []
        current_date = datetime.now()
        
        # Calculate priority scores for all topics
        topic_priorities = self._calculate_priorities(topics, current_date)
        
        # Sort topics by priority (highest first)
        sorted_topics = sorted(topic_priorities, key=lambda x: x['priority'], reverse=True)
        
        # Distribute topics across available days
        for day_offset in range(days_ahead):
            current_day = current_date + timedelta(days=day_offset)
            
            # Skip weekends (optional - can be made configurable)
            # if current_day.weekday() >= 5:
            #     continue
            
            day_start = current_day.replace(hour=9, minute=0)  # Start at 9 AM
            remaining_hours = available_hours_per_day
            
            # Schedule topics for this day
            for topic_data in sorted_topics:
                if remaining_hours <= 0:
                    break
                
                # Check if topic still needs scheduling
                total_scheduled = sum(1 for s in schedule if s['topic_id'] == topic_data['topic_id'])
                estimated_sessions = math.ceil(topic_data['estimated_hours'] / 2)  # Assume 2-hour sessions
                
                if total_scheduled >= estimated_sessions:
                    continue
                
                # Determine session duration
                session_duration = min(2.0, remaining_hours, topic_data['estimated_hours'] - (total_scheduled * 2))
                
                if session_duration >= 0.5:  # Minimum 30 minutes
                    session = {
                        'datetime': day_start.isoformat(),
                        'topic_id': topic_data['topic_id'],
                        'subject': topic_data['subject'],
                        'topic': topic_data['topic'],
                        'duration': round(session_duration, 1),
                        'priority': topic_data['priority']
                    }
                    schedule.append(session)
                    
                    # Move to next time slot
                    remaining_hours -= session_duration
                    day_start = day_start + timedelta(hours=session_duration + 0.5)  # 30 min break
        
        return schedule
    
    def _calculate_priorities(self, topics, current_date):
        """
        Calculate priority scores for topics based on multiple factors
        """
        priorities = []
        
        for topic in topics:
            priority = 0
            
            # Factor 1: Difficulty (harder topics get higher priority)
            difficulty_score = topic['difficulty'] * 10  # 0-50 points
            priority += difficulty_score
            
            # Factor 2: Exam urgency (closer exams get higher priority)
            urgency_score = 0
            if topic.get('exam_date'):
                exam_date = datetime.fromisoformat(topic['exam_date'])
                days_until_exam = (exam_date - current_date).days
                
                if days_until_exam <= 0:
                    urgency_score = 100  # Exam is today or past
                elif days_until_exam <= 7:
                    urgency_score = 80   # Exam within a week
                elif days_until_exam <= 14:
                    urgency_score = 60   # Exam within two weeks
                elif days_until_exam <= 30:
                    urgency_score = 40   # Exam within a month
                else:
                    urgency_score = 20   # Exam far away
            
            priority += urgency_score
            
            # Factor 3: Estimated time (longer topics get slightly higher priority)
            time_score = min(topic['estimated_hours'] * 5, 25)  # Up to 25 points
            priority += time_score
            
            # Factor 4: Balanced distribution (give slightly random variation)
            import random
            priority += random.uniform(-5, 5)
            
            priorities.append({
                'topic_id': topic['topic_id'],
                'subject': topic['subject'],
                'topic': topic['topic'],
                'difficulty': topic['difficulty'],
                'estimated_hours': topic['estimated_hours'],
                'priority': round(priority, 2)
            })
        
        return priorities
    
    def reschedule_topic(self, topic_id, new_datetime, schedule):
        """
        Reschedule a specific topic to a new datetime
        """
        for session in schedule:
            if session['topic_id'] == topic_id and session['datetime'] > datetime.now().isoformat():
                session['datetime'] = new_datetime
                return True
        return False
    
    def get_next_revision_topic(self, user_id, completed_topics):
        """
        Suggest which topic to revise next based on:
        - Time since last review (spaced repetition)
        - Difficulty level
        - Exam proximity
        """
        # Simple logic: prioritize topics that were completed longest ago
        # In a full implementation, this could use spaced repetition algorithms
        
        if not completed_topics:
            return None
        
        # Sort by completion date (oldest first for revision)
        sorted_topics = sorted(completed_topics, key=lambda x: x.get('completed_at', datetime.min))
        
        # Also consider difficulty and exam dates
        for topic in sorted_topics:
            days_since_completion = (datetime.now() - topic.get('completed_at', datetime.now())).days
            
            # Priority topics for revision:
            # 1. Completed > 7 days ago
            # 2. High difficulty (4-5)
            # 3. Exam approaching within 2 weeks
            if days_since_completion >= 7 or topic.get('difficulty', 3) >= 4:
                return topic
        
        return sorted_topics[0] if sorted_topics else None


