"""
PDF Report Generator for IPEDS Fall Enrollment Data

Generates professional PDF reports with color-coded headers,
alternating row colors, institution name, and timestamps.
"""

import io
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

from .queries import (
    generate_part_a, generate_part_b, generate_part_c,
    generate_part_e, generate_part_f, RACE_ETHNICITY_ORDER, AGE_GROUPS
)

# Color scheme
HEADER_COLOR = colors.HexColor("#1e3a5f")  # Dark blue
SUBHEADER_COLOR = colors.HexColor("#2c5282")  # Medium blue
ALT_ROW_COLOR = colors.HexColor("#e8f4f8")  # Light blue-gray
TOTAL_ROW_COLOR = colors.HexColor("#cbd5e0")  # Gray


def get_styles():
    """Get custom paragraph styles for the report."""
    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name='ReportTitle',
        parent=styles['Title'],
        fontSize=24,
        textColor=HEADER_COLOR,
        spaceAfter=12,
        alignment=TA_CENTER,
    ))

    styles.add(ParagraphStyle(
        name='ReportSubtitle',
        parent=styles['Normal'],
        fontSize=14,
        textColor=colors.gray,
        spaceAfter=20,
        alignment=TA_CENTER,
    ))

    styles.add(ParagraphStyle(
        name='SectionHeader',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=HEADER_COLOR,
        spaceBefore=20,
        spaceAfter=10,
    ))

    styles.add(ParagraphStyle(
        name='SubsectionHeader',
        parent=styles['Heading2'],
        fontSize=12,
        textColor=SUBHEADER_COLOR,
        spaceBefore=10,
        spaceAfter=6,
    ))

    return styles


def create_table_style(num_rows, header_rows=1, has_total_row=True):
    """Create a consistent table style with alternating row colors."""
    style = [
        # Header styling
        ('BACKGROUND', (0, 0), (-1, header_rows - 1), HEADER_COLOR),
        ('TEXTCOLOR', (0, 0), (-1, header_rows - 1), colors.white),
        ('FONTNAME', (0, 0), (-1, header_rows - 1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, header_rows - 1), 9),
        ('ALIGN', (0, 0), (-1, header_rows - 1), 'CENTER'),

        # Body styling
        ('FONTNAME', (0, header_rows), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, header_rows), (-1, -1), 8),
        ('ALIGN', (1, header_rows), (-1, -1), 'RIGHT'),
        ('ALIGN', (0, header_rows), (0, -1), 'LEFT'),

        # Grid
        ('GRID', (0, 0), (-1, -1), 0.5, colors.gray),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),

        # Padding
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]

    # Alternating row colors
    for i in range(header_rows, num_rows):
        if (i - header_rows) % 2 == 1:
            style.append(('BACKGROUND', (0, i), (-1, i), ALT_ROW_COLOR))

    # Total row styling
    if has_total_row:
        style.append(('BACKGROUND', (0, -1), (-1, -1), TOTAL_ROW_COLOR))
        style.append(('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'))

    return TableStyle(style)


def build_part_a_tables(data, styles):
    """Build Part A tables for the report."""
    elements = []

    elements.append(Paragraph("Part A: Enrollment by Race/Ethnicity and Gender", styles['SectionHeader']))
    elements.append(Paragraph(
        "Enrollment counts by race/ethnicity showing first-time certificate-seeking, "
        "other certificate-seeking, non-certificate-seeking, and totals.",
        styles['Normal']
    ))
    elements.append(Spacer(1, 12))

    for attendance in ["Full-time", "Part-time"]:
        elements.append(Paragraph(f"{attendance} Students", styles['SubsectionHeader']))

        for gender in ["Men", "Women"]:
            # Build table data
            table_data = [["Race/Ethnicity", "First-Time\nCert-Seeking", "Other\nCert-Seeking",
                          "Non-Cert\nSeeking", "Total"]]

            gender_totals = [0, 0, 0, 0]

            for race in RACE_ETHNICITY_ORDER:
                row_data = data[attendance][gender][race]
                row = [
                    race,
                    row_data['first_time_cert'],
                    row_data['other_cert'],
                    row_data['non_cert'],
                    row_data['total']
                ]
                table_data.append(row)

                gender_totals[0] += row_data['first_time_cert']
                gender_totals[1] += row_data['other_cert']
                gender_totals[2] += row_data['non_cert']
                gender_totals[3] += row_data['total']

            # Add total row
            table_data.append([f"Total {gender}"] + gender_totals)

            # Create table
            col_widths = [2.5 * inch, 1.1 * inch, 1.1 * inch, 1.1 * inch, 0.8 * inch]
            table = Table(table_data, colWidths=col_widths)
            table.setStyle(create_table_style(len(table_data)))

            elements.append(Paragraph(f"{gender}", styles['Normal']))
            elements.append(Spacer(1, 4))
            elements.append(table)
            elements.append(Spacer(1, 12))

    return elements


