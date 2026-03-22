# ================================================================
#  Email Report — sends applied jobs list via Gmail
# ================================================================

import smtplib, os
from email.mime.multipart import MIMEMultipart
from email.mime.text      import MIMEText
from email.mime.base      import MIMEBase
from email                import encoders
from datetime             import datetime
from credentials          import GMAIL_SENDER, GMAIL_PASSWORD, GMAIL_RECEIVER
from tracker              import EXCEL_FILE


def send_report(applied_jobs: list):
    if not applied_jobs:
        print("[Email] No applied jobs to report.")
        return

    today = datetime.now().strftime("%d %b %Y")
    count = len(applied_jobs)

    # Build HTML table rows
    rows = ""
    for i, j in enumerate(applied_jobs, 1):
        bg    = "#f9f9f9" if i % 2 == 0 else "#ffffff"
        score = j.get("score", 0)
        color = "#1D9E75" if score >= 90 else "#185FA5" if score >= 75 else "#BA7517"
        link  = j.get("link", "")
        link_html = f'<a href="{link}" style="color:#185FA5;">View Job</a>' if link else "—"
        rows += f"""
        <tr style="background:{bg};">
          <td style="padding:8px 12px;border-bottom:1px solid #eee;">{i}</td>
          <td style="padding:8px 12px;border-bottom:1px solid #eee;">{j.get('platform','')}</td>
          <td style="padding:8px 12px;border-bottom:1px solid #eee;font-weight:500;">{j.get('title','')}</td>
          <td style="padding:8px 12px;border-bottom:1px solid #eee;">{j.get('company','')}</td>
          <td style="padding:8px 12px;border-bottom:1px solid #eee;">{j.get('location','')}</td>
          <td style="padding:8px 12px;border-bottom:1px solid #eee;font-weight:600;color:{color};">{score}%</td>
          <td style="padding:8px 12px;border-bottom:1px solid #eee;">{link_html}</td>
        </tr>"""

    html = f"""
    <html><body style="font-family:Arial,sans-serif;max-width:800px;margin:auto;color:#333;">

      <div style="background:#1F4E79;padding:24px 28px;border-radius:10px 10px 0 0;">
        <h2 style="color:#fff;margin:0;font-size:20px;">Job Application Report</h2>
        <p style="color:#BDD7EE;margin:6px 0 0;font-size:14px;">{today}</p>
      </div>

      <div style="background:#f0f4f8;padding:20px 28px;">
        <table style="width:100%;border-collapse:collapse;">
          <tr>
            <td style="text-align:center;padding:16px;background:#fff;border-radius:8px;border:1px solid #dde;">
              <div style="font-size:32px;font-weight:700;color:#1F4E79;">{count}</div>
              <div style="font-size:13px;color:#666;margin-top:4px;">Total Applications Sent</div>
            </td>
            <td style="width:16px;"></td>
            <td style="text-align:center;padding:16px;background:#fff;border-radius:8px;border:1px solid #dde;">
              <div style="font-size:32px;font-weight:700;color:#1D9E75;">
                {len([j for j in applied_jobs if j.get('platform')=='LinkedIn'])}
              </div>
              <div style="font-size:13px;color:#666;margin-top:4px;">LinkedIn</div>
            </td>
            <td style="width:16px;"></td>
            <td style="text-align:center;padding:16px;background:#fff;border-radius:8px;border:1px solid #dde;">
              <div style="font-size:32px;font-weight:700;color:#185FA5;">
                {len([j for j in applied_jobs if j.get('platform')=='Naukri'])}
              </div>
              <div style="font-size:13px;color:#666;margin-top:4px;">Naukri</div>
            </td>
          </tr>
        </table>
      </div>

      <div style="padding:20px 28px;background:#fff;border:1px solid #dde;">
        <h3 style="color:#1F4E79;margin:0 0 16px;font-size:16px;">Jobs Applied To</h3>
        <table style="width:100%;border-collapse:collapse;font-size:13px;">
          <thead>
            <tr style="background:#1F4E79;color:#fff;">
              <th style="padding:10px 12px;text-align:left;">#</th>
              <th style="padding:10px 12px;text-align:left;">Platform</th>
              <th style="padding:10px 12px;text-align:left;">Job Title</th>
              <th style="padding:10px 12px;text-align:left;">Company</th>
              <th style="padding:10px 12px;text-align:left;">Location</th>
              <th style="padding:10px 12px;text-align:left;">Match</th>
              <th style="padding:10px 12px;text-align:left;">Link</th>
            </tr>
          </thead>
          <tbody>{rows}</tbody>
        </table>
      </div>

      <div style="padding:16px 28px;background:#f0f4f8;border-radius:0 0 10px 10px;
                  font-size:12px;color:#888;border:1px solid #dde;border-top:none;">
        Full tracker attached as Excel file &nbsp;|&nbsp; Run the agent again tomorrow for fresh listings.
      </div>

    </body></html>
    """

    msg             = MIMEMultipart("alternative")
    msg["Subject"]  = f"Job Agent Report — {count} applications sent — {today}"
    msg["From"]     = GMAIL_SENDER
    msg["To"]       = GMAIL_RECEIVER
    msg.attach(MIMEText(html, "html"))

    # Attach Excel tracker
    if os.path.exists(EXCEL_FILE):
        with open(EXCEL_FILE, "rb") as f:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(f.read())
            encoders.encode_base64(part)
            part.add_header("Content-Disposition",
                            f'attachment; filename="{EXCEL_FILE}"')
            msg.attach(part)

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(GMAIL_SENDER, GMAIL_PASSWORD)
            server.sendmail(GMAIL_SENDER, GMAIL_RECEIVER, msg.as_string())
        print(f"\n[Email] Report sent to {GMAIL_RECEIVER}")
    except Exception as e:
        print(f"\n[Email] Failed to send: {e}")
        print("  --> Check your GMAIL_PASSWORD in credentials.py (must be App Password)")
