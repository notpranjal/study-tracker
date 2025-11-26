# Smart Study Planner & Time Manager

An intelligent Flask web application that helps students plan their studies efficiently, adapt schedules automatically, and boost productivity with AI-driven insights and reminders.

## Features

- **Smart Scheduling**: AI-powered algorithm generates optimized study plans based on difficulty, deadlines, and available hours
- **Progress Dashboard**: Visual charts and analytics for tracking productivity
- **Calendar Integration**: Automatic Google Calendar sync for study sessions
- **Email Notifications**: Reminder emails for upcoming study sessions
- **AI Chatbot**: Natural language commands for schedule management
- **User Authentication**: Secure login and registration system
- **Adaptive Planning**: Automatically adjusts schedules based on progress

## Installation

1. Clone the repository
2. Install dependencies:

**For Windows (if you get NumPy/GCC errors):**
```bash
pip install -r requirements-minimal.txt
```

**For other systems:**
```bash
pip install -r requirements.txt
```

3. Create a `.env` file with your configuration (see QUICK_START.md for template)

4. Run the application:
```bash
python app.py
```

5. Open your browser to `http://localhost:5000`

**Quick Test:**
```bash
python test_app.py
```

## Setup Instructions

### Google Calendar API Setup
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable Google Calendar API
4. Create OAuth 2.0 credentials
5. Add credentials to `.env` file

### Email Setup (Gmail)
1. Enable 2-factor authentication
2. Generate an app-specific password
3. Add to `.env` file as `MAIL_PASSWORD`

### OpenAI API Setup
1. Get API key from [OpenAI Platform](https://platform.openai.com/)
2. Add to `.env` file as `OPENAI_API_KEY`

## Usage

1. Register/Login with your account
2. Add subjects with topics, difficulty, and exam dates
3. Set your available study hours
4. View your optimized study schedule
5. Use the chatbot for natural language commands:
   - "Show today's schedule"
   - "Reschedule Physics session"
   - "Which topic should I revise next?"

## Technology Stack

- Backend: Flask, Python
- Frontend: HTML, CSS, JavaScript, Bootstrap
- Database: SQLite
- APIs: OpenAI (ChatGPT), Google Calendar
- Charts: Chart.js

## License

MIT License