def build_part_b_table(data, styles):
    """Build Part B table for the report."""
    elements = []

    elements.append(Paragraph("Part B: Enrollment by Age", styles['SectionHeader']))
    elements.append(Paragraph(
        "Enrollment counts by age group, gender, and attendance status.",
        styles['Normal']
    ))
    elements.append(Spacer(1, 12))

    # Build table data
    table_data = [["Age Group", "FT Men", "FT Women", "PT Men", "PT Women", "Total"]]

    totals = [0, 0, 0, 0, 0]

    for age_label, _, _ in AGE_GROUPS:
        ft_men = data["Full-time"]["Men"].get(age_label, 0)
        ft_women = data["Full-time"]["Women"].get(age_label, 0)
        pt_men = data["Part-time"]["Men"].get(age_label, 0)
        pt_women = data["Part-time"]["Women"].get(age_label, 0)
        row_total = ft_men + ft_women + pt_men + pt_women

        table_data.append([age_label, ft_men, ft_women, pt_men, pt_women, row_total])

        totals[0] += ft_men
        totals[1] += ft_women
        totals[2] += pt_men
        totals[3] += pt_women
        totals[4] += row_total

    table_data.append(["TOTAL"] + totals)

    # Create table
    col_widths = [1.3 * inch, 0.9 * inch, 0.9 * inch, 0.9 * inch, 0.9 * inch, 0.9 * inch]
    table = Table(table_data, colWidths=col_widths)
    table.setStyle(create_table_style(len(table_data)))

    elements.append(table)

    return elements


def build_part_c_table(data, styles):
    """Build Part C table for the report."""
    elements = []

    elements.append(Paragraph("Part C: First-Time Students by State of Residence", styles['SectionHeader']))
    elements.append(Paragraph(
        "First-time certificate-seeking undergraduates by state of residence, "
        "with subset enrolled within 12 months of high school graduation.",
        styles['Normal']
    ))
    elements.append(Spacer(1, 12))

    # Build table data
    table_data = [["State", "FIPS Code", "Total", "Recent HS Graduates"]]

    total_all = 0
    total_recent = 0

    for row in data:
        table_data.append([row['state'], row['fips'], row['total'], row['recent_hs']])
        total_all += row['total']
        total_recent += row['recent_hs']

    table_data.append(["TOTAL", "", total_all, total_recent])

    # Create table
    col_widths = [2.0 * inch, 1.0 * inch, 1.0 * inch, 1.5 * inch]
    table = Table(table_data, colWidths=col_widths)
    table.setStyle(create_table_style(len(table_data)))

    elements.append(table)

    return elements


def build_part_e_table(data, styles):
    """Build Part E table for the report."""
    elements = []

    elements.append(Paragraph("Part E: Retention Rates", styles['SectionHeader']))
    elements.append(Paragraph(
        "Fall 2023 first-time cohort retention calculation as of Fall 2024.",
        styles['Normal']
    ))
    elements.append(Spacer(1, 12))

    # Build table data
    table_data = [
        ["Metric", "Full-time", "Part-time"],
        ["Fall 2023 Cohort", data["Full-time"]["original_cohort"], data["Part-time"]["original_cohort"]],
        ["Exclusions", data["Full-time"]["exclusions"], data["Part-time"]["exclusions"]],
        ["Adjusted Cohort", data["Full-time"]["adjusted_cohort"], data["Part-time"]["adjusted_cohort"]],
        ["Still Enrolled Fall 2024", data["Full-time"]["still_enrolled"], data["Part-time"]["still_enrolled"]],
        ["Completed Program", data["Full-time"]["completed"], data["Part-time"]["completed"]],
        ["Total Retained", data["Full-time"]["retained"], data["Part-time"]["retained"]],
        ["RETENTION RATE", f"{data['Full-time']['retention_rate']:.1f}%", f"{data['Part-time']['retention_rate']:.1f}%"],
    ]

    # Create table
    col_widths = [2.5 * inch, 1.5 * inch, 1.5 * inch]
    table = Table(table_data, colWidths=col_widths)
    table.setStyle(create_table_style(len(table_data), has_total_row=True))

    elements.append(table)

    # Add overall retention
    total_adjusted = data["Full-time"]["adjusted_cohort"] + data["Part-time"]["adjusted_cohort"]
    total_retained = data["Full-time"]["retained"] + data["Part-time"]["retained"]
    overall_rate = (total_retained / total_adjusted * 100) if total_adjusted > 0 else 0

    elements.append(Spacer(1, 12))
    elements.append(Paragraph(
        f"<b>Overall Retention Rate: {overall_rate:.1f}%</b>",
        styles['Normal']
    ))

    return elements


