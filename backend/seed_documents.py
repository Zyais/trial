"""
Seed sample documents for the Documents Agent.

Generates, per employee:
  - 12 monthly salary slips (the previous 12 months) with amounts that depend
    on the employee's ctc_band (so cross-questioning gives real per-user values)
  - 1 yearly health insurance policy
  - 1 medical claim summary (last year)

Plus, org-wide (emp_id="_ORG"):
  - 1 HR Policy document
  - 1 Holiday Policy document (current year holiday calendar)
"""

import os
import sys
import django
from calendar import monthrange
from datetime import datetime
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")
django.setup()

from django.conf import settings
from apps.employees.models import Employee
from apps.documents.models import EmployeeDocument
from apps.agents.documents.tools import parse_pdf, MONTH_NAMES
from seed_data import EMPLOYEES


# CTC band -> approx base monthly basic
_CTC_BASE = {
    8:  45000, 10: 55000, 14: 70000, 15: 78000, 22: 110000, 25: 135000,
}


# ---------- PDF builders ----------

def _build_salary_slip(path, employee, year, month, ctc_band):
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    from reportlab.lib.units import cm

    base = _CTC_BASE.get(ctc_band, 60000)
    # tiny monthly bumps so cross-questioning gets distinct numbers
    bump = ((year - 2023) * 12 + month) * 200
    basic = base + bump
    hra = round(basic * 0.40)
    special = round(basic * 0.20)
    gross = basic + hra + special
    pf = round(basic * 0.12)
    tax = round(gross * 0.10)
    deductions = pf + tax
    net = gross - deductions

    last_day = monthrange(year, month)[1]
    period = f"{MONTH_NAMES[month]} {year}"
    pay_date = f"{year}-{month:02d}-{last_day:02d}"

    c = canvas.Canvas(path, pagesize=A4)
    width, height = A4
    c.setFont("Helvetica-Bold", 16)
    c.drawString(2 * cm, height - 2 * cm, "Ultimatix Payroll - Salary Slip")
    c.setFont("Helvetica", 10)
    c.drawString(2 * cm, height - 2.7 * cm, f"Pay Period: {period}")
    c.drawString(2 * cm, height - 3.2 * cm, f"Pay Date: {pay_date}")

    c.setFont("Helvetica-Bold", 11)
    c.drawString(2 * cm, height - 4.5 * cm, "Employee Details")
    c.setFont("Helvetica", 10)
    y = height - 5.2 * cm
    for line in [
        f"Employee Id: {employee.emp_id}",
        f"Name: {employee.name}",
        f"Department: {employee.department}",
        f"Designation: {employee.designation}",
        f"Pay Period: {period}",
    ]:
        c.drawString(2 * cm, y, line); y -= 0.55 * cm

    c.setFont("Helvetica-Bold", 11); c.drawString(2 * cm, y - 0.3 * cm, "Earnings"); c.setFont("Helvetica", 10)
    y -= 1.0 * cm
    for k, v in [("Basic", basic), ("HRA", hra), ("Special Allowance", special), ("Gross Pay", gross)]:
        c.drawString(2 * cm, y, f"{k}: {v}"); y -= 0.55 * cm

    c.setFont("Helvetica-Bold", 11); c.drawString(2 * cm, y - 0.3 * cm, "Deductions"); c.setFont("Helvetica", 10)
    y -= 1.0 * cm
    for k, v in [("PF", pf), ("Income Tax", tax), ("Total Deductions", deductions)]:
        c.drawString(2 * cm, y, f"{k}: {v}"); y -= 0.55 * cm

    c.setFont("Helvetica-Bold", 12); c.drawString(2 * cm, y - 0.4 * cm, f"Net Pay: {net}")
    c.setFont("Helvetica-Oblique", 8)
    c.drawString(2 * cm, 1.5 * cm, "System-generated payslip. No signature required.")
    c.save()


def _build_insurance_policy(path, employee, year):
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    from reportlab.lib.units import cm

    c = canvas.Canvas(path, pagesize=A4)
    width, height = A4
    c.setFont("Helvetica-Bold", 16)
    c.drawString(2 * cm, height - 2 * cm, "Group Health Insurance Policy")
    c.setFont("Helvetica", 10)
    y = height - 3 * cm
    band_to_sum = {8: 300000, 10: 400000, 14: 500000, 15: 600000, 22: 800000, 25: 1000000}
    # We can't get ctc_band from the Employee mongo doc directly without storing it;
    # so we derive premium roughly from designation here
    sum_insured = 500000
    if employee.designation in ("Tech Lead", "Product Manager"):
        sum_insured = 800000
    elif employee.designation == "DevOps Engineer":
        sum_insured = 600000
    elif employee.designation == "QA Engineer":
        sum_insured = 400000

    premium = round(sum_insured * 0.05)

    for line in [
        f"Policy Year: {year}",
        f"Policy Number: GHI-{year}-{employee.emp_id}",
        f"Insured Name: {employee.name}",
        f"Employee Id: {employee.emp_id}",
        f"Insurer: Ultimatix Health Partners",
        f"Plan: Family Floater",
        f"Sum Insured: {sum_insured}",
        f"Premium: {premium}",
        f"Coverage Start: {year}-04-01",
        f"Coverage End: {year + 1}-03-31",
        f"Previous Claims: 0",
        f"Network Hospitals: 8500+ across India",
        f"Cashless: Yes (at all network hospitals)",
        f"Pre-existing Disease Cover: From day 1",
    ]:
        c.drawString(2 * cm, y, line); y -= 0.6 * cm
    c.save()


