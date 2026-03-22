# ================================================================
#  Match Scorer — scores each job against your skills
# ================================================================

import re
from settings import YOUR_SKILLS, MIN_EXPERIENCE, MAX_EXPERIENCE


def score_job(title: str, description: str, experience: str = "") -> int:
    """
    Returns 0-100 match score for a job.
    Higher = better match for your profile.
    """
    text = (title + " " + description).lower()

    # Skill match (70 pts)
    matched = [s for s in YOUR_SKILLS if s.lower() in text]
    skill_pts = min(70, int(len(matched) / len(YOUR_SKILLS) * 100))

    # Experience fit (20 pts)
    exp_pts = 0
    nums = re.findall(r"\d+", experience)
    if nums:
        lo = int(nums[0])
        hi = int(nums[-1]) if len(nums) > 1 else lo
        if lo <= 8 <= hi:        # 8 yrs experience
            exp_pts = 20
        elif abs(8 - lo) <= 2 or abs(8 - hi) <= 2:
            exp_pts = 10

    # QA keyword bonus (10 pts)
    qa_keywords = ["qa", "quality", "test", "automation", "api"]
    bonus = 10 if any(k in text for k in qa_keywords) else 0

    return min(100, skill_pts + exp_pts + bonus)


def is_good_match(title: str, description: str = "", experience: str = "") -> bool:
    from settings import MIN_MATCH_SCORE
    return score_job(title, description, experience) >= MIN_MATCH_SCORE