def build_part_f_table(data, styles):
    """Build Part F table for the report."""
    elements = []

    elements.append(Paragraph("Part F: Student-to-Faculty Ratio", styles['SectionHeader']))
    elements.append(Paragraph(
        "FTE calculation: Full-time count + (Part-time count ÷ 3)",
        styles['Normal']
    ))
    elements.append(Spacer(1, 12))

    # Student table
    student_data = [
        ["Student Enrollment", "Count"],
        ["Full-time Students", data['ft_students']],
        ["Part-time Students", data['pt_students']],
        ["Student FTE", f"{data['student_fte']:.1f}"],
    ]

    col_widths = [2.5 * inch, 1.5 * inch]
    student_table = Table(student_data, colWidths=col_widths)
    student_table.setStyle(create_table_style(len(student_data), has_total_row=True))

    elements.append(Paragraph("Student Enrollment", styles['SubsectionHeader']))
    elements.append(student_table)
    elements.append(Spacer(1, 12))

    # Faculty table
    faculty_data = [
        ["Instructional Staff", "Count"],
        ["Full-time Faculty", data['ft_faculty']],
        ["Part-time Faculty", data['pt_faculty']],
        ["Faculty FTE", f"{data['faculty_fte']:.1f}"],
    ]

    faculty_table = Table(faculty_data, colWidths=col_widths)
    faculty_table.setStyle(create_table_style(len(faculty_data), has_total_row=True))

    elements.append(Paragraph("Instructional Staff (Teaching Credit Courses)", styles['SubsectionHeader']))
    elements.append(faculty_table)
    elements.append(Spacer(1, 20))

    # Ratio highlight
    ratio_data = [
        ["Student-to-Faculty Ratio", f"{data['ratio']:.1f} to 1"],
    ]

    ratio_table = Table(ratio_data, colWidths=[2.5 * inch, 1.5 * inch])
    ratio_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), HEADER_COLOR),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.white),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 12),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
    ]))

    elements.append(ratio_table)

    return elements


def generate_ipeds_report(institution_name="Sample Community College"):
    """
    Generate a complete IPEDS Fall Enrollment PDF report.

    Args:
        institution_name: Name of the institution for the report header

    Returns:
        bytes: PDF file content as bytes
    """
    # Create buffer for PDF
    buffer = io.BytesIO()

    # Create document
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=0.5 * inch,
        leftMargin=0.5 * inch,
        topMargin=0.5 * inch,
        bottomMargin=0.5 * inch,
    )

    # Get styles
    styles = get_styles()

    # Build document elements
    elements = []

    # Title page content
    elements.append(Spacer(1, 1 * inch))
    elements.append(Paragraph(institution_name, styles['ReportTitle']))
    elements.append(Paragraph("IPEDS Fall Enrollment Survey Data", styles['ReportTitle']))
    elements.append(Spacer(1, 0.5 * inch))

    timestamp = datetime.now().strftime("%B %d, %Y at %I:%M %p")
    elements.append(Paragraph(f"Generated: {timestamp}", styles['ReportSubtitle']))
    elements.append(Paragraph("Academic Year 2024-25", styles['ReportSubtitle']))

    elements.append(PageBreak())

    # Generate all data
    part_a_data = generate_part_a()
    part_b_data = generate_part_b()
    part_c_data = generate_part_c()
    part_e_data = generate_part_e()
    part_f_data = generate_part_f()

    # Build Part A
    elements.extend(build_part_a_tables(part_a_data, styles))
    elements.append(PageBreak())

    # Build Part B
    elements.extend(build_part_b_table(part_b_data, styles))
    elements.append(PageBreak())

    # Build Part C
    elements.extend(build_part_c_table(part_c_data, styles))
    elements.append(Spacer(1, 0.5 * inch))

    # Build Part E
    elements.extend(build_part_e_table(part_e_data, styles))
    elements.append(PageBreak())

    # Build Part F
    elements.extend(build_part_f_table(part_f_data, styles))

    # Footer note
    elements.append(Spacer(1, 1 * inch))
    elements.append(Paragraph(
        "<i>This report was generated by the IPEDS Fall Enrollment Assistant. "
        "Data should be verified before submission to IPEDS.</i>",
        styles['Normal']
    ))

    # Build PDF
    doc.build(elements)

    # Get PDF content
    pdf_content = buffer.getvalue()
    buffer.close()

    return pdf_content


def save_report(filepath, institution_name="Sample Community College"):
    """
    Save IPEDS report to a file.

    Args:
        filepath: Path to save the PDF
        institution_name: Name of the institution
    """
    pdf_content = generate_ipeds_report(institution_name)

    with open(filepath, 'wb') as f:
        f.write(pdf_content)

    return filepath


if __name__ == "__main__":
    # Test PDF generation
    filepath = save_report("test_ipeds_report.pdf", "Test Community College")
    print(f"Report saved to: {filepath}")
