# ================================================================
#  Tracker — saves every applied job to Excel
# ================================================================

import os
from datetime import datetime
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

EXCEL_FILE = "applied_jobs.xlsx"

COLUMNS = [
    ("Date",         16),
    ("Platform",     12),
    ("Job Title",    36),
    ("Company",      24),
    ("Location",     16),
    ("Experience",   14),
    ("Salary",       16),
    ("Match %",      10),
    ("Status",       16),
    ("Applied At",   18),
    ("Job Link",     52),
]


def _create_workbook():
    wb = Workbook()
    ws = wb.active
    ws.title = "Applied Jobs"

    thin = Side(style="thin", color="CCCCCC")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    for col, (name, width) in enumerate(COLUMNS, 1):
        cell = ws.cell(row=1, column=col, value=name)
        cell.font      = Font(name="Calibri", bold=True, size=11, color="FFFFFF")
        cell.fill      = PatternFill("solid", fgColor="1F4E79")
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border    = border
        ws.column_dimensions[get_column_letter(col)].width = width

    ws.row_dimensions[1].height = 22
    ws.freeze_panes = "A2"
    wb.save(EXCEL_FILE)
    return wb


def _get_wb():
    if os.path.exists(EXCEL_FILE):
        return load_workbook(EXCEL_FILE)
    return _create_workbook()


def _find_row(ws, platform, title, company):
    for row in ws.iter_rows(min_row=2, values_only=False):
        if (row[1].value == platform and
                row[2].value == title and
                row[3].value == company):
            return row[0].row
    return None


def add_job(job: dict):
    """Add a job row. Skips if already present."""
    wb = _get_wb()
    ws = wb.active

    if _find_row(ws, job.get("platform"), job.get("title"), job.get("company")):
        wb.close()
        return

    thin = Side(style="thin", color="EEEEEE")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    align  = Alignment(vertical="top", wrap_text=False)

    row = [
        datetime.now().strftime("%Y-%m-%d"),
        job.get("platform", ""),
        job.get("title", ""),
        job.get("company", ""),
        job.get("location", ""),
        job.get("experience", ""),
        job.get("salary", ""),
        job.get("score", 0),
        job.get("status", "Found"),
        "",
        job.get("link", ""),
    ]

    n = ws.max_row + 1
    for col, val in enumerate(row, 1):
        cell = ws.cell(row=n, column=col, value=val)
        cell.border    = border
        cell.alignment = align
        cell.font      = Font(name="Calibri", size=10)

    wb.save(EXCEL_FILE)


def mark_applied(job: dict):
    """Update status to Applied and set applied timestamp."""
    wb  = _get_wb()
    ws  = wb.active
    row = _find_row(ws, job.get("platform"), job.get("title"), job.get("company"))

    if not row:
        job["status"] = "Applied"
        add_job(job)
        wb.close()
        wb  = _get_wb()
        ws  = wb.active
        row = _find_row(ws, job.get("platform"), job.get("title"), job.get("company"))

    if row:
        green = PatternFill("solid", fgColor="C6EFCE")
        ws.cell(row=row, column=9).value  = "Applied"
        ws.cell(row=row, column=10).value = datetime.now().strftime("%Y-%m-%d %H:%M")
        for col in range(1, len(COLUMNS) + 1):
            ws.cell(row=row, column=col).fill = green

    wb.save(EXCEL_FILE)


def get_applied_jobs() -> list:
    """Return list of all applied jobs as dicts."""
    if not os.path.exists(EXCEL_FILE):
        return []
    wb = _get_wb()
    ws = wb.active
    jobs = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[8] == "Applied":
            jobs.append({
                "date":      row[0],
                "platform":  row[1],
                "title":     row[2],
                "company":   row[3],
                "location":  row[4],
                "experience":row[5],
                "salary":    row[6],
                "score":     row[7],
                "status":    row[8],
                "applied_at":row[9],
                "link":      row[10],
            })
    wb.close()
    return jobs
