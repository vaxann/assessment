"""Build a student PDF report from the backend JSON."""
from fpdf import FPDF

# (section title, [(label, json key), ...])
SECTIONS = [
    ("Basic Information", [
        ("Name", "name"),
        ("Email", "email"),
        ("System Access", "systemAccess"),
        ("Phone", "phone"),
        ("Gender", "gender"),
        ("Date of Birth", "dob"),
    ]),
    ("Academic", [
        ("Class", "class"),
        ("Section", "section"),
        ("Roll", "roll"),
        ("Admission Date", "admissionDate"),
        ("Reporter", "reporterName"),
    ]),
    ("Parents & Guardian", [
        ("Father Name", "fatherName"),
        ("Father Phone", "fatherPhone"),
        ("Mother Name", "motherName"),
        ("Mother Phone", "motherPhone"),
        ("Guardian Name", "guardianName"),
        ("Guardian Phone", "guardianPhone"),
        ("Relation of Guardian", "relationOfGuardian"),
    ]),
    ("Address", [
        ("Current Address", "currentAddress"),
        ("Permanent Address", "permanentAddress"),
    ]),
]

PLACEHOLDER = "-"
DATE_KEYS = {"dob", "admissionDate"}


def _format(key, value):
    # Dates come as ISO datetimes; keep just the date part.
    if key in DATE_KEYS and isinstance(value, str) and "T" in value:
        return value.split("T", 1)[0]
    return value


def _safe(value):
    if value is None or value == "":
        return PLACEHOLDER
    if isinstance(value, bool):
        return "Yes" if value else "No"
    # Core fonts are latin-1 only.
    return str(value).encode("latin-1", "replace").decode("latin-1")


def build_student_pdf(student: dict) -> bytes:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 12, "Student Report", new_x="LMARGIN", new_y="NEXT", align="C")

    student_id = student.get("id")
    if student_id is not None:
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(120, 120, 120)
        pdf.cell(0, 6, f"Student ID: {_safe(student_id)}", new_x="LMARGIN", new_y="NEXT", align="C")
        pdf.set_text_color(0, 0, 0)

    pdf.ln(4)

    for title, fields in SECTIONS:
        pdf.set_font("Helvetica", "B", 13)
        pdf.set_fill_color(235, 235, 235)
        pdf.cell(0, 9, _safe(title), new_x="LMARGIN", new_y="NEXT", fill=True)
        pdf.ln(1)

        for label, key in fields:
            pdf.set_font("Helvetica", "B", 11)
            pdf.cell(55, 7, _safe(label), new_x="RIGHT", new_y="TOP")
            pdf.set_font("Helvetica", "", 11)
            pdf.multi_cell(0, 7, _safe(_format(key, student.get(key))), new_x="LMARGIN", new_y="NEXT")

        pdf.ln(3)

    return bytes(pdf.output())
