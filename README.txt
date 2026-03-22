# QA Job Search Agent — Windows Setup Guide

Automated job search + apply agent for LinkedIn and Naukri.
Searches for QA roles matching your skills and applies automatically.
Sends you a full report by email when done.

---

## What This Agent Does

1. Opens LinkedIn and Naukri in a browser (you can watch it work)
2. Searches for these job titles in Bengaluru + Remote:
   - Quality Assurance Engineer
   - API Tester
   - Automation Test Engineer
   - Automation Tester
   - Manual Tester
3. Scores each job against your skills (Karate, Postman, Selenium, Java, SQL, etc.)
4. Applies to all jobs with a match score of 60% or above
5. Sends you a Gmail report with the full list of jobs applied to
6. Saves everything to an Excel file (applied_jobs.xlsx)

---

## FILES IN THIS FOLDER

```
job_agent/
├── credentials.py     ← YOUR LOGIN DETAILS GO HERE
├── settings.py        ← Job titles, skills, filters
├── run.py             ← Main Python script
├── linkedin_agent.py  ← LinkedIn automation
├── naukri_agent.py    ← Naukri automation
├── scorer.py          ← AI match scoring
├── tracker.py         ← Excel file writer
├── emailer.py         ← Gmail report sender
├── setup.bat          ← One-click Windows setup
└── run_agent.bat      ← One-click runner
```

---

## STEP 1 — Install Python (skip if already installed)

1. Go to https://www.python.org/downloads/
2. Download Python 3.11 or newer
3. Run the installer
4. IMPORTANT: On the first screen, tick the box that says
   "Add Python to PATH" before clicking Install

To check if Python is installed, open Command Prompt and type:
```
python --version
```
You should see something like: Python 3.11.x

---

## STEP 2 — Run Setup (one time only)

1. Open the job_agent folder
2. Double-click setup.bat
3. Wait for it to finish — it installs all required packages
   and downloads the Chromium browser

If you see any errors, right-click setup.bat and choose
"Run as administrator"

---

## STEP 3 — Add Your Credentials

Open credentials.py in Notepad (right-click → Open with → Notepad)

Fill in all the values:

### LinkedIn login
```python
LINKEDIN_EMAIL    = "your_actual_email@gmail.com"
LINKEDIN_PASSWORD = "your_actual_password"
```

### Naukri login
```python
NAUKRI_EMAIL    = "your_actual_email@gmail.com"
NAUKRI_PASSWORD = "your_actual_password"
```

### Gmail (to receive the report)
You need a Gmail App Password — NOT your regular Gmail password.
Here is how to get one (takes 2 minutes):

1. Go to https://myaccount.google.com/security
2. Make sure "2-Step Verification" is turned ON
   (if not, click it and follow the steps to turn it on)
3. Go to https://myaccount.google.com/apppasswords
4. Under "Select app" choose "Mail"
5. Under "Select device" choose "Windows Computer"
6. Click Generate
7. Copy the 16-character password shown (e.g. "abcd efgh ijkl mnop")
8. Paste it in credentials.py:

```python
GMAIL_SENDER   = "your_gmail@gmail.com"
GMAIL_PASSWORD = "abcd efgh ijkl mnop"   # paste the 16-char App Password here
GMAIL_RECEIVER = "your_gmail@gmail.com"  # where to receive the report
```

### Your profile details
```python
YOUR_NAME      = "Rajesh Kumar"          # your real name
YOUR_PHONE     = "9876543210"            # 10-digit mobile number
YOUR_LOCATION  = "Bengaluru"
CURRENT_CTC    = "15"                    # your current salary in LPA
EXPECTED_CTC   = "22"                    # your expected salary in LPA
NOTICE_PERIOD  = "30"                    # notice period in days
EXPERIENCE_YRS = "8"                     # years of experience
```

Save the file (Ctrl+S) when done.

---

## STEP 4 — Upload Your Resume to LinkedIn and Naukri

The agent uses your saved profile resume — no file upload needed each time.
You just need to upload it once to each platform:

### On LinkedIn:
1. Log in at https://www.linkedin.com
2. Click your profile picture → View Profile
3. Click the "Open to" button → "Finding a new job"
4. Scroll down and upload your resume PDF
5. Also: go to any job listing, click "Easy Apply",
   and on the first screen you'll see "Upload resume" — upload it there too.
   LinkedIn saves it for all future Easy Apply applications.

### On Naukri:
1. Log in at https://www.naukri.com
2. Click your name in the top right → "View & Update Profile"
3. Click the "Resume" section
4. Upload your latest resume PDF
5. Make sure it shows as "Active"

---

## STEP 5 — Run the Agent

Double-click run_agent.bat

OR open Command Prompt in the folder and type:
```
python run.py
```

You will see:
```
What do you want to run?
  1  LinkedIn only
  2  Naukri only
  3  Both LinkedIn + Naukri  (recommended)
```

Type 3 and press Enter.

The browser will open automatically. You can watch the agent work.
It will log in, search jobs, and apply to matching ones.

---

## STEP 6 — Check Your Results

After the agent finishes:
- You will receive an email at your Gmail with the full list of jobs applied to
- Open applied_jobs.xlsx to see everything in a colour-coded spreadsheet

---

## COMMON ISSUES

### "python is not recognized"
Python is not added to PATH. Reinstall Python and tick "Add Python to PATH"

### "ModuleNotFoundError: No module named 'playwright'"
Run setup.bat again, or open Command Prompt and run:
python -m pip install playwright openpyxl requests

### LinkedIn shows CAPTCHA
The browser will pause. Solve the CAPTCHA manually, then the agent continues.

### Naukri asks for OTP
Check your registered mobile/email for the OTP, enter it in the browser,
then press Enter in the Command Prompt window to continue.

### Email not sending
Make sure you used a Gmail App Password (16 characters),
NOT your regular Gmail password.

---

## TIPS

- Run the agent once a day for best results
- Start with LinkedIn — it has more QA openings
- The agent applies only to jobs with 60%+ match score
- Check applied_jobs.xlsx after each run to track your applications
- If a company asks you back, update the Status column in Excel

---

## ADJUST JOB TITLES OR SKILLS

Open settings.py to change what the agent searches for:

```python
JOB_TITLES = [
    "Quality Assurance Engineer",
    "API Tester",
    # add more here...
]

YOUR_SKILLS = [
    "Karate", "Postman", "Selenium",
    # add more here...
]
```
