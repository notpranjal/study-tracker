# Smart Study Planner - User Guide

## 📖 Welcome to Your Smart Study Planner!

This guide will help you get started and make the most of your study planning system.

---

## 🎯 Quick Start (5 Minutes)

### Step 1: Create Your Account
1. Go to the homepage
2. Click "Register"
3. Enter your username, email, and password
4. Click "Register" to create your account

### Step 2: Add a Subject
1. Click "Subjects" in the navigation
2. Enter a subject name (e.g., "Mathematics")
3. Optionally add an exam date
4. Click "Add Subject"

### Step 3: Add Topics
1. Click on your subject name to open it
2. Enter topic details:
   - **Topic Name**: e.g., "Calculus"
   - **Difficulty**: Rate 1 (Easy) to 5 (Very Hard)
   - **Estimated Hours**: How long you think it will take
3. Click "Add Topic"
4. Repeat for all topics in this subject

### Step 4: Generate Your Schedule
1. Go to "Generate Schedule"
2. Set your available hours per day (e.g., 4 hours)
3. Choose how many days ahead (e.g., 7 days)
4. Click "Generate Schedule"
5. AI will create an optimized plan for you!

### Step 5: Start Studying!
1. Go to "Schedule" to see your sessions
2. Study according to your schedule
3. Click "Mark Complete" when you finish a session
4. Watch your progress grow on the Dashboard!

---

## 🤖 Using the AI Chatbot

The chatbot is available on every page as a floating button in the bottom-right corner.

### Try These Commands:

**View Schedule:**
- "Show today's schedule"
- "What's on my schedule today?"

**Check Progress:**
- "What's my progress?"
- "How many sessions have I completed?"

**Get Recommendations:**
- "What should I study next?"
- "Which topic should I revise?"

**Check Exams:**
- "Show upcoming exams"
- "When are my exams?"

**General Questions:**
- "Give me study tips"
- "How can I be more productive?"

---

## 📊 Understanding Your Dashboard

### Statistics Cards:
- **Total Sessions**: All scheduled study sessions
- **Completed**: Sessions you've finished
- **Completion Rate**: Percentage of completed sessions
- **Subjects**: Number of subjects you're tracking

### Weekly Productivity Chart:
- Bar graph showing daily study activity
- Track how many sessions you complete each day
- Helps identify your most productive days

### Upcoming Sessions:
- Shows your next 5 study sessions
- Quick view of what's coming up
- Click to see full schedule

### Quick Actions:
- Add Subject: Create a new subject
- Generate Schedule: Create a new study plan
- View Schedule: See all your sessions
- Send Reminders: Email yourself about upcoming sessions

---

## 📅 Managing Your Schedule

### Viewing Your Schedule:
1. Go to "Schedule" from the navigation
2. See all upcoming sessions
3. Each session shows:
   - Subject and topic name
   - Date and time
   - Duration
   - Priority level (color-coded)

### Marking Sessions Complete:
1. Find a session you've finished
2. Click "Mark Complete"
3. Confirm the action
4. It will be tracked in your completion log

### Generating a New Schedule:
1. Go to "Generate Schedule"
2. Adjust your settings if needed
3. Click "Generate Schedule"
4. Old incomplete sessions will be replaced

### Understanding Priority Levels:
- **Red (Priority 5)**: Highest priority - urgent or very difficult
- **Orange (Priority 3-4)**: Medium-high priority
- **Green (Priority 1-2)**: Lower priority - easier or less urgent

---

## 📧 Email Reminders

### Setting Up Email:
1. Configure your email in the `.env` file (see SETUP_GUIDE.md)
2. For Gmail, use an app-specific password

### Sending Reminders:
1. Click "Send Reminders" on the Dashboard
2. Emails will be sent for all sessions in the next 24 hours
3. Check your inbox for reminder emails

### Reminder Content:
- Subject and topic name
- Scheduled date and time
- Session duration
- Encouraging message

---

## 🗓️ Google Calendar Integration

### First-Time Setup:
1. Go to "Google Calendar" in the dropdown menu
2. Click "Sync to Google Calendar"
3. You'll be redirected to Google
4. Sign in and authorize the app
5. You'll be redirected back

### Syncing Your Schedule:
1. After authorization, click "Sync to Google Calendar" again
2. Your sessions will be added to your Google Calendar
3. You'll receive calendar reminders
4. View sessions in the Google Calendar app on your phone

### Calendar Reminders:
- 24 hours before: Email notification
- 15 minutes before: Popup reminder

---

## 📚 Managing Subjects and Topics

### Adding Multiple Subjects:
- You can add as many subjects as you need
- Each subject can have multiple topics
- Use descriptive names for easy identification

