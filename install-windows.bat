@echo off
echo Installing Smart Study Planner for Windows...
echo.

echo Step 1: Installing core dependencies...
pip install Flask==3.0.0
pip install Flask-Login==0.6.3
pip install Flask-Mail==0.10.0
pip install Flask-SQLAlchemy==3.1.1
pip install Flask-WTF==1.2.1
pip install WTForms==3.1.1
pip install Werkzeug==3.0.1
pip install google-auth==2.23.4
pip install google-auth-oauthlib==1.2.0
pip install google-auth-httplib2==0.2.0
pip install google-api-python-client==2.108.0
pip install openai==1.3.7
pip install python-dotenv==1.0.0

echo.
echo Step 2: Installing optional analytics dependencies...
echo Trying to install pandas and numpy (this may take a while)...

pip install pandas==2.0.3
if %errorlevel% neq 0 (
    echo Warning: pandas installation failed. Charts may not work properly.
)

pip install numpy==1.24.3
if %errorlevel% neq 0 (
    echo Warning: numpy installation failed. Analytics may not work properly.
)

pip install matplotlib==3.7.2
if %errorlevel% neq 0 (
    echo Warning: matplotlib installation failed. Charts may not work properly.
)

echo.
echo Installation complete!
echo.
echo If you encountered errors with pandas/numpy/matplotlib:
echo 1. The app will still work without analytics
echo 2. Try installing Anaconda Python instead
echo 3. Or use the minimal requirements: pip install -r requirements-minimal.txt
echo.
echo To run the app: python app.py
pause

