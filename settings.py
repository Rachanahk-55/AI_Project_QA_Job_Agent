# ================================================================
#  Job Search Settings — Edit as needed
# ================================================================

# --- Job Titles to Search ---
JOB_TITLES = [
    "Quality Assurance Engineer",
    "API Tester",
    "Automation Test Engineer",
    "Automation Tester",
    "Manual Tester",
]

# --- Your Key Skills (used for match scoring) ---
YOUR_SKILLS = [
    "Postman", "Bruno", "API Testing", "Selenium",
    "Java", "REST API", "Karate", "SQL",
    "Automation", "QA", "Testing",
]

# --- Locations to Search ---
LOCATIONS = ["Bengaluru", "Remote"]

# --- Filters ---
MIN_EXPERIENCE = 5    # minimum years
MAX_EXPERIENCE = 12   # maximum years
MIN_MATCH_SCORE = 60  # only apply if job matches your skills >= 60%

# --- How many jobs to apply per run ---
MAX_APPLIES_LINKEDIN = 15
MAX_APPLIES_NAUKRI   = 15

# --- Apply Mode ---
# "full_auto" = agent submits without asking
# "semi_auto" = agent fills form, you press Enter to submit
APPLY_MODE = "full_auto"
