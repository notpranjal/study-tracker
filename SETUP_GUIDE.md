# Smart Study Planner - Setup Guide

## 🚀 Quick Start

### 1. Install Dependencies

**Option A: Standard Installation (Recommended)**
```bash
pip install -r requirements.txt
```

**Option B: Windows Users (if you get NumPy/GCC errors)**
```bash
# Use the Windows-specific requirements
pip install -r requirements-windows.txt
```

**Option C: Minimal Installation (if analytics fail)**
```bash
# Install only core dependencies
pip install -r requirements-minimal.txt
```

**Option D: Windows Batch Script**
```bash
# Run the automated Windows installer
install-windows.bat
```

**Troubleshooting NumPy Installation:**
If you get GCC errors on Windows:
1. Try installing pre-compiled wheels: `pip install --only-binary=all numpy pandas matplotlib`
2. Install Microsoft Visual C++ Build Tools
3. Use Anaconda Python instead of regular Python
4. Use the minimal requirements and skip analytics

### 2. Configure Environment Variables

Create a `.env` file in the root directory with the following content:

```env
SECRET_KEY=your-secret-key-here-change-this-in-production
DATABASE_URL=sqlite:///study_planner.db
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password-here
OPENAI_API_KEY=your-openai-api-key-here
GOOGLE_CLIENT_ID=your-google-client-id-here
GOOGLE_CLIENT_SECRET=your-google-client-secret-here
GOOGLE_REDIRECT_URI=http://localhost:5000/callback
```

### 3. Run the Application

**Windows:**
```bash
python app.py
```

**Mac/Linux:**
```bash
python3 app.py
```

Or use the provided scripts:
- Windows: `run.bat`
- Mac/Linux: `bash run.sh`

### 4. Access the Application

Open your browser and navigate to: `http://localhost:5000`

---

## 📧 Email Configuration (Gmail)

1. Go to your Google Account settings
2. Enable 2-Factor Authentication
3. Go to App Passwords: https://myaccount.google.com/apppasswords
4. Generate an app password for "Mail"
5. Copy the generated password and use it in the `MAIL_PASSWORD` field in your `.env` file

### Alternative Email Providers

For other email providers, update the `MAIL_SERVER` and `MAIL_PORT` in your `.env` file:

**Outlook:**
```env
MAIL_SERVER=smtp-mail.outlook.com
MAIL_PORT=587
```

**Yahoo:**
```env
MAIL_SERVER=smtp.mail.yahoo.com
MAIL_PORT=587
```

---

## 🤖 OpenAI API Setup (Optional - for AI Chatbot)

1. Go to https://platform.openai.com/
2. Sign up or log in
3. Navigate to API Keys section
4. Create a new API key
5. Copy the key and add it to your `.env` file as `OPENAI_API_KEY`

**Note:** Without OpenAI API key, the chatbot will still work with basic commands but won't have advanced AI capabilities.

---

## 📅 Google Calendar Integration Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the Google Calendar API:
   - Go to "APIs & Services" > "Library"
   - Search for "Google Calendar API"
   - Click "Enable"
4. Create OAuth 2.0 credentials:
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "OAuth client ID"
   - Choose "Web application"
   - Add authorized redirect URI: `http://localhost:5000/callback`
5. Copy the Client ID and Client Secret
6. Add them to your `.env` file:
   ```env
   GOOGLE_CLIENT_ID=your-client-id
   GOOGLE_CLIENT_SECRET=your-client-secret
   ```

---

## 🗄️ Database Setup

The application uses SQLite by default. No additional setup is required for the database as it will be created automatically on first run.

To use MySQL instead:

1. Install MySQL
2. Create a database:
   ```sql
   CREATE DATABASE study_planner;
   ```
3. Update your `.env` file:
   ```env
   DATABASE_URL=mysql+pymysql://username:password@localhost/study_planner
   ```

**Note:** You'll also need to install `PyMySQL`:
```bash
pip install PyMySQL
```

---

## 🎯 First-Time Usage

1. **Register an Account:**
   - Click "Register" on the homepage
   - Create your account

2. **Add Subjects:**
   - Go to "Subjects" page
   - Click "Add New Subject"
   - Enter subject name and optional exam date

3. **Add Topics:**
   - Click on a subject to add topics
   - Enter topic name, difficulty level (1-5), and estimated hours

4. **Generate Schedule:**
   - Go to "Generate Schedule" page
   - Set your available study hours per day
   - Choose how many days ahead to schedule
   - Click "Generate Schedule"

5. **View and Complete Sessions:**
   - View your schedule on the "Schedule" page
   - Mark sessions as complete as you finish them
   - Track your progress on the dashboard

---

## 🔧 Troubleshooting

### Port Already in Use

If you get an error about port 5000 being in use:

1. Change the port in `app.py`:
   ```python
   app.run(debug=True, host='0.0.0.0', port=8000)
   ```

2. Update the redirect URI in Google Cloud Console if using Google Calendar

### Email Not Sending

- Verify your email credentials in the `.env` file
- Check that 2FA is enabled on your Gmail account
- Make sure you're using an app-specific password, not your regular password
- Check the console for error messages

### OpenAI API Errors

- Verify your API key is correct
- Check your OpenAI account has available credits
- The chatbot will still work with basic commands without the API key

### Google Calendar Not Syncing

- Verify OAuth credentials are correct
- Make sure the redirect URI matches exactly in Google Cloud Console
- Check that the Calendar API is enabled for your project

### Database Errors

- Delete the existing database file (`study_planner.db`) and restart the app
- Check that you have write permissions in the directory

---

## 📁 Project Structure

```
study-planner/
├── app.py                  # Main Flask application
├── models.py               # Database models
├── forms.py                # WTForms for form handling
├── ai_scheduler.py         # AI scheduling algorithm
├── chatbot.py              # AI chatbot logic
├── calendar_integration.py # Google Calendar integration
├── config.py               # Configuration class
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (create this)
├── .gitignore             # Git ignore file
├── README.md               # Project documentation
├── SETUP_GUIDE.md         # This file
├── run.bat                 # Windows startup script
├── run.sh                  # Linux/Mac startup script
├── templates/              # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── subjects.html
│   ├── topics.html
│   ├── generate_schedule.html
│   ├── schedule.html
│   ├── calendar.html
│   └── chatbot.html
└── static/                 # Static files
    ├── css/
    │   └── style.css
    └── js/
        └── main.js
```

---

## 🆘 Getting Help

If you encounter issues:

1. Check the console output for error messages
2. Verify all environment variables are set correctly
3. Make sure all dependencies are installed
4. Check that ports are not blocked by firewall

---

## 🔐 Security Notes

- **Never commit your `.env` file** to version control
- Change the `SECRET_KEY` in production
- Use strong passwords for database credentials
- Regularly update dependencies for security patches

---

## 🎉 You're All Set!

Your Smart Study Planner is ready to use. Start adding subjects and generating your optimized study schedules!

