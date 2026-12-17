"""Creates the 4 sample sources: 2 PDFs (one with a scanned page), 1 DOCX, 1 Excel with 2 sheets."""
import pymupdf
from docx import Document
from openpyxl import Workbook
from PIL import Image, ImageDraw, ImageFont

from app.config import settings

LEAVE = [
    ["HR-201 Annual Leave. Every permanent employee gets 18 days of paid annual leave in a calendar year, credited at 1.5 days per month.",
     "HR-202 Sick Leave. Employees get 12 days of sick leave per year. A medical certificate is needed when sickness lasts more than 2 consecutive days.",
     "HR-203 Casual Leave. Employees get 7 days of casual leave per year and can take at most 3 days at one time."],
    ["HR-204 Carry Forward. A maximum of 10 unused annual leave days can be carried forward to the next year. Anything above 10 lapses on 31 December.",
     "HR-205 Maternity Leave. Female employees get 26 weeks of paid maternity leave.",
     "HR-206 Paternity Leave. New fathers get 10 working days of paid leave within three months of the birth."],
    ["HR-207 Bereavement Leave. Up to 5 days of paid leave on the death of an immediate family member.",
     "HR-208 Applying for Leave. Apply in the HR portal at least 7 days before planned leave. The reporting manager approves within 2 working days.",
     "HR-209 Loss of Pay. Leave taken after the balance is finished is unpaid."],
]
SALARY_PAGE = ["HR-301 Salary Revision Cycle. Salary revision happens once a year and is effective from 1 April.",
               "HR-302 Eligibility. Employees must complete 6 months of service before 1 April to be eligible for salary revision."]
SALARY_SCAN = ["HR-303 Revision Bands (Confidential)",
               "Outstanding rating gets a 14 percent salary hike.",
               "Good rating gets an 8 percent salary hike.",
               "Needs Improvement rating gets no salary hike."]
HANDBOOK = {
    "Working Hours": "The office works 9:30 AM to 6:30 PM, Monday to Friday. Core hours when everyone must be available are 11 AM to 4 PM.",
    "Remote Work": "Employees may work from home up to 2 days a week with manager approval. New joiners can do so only after probation.",
    "Probation": "The probation period is 6 months from the joining date.",
    "Notice Period": "A confirmed employee must give 60 days notice when resigning. During probation the notice is 15 days.",
    "Laptop and Security": "Lock your screen when away from the desk. A lost laptop must be reported to the IT helpdesk within 24 hours. Passwords must be changed every 90 days.",
    "Expense Claims": "Submit expense claims with bills within 30 days. Claims are paid with the next salary run.",
    "Dress Code": "Business casual from Monday to Thursday. Casual wear is fine on Friday.",
    "Code of Conduct": "Harassment of any kind is not tolerated. Report concerns to the HR team or the internal committee.",
}
EMPLOYEES = [("E001", "Arun", "Engineering", 12, 8), ("E002", "Priya", "Engineering", 5, 10),
             ("E003", "Karthik", "HR", 14, 12), ("E004", "Divya", "Finance", 9, 6),
             ("E005", "Ravi", "Sales", 3, 11), ("E006", "Meena", "Engineering", 16, 9),
             ("E007", "Suresh", "Sales", 7, 7), ("E008", "Anitha", "Finance", 11, 12)]
HOLIDAYS = [("Holiday", "Date"), ("Pongal", "14 January 2027"), ("Republic Day", "26 January 2027"),
            ("Independence Day", "15 August 2027"), ("Gandhi Jayanti", "2 October 2027"), ("Christmas", "25 December 2027")]


def _text_page(pdf, paragraphs):
    page = pdf.new_page()
    page.insert_textbox(pymupdf.Rect(50, 50, 545, 790), "\n\n".join(paragraphs), fontsize=12)


def make():
    d = settings.DOCS_DIR
    d.mkdir(parents=True, exist_ok=True)
    for old in d.iterdir():
        old.unlink()

    pdf = pymupdf.open()
    for paragraphs in LEAVE:
        _text_page(pdf, paragraphs)
    pdf.save(d / "leave_policy.pdf")

    pdf = pymupdf.open()
    _text_page(pdf, SALARY_PAGE)
    image = Image.new("RGB", (1650, 2340), "white")        # page 2 is only an image = "scanned"
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default(size=48)
    for i, line in enumerate(SALARY_SCAN):
        draw.text((120, 200 + i * 110), line, fill="black", font=font)
    image.save(d / "_scan.png")
    page = pdf.new_page()
    page.insert_image(page.rect, filename=str(d / "_scan.png"))
    pdf.save(d / "salary_revision_policy.pdf")
    (d / "_scan.png").unlink()

    doc = Document()
    for heading, body in HANDBOOK.items():
        doc.add_heading(heading, level=1)
        doc.add_paragraph(body)
    doc.save(d / "employee_handbook.docx")

    book = Workbook()
    sheet = book.active
    sheet.title = "Leave_Balances"
    sheet.append(("emp_id", "name", "department", "annual_left", "sick_left"))
    for row in EMPLOYEES:
        sheet.append(row)
    holidays = book.create_sheet("Holidays")
    for row in HOLIDAYS:
        holidays.append(row)
    book.save(d / "leave_data.xlsx")


if __name__ == "__main__":
    make()
    print("Sample files created in", settings.DOCS_DIR)