def _build_medical_record(path, employee, year):
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    from reportlab.lib.units import cm

    # Vary diagnosis & amount by emp_id digits so each user has a different story
    suffix = int(employee.emp_id[-4:])
    diagnoses = [
        ("Viral fever with dehydration",     38500, 36000),
        ("Acute gastroenteritis",            42000, 40000),
        ("Lower back muscle sprain",         18500, 17000),
        ("Suspected appendicitis (ruled out)", 55000, 52000),
        ("Bronchitis with secondary infection", 27500, 25000),
        ("Dengue fever",                     61500, 58000),
    ]
    dx, bill, approved = diagnoses[suffix % len(diagnoses)]

    c = canvas.Canvas(path, pagesize=A4)
    width, height = A4
    c.setFont("Helvetica-Bold", 16); c.drawString(2 * cm, height - 2 * cm, "Medical Claim Summary")
    c.setFont("Helvetica", 10)
    y = height - 3 * cm
    for line in [
        f"Claim Year: {year}",
        f"Claim Id: MC-{year}-{suffix:04d}",
        f"Employee Id: {employee.emp_id}",
        f"Patient Name: {employee.name}",
        f"Hospital: Apollo Hospitals, Chennai",
        f"Admission Date: {year}-09-12",
        f"Discharge Date: {year}-09-14",
        f"Diagnosis: {dx}",
        f"Total Bill: {bill}",
        f"Approved Amount: {approved}",
        f"Settled Amount: {approved}",
        f"Status: Settled",
    ]:
        c.drawString(2 * cm, y, line); y -= 0.6 * cm
    c.save()


def _build_hr_policy(path, year):
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    from reportlab.lib.units import cm

    c = canvas.Canvas(path, pagesize=A4)
    width, height = A4
    c.setFont("Helvetica-Bold", 16); c.drawString(2 * cm, height - 2 * cm, f"HR Policy - {year}")
    c.setFont("Helvetica", 10)
    y = height - 3 * cm

    lines = [
        f"Policy Year: {year}",
        "Effective Date: 01-Apr",
        "",
        "Work Hours: 8 hours per day, Mon-Fri (40 hours per week).",
        "Core Hours: 11 AM to 4 PM IST.",
        "Flexible Hours: Permitted with manager approval.",
        "",
        "Dress Code: Business casual. Smart casual on Fridays.",
        "Code of Conduct: Zero tolerance for harassment of any kind.",
        "",
        "Annual Leave Allotment (per calendar year):",
        "  Casual Leave: 12 days",
        "  Sick Leave: 12 days",
        "  Earned Leave: 18 days (carry-forward up to 30 days)",
        "  Advance Earned: 5 days (subject to approval)",
        "  Adoption Leave: 90 days (one-time, on production of certificate)",
        "  Flexi Holidays: 2 days (chosen from notified festival list)",
        "  Maternity Leave: 26 weeks",
        "  Paternity Leave: 5 days",
        "",
        "Sick Leave > 3 days requires a medical certificate.",
        "All leaves must be applied via the HR portal.",
        "",
        "Reimbursements: Submit within 60 days of expense.",
        "Notice Period: 60 days for confirmed employees.",
        "Probation: 6 months from joining date.",
        "Performance Review: Annual, in March.",
        "",
        "Grievance Redressal: hr-support@example.com",
        "Whistleblower Portal: ethics@example.com",
    ]
    for line in lines:
        c.drawString(2 * cm, y, line); y -= 0.55 * cm
    c.save()


