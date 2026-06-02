from app.pdf_generator import build_student_pdf, _format


def test_returns_pdf_bytes(sample_student):
    pdf = build_student_pdf(sample_student)
    assert isinstance(pdf, bytes)
    assert pdf.startswith(b"%PDF")
    assert len(pdf) > 500


def test_handles_none_fields(sample_student):
    sample_student["phone"] = None
    sample_student["guardianName"] = None
    pdf = build_student_pdf(sample_student)
    assert pdf.startswith(b"%PDF")


def test_handles_missing_keys():
    # Missing fields must not raise.
    pdf = build_student_pdf({"id": 7})
    assert pdf.startswith(b"%PDF")


def test_handles_non_latin1_characters():
    # Non-latin-1 chars must not crash the renderer.
    pdf = build_student_pdf({"id": 1, "name": "Renée 张伟 😀"})
    assert pdf.startswith(b"%PDF")


def test_format_trims_iso_datetime_for_date_fields():
    assert _format("dob", "2011-05-09T00:00:00.000Z") == "2011-05-09"
    assert _format("admissionDate", "2020-01-15T00:00:00.000Z") == "2020-01-15"
    # Non-date keys and non-ISO values pass through unchanged.
    assert _format("name", "2011-05-09T00:00:00.000Z") == "2011-05-09T00:00:00.000Z"
    assert _format("dob", None) is None
