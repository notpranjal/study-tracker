# SQL Query Examples for Smart Study Planner

## 📊 Useful SQL Queries

### 1. User Statistics

```sql
-- Get user's completion rate
SELECT 
    COUNT(ss.id) as total_sessions,
    COUNT(cl.id) as completed_sessions,
    ROUND(COUNT(cl.id) * 100.0 / COUNT(ss.id), 1) as completion_rate
FROM study_sessions ss
LEFT JOIN completion_logs cl ON ss.id = cl.study_session_id
WHERE ss.user_id = ?;
```

### 2. Weekly Productivity

```sql
-- Get daily completion counts for the last 7 days
SELECT 
    DATE(completed_at) as date,
    COUNT(*) as sessions_completed
FROM completion_logs 
WHERE user_id = ? 
    AND completed_at >= date('now', '-7 days')
GROUP BY DATE(completed_at)
ORDER BY date;
```

### 3. Upcoming Sessions

```sql
-- Get upcoming study sessions with subject and topic names
SELECT 
    ss.*,
    t.name as topic_name,
    s.name as subject_name
FROM study_sessions ss
JOIN topics t ON ss.topic_id = t.id
JOIN subjects s ON t.subject_id = s.id
WHERE ss.user_id = ? 
    AND ss.completed = 0 
    AND ss.scheduled_time >= datetime('now')
ORDER BY ss.scheduled_time
LIMIT 5;
```

### 4. Subject Progress

```sql
-- Get progress for each subject
SELECT 
    s.name as subject_name,
    COUNT(t.id) as total_topics,
    COUNT(ss.id) as scheduled_sessions,
    COUNT(cl.id) as completed_sessions
FROM subjects s
LEFT JOIN topics t ON s.id = t.subject_id
LEFT JOIN study_sessions ss ON t.id = ss.topic_id
LEFT JOIN completion_logs cl ON ss.id = cl.study_session_id
WHERE s.user_id = ?
GROUP BY s.id, s.name;
```

### 5. Difficulty Analysis

```sql
-- Analyze study patterns by difficulty
SELECT 
    t.difficulty,
    COUNT(ss.id) as sessions_scheduled,
    COUNT(cl.id) as sessions_completed,
    AVG(ss.duration) as avg_duration,
    ROUND(COUNT(cl.id) * 100.0 / COUNT(ss.id), 1) as completion_rate
FROM topics t
JOIN study_sessions ss ON t.id = ss.topic_id
LEFT JOIN completion_logs cl ON ss.id = cl.study_session_id
WHERE ss.user_id = ?
GROUP BY t.difficulty
ORDER BY t.difficulty;
```

### 6. Time-based Analysis

```sql
-- Study sessions by hour of day
SELECT 
    strftime('%H', ss.scheduled_time) as hour,
    COUNT(*) as session_count,
    AVG(ss.duration) as avg_duration
FROM study_sessions ss
WHERE ss.user_id = ?
GROUP BY strftime('%H', ss.scheduled_time)
ORDER BY hour;
```

### 7. Exam Preparation

```sql
-- Sessions for subjects with upcoming exams
SELECT 
    s.name as subject_name,
    s.exam_date,
    COUNT(ss.id) as sessions_scheduled,
    COUNT(cl.id) as sessions_completed,
    (julianday(s.exam_date) - julianday('now')) as days_until_exam
FROM subjects s
JOIN topics t ON s.id = t.subject_id
JOIN study_sessions ss ON t.id = ss.topic_id
LEFT JOIN completion_logs cl ON ss.id = cl.study_session_id
WHERE s.user_id = ? 
    AND s.exam_date IS NOT NULL
    AND s.exam_date >= date('now')
GROUP BY s.id, s.name, s.exam_date
ORDER BY s.exam_date;
```

### 8. Productivity Trends

```sql
-- Weekly productivity trend
SELECT 
    strftime('%Y-%W', completed_at) as week,
    COUNT(*) as sessions_completed,
    SUM(duration_actual) as total_hours
FROM completion_logs 
WHERE user_id = ?
GROUP BY strftime('%Y-%W', completed_at)
ORDER BY week;
```

### 9. Topic Difficulty vs Performance

```sql
-- Performance by topic difficulty
SELECT 
    CASE 
        WHEN t.difficulty = 1 THEN 'Very Easy'
        WHEN t.difficulty = 2 THEN 'Easy'
        WHEN t.difficulty = 3 THEN 'Medium'
        WHEN t.difficulty = 4 THEN 'Hard'
        WHEN t.difficulty = 5 THEN 'Very Hard'
    END as difficulty_level,
    COUNT(ss.id) as total_sessions,
    COUNT(cl.id) as completed_sessions,
    ROUND(AVG(ss.duration), 1) as avg_scheduled_duration,
    ROUND(AVG(cl.duration_actual), 1) as avg_actual_duration
FROM topics t
JOIN study_sessions ss ON t.id = ss.topic_id
LEFT JOIN completion_logs cl ON ss.id = cl.study_session_id
WHERE ss.user_id = ?
GROUP BY t.difficulty
ORDER BY t.difficulty;
```

