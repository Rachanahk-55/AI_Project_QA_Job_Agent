#!/usr/bin/env python3
# ================================================================
#  Job Agent — Main Runner
#  Run:  python run.py
# ================================================================

import sys


BANNER = """
==================================================
   QA JOB SEARCH AGENT
   LinkedIn + Naukri  |  Auto-Apply  |  Windows
==================================================
  Roles    : QA Engineer, API Tester, SDET & more
  Skills   : Karate, Postman, Selenium, Java, SQL
  Location : Bengaluru + Remote
==================================================
"""


def main():
    print(BANNER)

    print("What do you want to run?")
    print("  1  LinkedIn only")
    print("  2  Naukri only")
    print("  3  Both LinkedIn + Naukri  (recommended)")
    print()
    choice = input("Enter choice [3]: ").strip() or "3"

    all_applied = []

    # ── LinkedIn ──────────────────────────────────────
    if choice in ("1", "3"):
        try:
            import linkedin_agent
            li_jobs = linkedin_agent.run()
            all_applied.extend(li_jobs)
        except Exception as e:
            print(f"[LinkedIn] Error: {e}")

    # ── Naukri ────────────────────────────────────────
    if choice in ("2", "3"):
        try:
            import naukri_agent
            nk_jobs = naukri_agent.run()
            all_applied.extend(nk_jobs)
        except Exception as e:
            print(f"[Naukri] Error: {e}")

    # ── Summary ───────────────────────────────────────
    print("\n" + "=" * 50)
    print(f"  DONE — Applied to {len(all_applied)} jobs total")
    print("=" * 50)

    if all_applied:
        print("\nJobs applied to:")
        for i, j in enumerate(all_applied, 1):
            print(f"  {i:>2}. [{j.get('score',0):>3}%] "
                  f"{j.get('title','')[:35]:<35}  "
                  f"{j.get('company','')[:22]:<22}  "
                  f"{j.get('platform','')}")

    # ── Send email report ─────────────────────────────
    if all_applied:
        print("\nSending email report...")
        try:
            from emailer import send_report
            send_report(all_applied)
        except Exception as e:
            print(f"[Email] Error: {e}")
    else:
        print("\nNo applications made this run.")

    print(f"\nTracker saved to: applied_jobs.xlsx")
    print("Open the Excel file to see all jobs.\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nStopped by user. Partial results saved to applied_jobs.xlsx\n")
        sys.exit(0)