### Setting Difficulty Levels:
- **1 (Very Easy)**: Review or simple concepts
- **2 (Easy)**: Slightly familiar material
- **3 (Medium)**: Balanced difficulty
- **4 (Hard)**: Challenging topics requiring focus
- **5 (Very Hard)**: Most difficult or new concepts

### Estimated Hours:
- Be realistic about how long topics take
- Consider your learning pace
- Factor in practice and review time
- Sessions are typically 2 hours, adjusted as needed

### Edit and Delete:
- Click the edit button to manage subjects
- Delete topics you've completed or don't need
- Delete subjects to reorganize (topics are deleted too)

---

## 🎓 Tips for Effective Study Planning

### 1. Set Realistic Goals
- Don't overestimate your available time
- Account for breaks and other activities
- Start with a moderate workload

### 2. Use Difficulty Levels Wisely
- Accurate difficulty helps AI prioritize better
- Adjust as you learn more about topics
- Mix difficult and easier topics per day

### 3. Regular Schedule Updates
- Generate new schedules weekly or bi-weekly
- Account for unexpected events
- Adapt to your changing availability

### 4. Track Completion Religiously
- Mark sessions complete promptly
- This helps the AI learn your patterns
- Provides accurate progress data

### 5. Use the Chatbot
- Quick answers without navigating pages
- Get instant schedule updates
- Stay informed about your progress

### 6. Review Your Dashboard
- Check completion rate regularly
- Identify your productive days
- Adjust study patterns based on data

### 7. Plan Exam Study
- Add exam dates to subjects
- Let AI prioritize exam-focused topics
- Start early for better results

---

## ❓ Troubleshooting

### "No schedule generated"
- Make sure you have subjects with topics added
- Check that topics have difficulty and hours set
- Try adjusting available hours or days ahead

### "Can't send emails"
- Verify email credentials in .env file
- For Gmail, use an app-specific password
- Check spam folder if emails sent but not received

### "Google Calendar not working"
- Verify OAuth credentials are correct
- Check that Calendar API is enabled
- Make sure redirect URI matches exactly

### "Chatbot not responding"
- OpenAI API key may not be configured
- Some commands still work without API key
- Check browser console for errors

### "Sessions not appearing"
- Refresh the page
- Check that you generated a schedule
- Verify subjects and topics exist

---

## 🔐 Account Management

### Security Tips:
- Use a strong, unique password
- Don't share your account
- Log out on shared devices
- Keep your .env file secure

### Forgot Your Password?
Currently, the app doesn't have a password reset feature. Contact support or:
1. Delete the database file
2. Re-register with the same email

### Change Email:
1. Log in to your account
2. Navigate to profile settings (coming soon)
3. Update your email address

---

## 📱 Mobile Access

### Using on Your Phone:
- Open your browser
- Navigate to your local server address
- All features work on mobile browsers
- Responsive design adapts to screen size

### Mobile Tips:
- Add to home screen for app-like experience
- Use for quick schedule checks
- Chatbot works great on mobile

---

## 🎯 Advanced Features

### Custom Study Hours:
- Change hours per day based on your schedule
- Different hours for weekdays vs weekends (manual adjustment)
- Adapt to busy periods

### Long-Term Planning:
- Schedule up to 30 days ahead
- Plan entire semesters
- Break down large subjects

### Priority Management:
- AI automatically sets priorities
- Based on difficulty, deadlines, and time
- Adjust topics' difficulty to influence priorities

### Progress Tracking:
- Weekly productivity charts
- Completion rate monitoring
- Identify study patterns

---

## 🎉 Getting Started Checklist

- [ ] Register an account
- [ ] Add your first subject
- [ ] Add at least 3 topics with difficulty ratings
- [ ] Generate your first schedule
- [ ] Explore the dashboard
- [ ] Try the chatbot
- [ ] Mark a session complete
- [ ] Set up email reminders (optional)
- [ ] Connect Google Calendar (optional)

---

## 💡 Example Study Plan

### Sample: Math Exam in 2 Weeks

**Week 1:**
- Add "Mathematics" as subject
- Add exam date (2 weeks away)
- Add topics:
  - Calculus (Difficulty: 5, Hours: 6)
  - Algebra (Difficulty: 3, Hours: 4)
  - Trigonometry (Difficulty: 4, Hours: 3)
- Generate schedule with 4 hours/day for 14 days
- AI will prioritize calculus and schedule more time for it

**Week 2:**
- Continue with scheduled sessions
- Review difficult topics
- Generate a new schedule if needed

---

## 🌟 Best Practices

1. **Be Consistent**: Study at scheduled times
2. **Be Honest**: Mark sessions complete truthfully
3. **Be Flexible**: Regenerate schedules as needed
4. **Be Realistic**: Set achievable goals
5. **Be Patient**: Let the AI optimize over time

---

**Happy Studying! 📚✨**

For technical help, see SETUP_GUIDE.md
For feature details, see PROJECT_FEATURES.md