### 10. Study Streaks

```sql
-- Find consecutive study days
WITH daily_study AS (
    SELECT 
        DATE(completed_at) as study_date,
        COUNT(*) as sessions_count
    FROM completion_logs 
    WHERE user_id = ?
    GROUP BY DATE(completed_at)
),
streaks AS (
    SELECT 
        study_date,
        sessions_count,
        ROW_NUMBER() OVER (ORDER BY study_date) - 
        ROW_NUMBER() OVER (PARTITION BY DATE(study_date, '-' || (ROW_NUMBER() OVER (ORDER BY study_date) - ROW_NUMBER() OVER (ORDER BY study_date)) || ' days') ORDER BY study_date) as streak_group
    FROM daily_study
)
SELECT 
    streak_group,
    MIN(study_date) as streak_start,
    MAX(study_date) as streak_end,
    COUNT(*) as streak_days,
    SUM(sessions_count) as total_sessions
FROM streaks
GROUP BY streak_group
HAVING COUNT(*) > 1
ORDER BY streak_days DESC;
```

## 🔧 Custom Database Operations

### Add Custom Statistics

```python
def get_custom_stats(self, user_id):
    """Get custom statistics using raw SQL"""
    conn = self.get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT 
            COUNT(DISTINCT s.id) as subjects,
            COUNT(DISTINCT t.id) as topics,
            COUNT(ss.id) as total_sessions,
            COUNT(cl.id) as completed_sessions,
            ROUND(AVG(ss.duration), 2) as avg_session_duration,
            ROUND(SUM(ss.duration), 2) as total_scheduled_hours,
            ROUND(SUM(cl.duration_actual), 2) as total_studied_hours
        FROM subjects s
        LEFT JOIN topics t ON s.id = t.subject_id
        LEFT JOIN study_sessions ss ON t.id = ss.topic_id
        LEFT JOIN completion_logs cl ON ss.id = cl.study_session_id
        WHERE s.user_id = ?
    ''', (user_id,))
    
    result = cursor.fetchone()
    conn.close()
    return dict(result)
```

### Export Data

```python
def export_user_data(self, user_id):
    """Export all user data as JSON"""
    conn = self.get_connection()
    cursor = conn.cursor()
    
    # Get all user data
    cursor.execute('''
        SELECT 
            u.username, u.email, u.created_at as user_created,
            s.name as subject_name, s.exam_date,
            t.name as topic_name, t.difficulty, t.estimated_hours,
            ss.scheduled_time, ss.duration, ss.priority, ss.completed,
            cl.completed_at, cl.duration_actual, cl.notes
        FROM users u
        LEFT JOIN subjects s ON u.id = s.user_id
        LEFT JOIN topics t ON s.id = t.subject_id
        LEFT JOIN study_sessions ss ON t.id = ss.topic_id
        LEFT JOIN completion_logs cl ON ss.id = cl.study_session_id
        WHERE u.id = ?
        ORDER BY ss.scheduled_time
    ''', (user_id,))
    
    results = cursor.fetchall()
    conn.close()
    
    # Convert to list of dicts
    data = []
    for row in results:
        data.append(dict(row))
    
    return data
```

### Backup Database

```python
def backup_database(self, backup_path):
    """Create a backup of the database"""
    import shutil
    shutil.copy2(self.db_path, backup_path)
    return True
```

## 🎯 Performance Tips

1. **Use Indexes**: Add indexes for frequently queried columns
2. **Batch Operations**: Use transactions for multiple operations
3. **Limit Results**: Always use LIMIT for large datasets
4. **Use EXPLAIN**: Analyze query performance with EXPLAIN QUERY PLAN
5. **Connection Pooling**: Reuse database connections when possible

## 📝 Example Indexes

```sql
-- Add indexes for better performance
CREATE INDEX idx_study_sessions_user_id ON study_sessions(user_id);
CREATE INDEX idx_study_sessions_scheduled_time ON study_sessions(scheduled_time);
CREATE INDEX idx_completion_logs_user_id ON completion_logs(user_id);
CREATE INDEX idx_completion_logs_completed_at ON completion_logs(completed_at);
CREATE INDEX idx_subjects_user_id ON subjects(user_id);
CREATE INDEX idx_topics_subject_id ON topics(subject_id);
```

---

**These SQL examples show the power and flexibility of using raw SQL queries! 🚀**