def _build_holiday_policy(path, year):
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    from reportlab.lib.units import cm

    c = canvas.Canvas(path, pagesize=A4)
    width, height = A4
    c.setFont("Helvetica-Bold", 16); c.drawString(2 * cm, height - 2 * cm, f"Holiday Policy & List - {year}")
    c.setFont("Helvetica", 10)
    y = height - 3 * cm

    lines = [
        f"Policy Year: {year}",
        "Total Gazetted Holidays: 10",
        "Total Flexi Holidays: 2 (chosen from the flexi list)",
        "",
        "Mandatory Holiday List:",
        f"  Republic Day: {year}-01-26",
        f"  Holi: {year}-03-14",
        f"  Good Friday: {year}-04-03",
        f"  Independence Day: {year}-08-15",
        f"  Ganesh Chaturthi: {year}-08-27",
        f"  Gandhi Jayanti: {year}-10-02",
        f"  Dussehra: {year}-10-22",
        f"  Diwali: {year}-11-09",
        f"  Christmas: {year}-12-25",
        f"  New Year Eve: {year}-12-31",
        "",
        "Flexi Holiday List (choose any 2):",
        f"  Pongal: {year}-01-15",
        f"  Eid al-Fitr: {year}-03-31",
        f"  Onam: {year}-09-04",
        f"  Karva Chauth: {year}-10-09",
        f"  Guru Nanak Jayanti: {year}-11-23",
        "",
        "Notes:",
        "- Flexi holidays must be declared at least 7 days in advance.",
        "- Holidays falling on weekends are not compensated.",
        "- Regional holidays may be added by local HR.",
    ]
    for line in lines:
        c.drawString(2 * cm, y, line); y -= 0.55 * cm
    c.save()


# ---------- indexer ----------

def _index_pdf(emp_id, doc_type, year, month, title, file_path):
    existing = EmployeeDocument.objects(
        emp_id=emp_id, doc_type=doc_type, year=year, month=month,
    ).first()
    parsed = parse_pdf(file_path)
    if existing:
        existing.title = title
        existing.file_path = file_path
        existing.parsed_data = parsed["parsed_data"]
        existing.raw_text = parsed["raw_text"]
        existing.uploaded_on = datetime.utcnow()
        existing.save()
        return existing
    doc = EmployeeDocument(
        emp_id=emp_id,
        doc_type=doc_type,
        year=year,
        month=month,
        title=title,
        file_path=file_path,
        parsed_data=parsed["parsed_data"],
        raw_text=parsed["raw_text"],
    )
    doc.save()
    return doc


# ---------- main ----------

def main():
    today = datetime.today().date()
    root = Path(settings.DOCUMENTS_DIR)
    root.mkdir(parents=True, exist_ok=True)

    cur_y, cur_m = today.year, today.month
    pm_y, pm_m = (cur_y, cur_m - 1) if cur_m > 1 else (cur_y - 1, 12)

    # 12 months ending at previous month
    months = []
    y, m = pm_y, pm_m
    for _ in range(12):
        months.append((y, m))
        m -= 1
        if m == 0:
            m, y = 12, y - 1

    print(f"Seeding documents for {len(EMPLOYEES)} employees, {len(months)} months each.")

    for spec in EMPLOYEES:
        emp = Employee.objects(emp_id=spec["emp_id"]).first()
        if not emp:
            print(f"  skip {spec['emp_id']}: employee not seeded")
            continue
        edir = root / spec["emp_id"]
        (edir / "salary").mkdir(parents=True, exist_ok=True)
        (edir / "insurance").mkdir(parents=True, exist_ok=True)
        (edir / "medical").mkdir(parents=True, exist_ok=True)

        print(f"  {emp.emp_id} {emp.name}...")
        # Salary slips
        for y, mm in months:
            fp = str(edir / "salary" / f"salary_{y}_{mm:02d}.pdf")
            _build_salary_slip(fp, emp, y, mm, spec["ctc_band"])
            _index_pdf(emp.emp_id, "salary", y, mm,
                       f"Salary Slip - {MONTH_NAMES[mm]} {y}", fp)
        # Insurance (current year)
        fp = str(edir / "insurance" / f"insurance_{cur_y}.pdf")
        _build_insurance_policy(fp, emp, cur_y)
        _index_pdf(emp.emp_id, "insurance", cur_y, None,
                   f"Health Insurance Policy - {cur_y}", fp)
        # Medical (last year)
        last_y = cur_y - 1
        fp = str(edir / "medical" / f"medical_{last_y}.pdf")
        _build_medical_record(fp, emp, last_y)
        _index_pdf(emp.emp_id, "medical", last_y, None,
                   f"Medical Claim Summary - {last_y}", fp)

    # Org-wide HR + Holiday policies
    org_dir = root / "_ORG"
    org_dir.mkdir(parents=True, exist_ok=True)
    fp = str(org_dir / f"hr_policy_{cur_y}.pdf")
    _build_hr_policy(fp, cur_y)
    _index_pdf("_ORG", "hr_policy", cur_y, None, f"HR Policy {cur_y}", fp)

    fp = str(org_dir / f"holiday_policy_{cur_y}.pdf")
    _build_holiday_policy(fp, cur_y)
    _index_pdf("_ORG", "holiday_policy", cur_y, None, f"Holiday Policy {cur_y}", fp)

    print("\nAll documents seeded.")
    print(f"Files at: {root}")


if __name__ == "__main__":
    main()
