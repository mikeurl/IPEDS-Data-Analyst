"""
IPEDS Fall Enrollment Assistant

A Gradio-based application that helps higher education institutional research
offices complete their federal IPEDS Fall Enrollment surveys by automatically
generating the required data from an institutional database.
"""

import os
import tempfile
from datetime import datetime

import gradio as gr

# Import modules
from modules.database import create_database, reset_database
from modules.queries import (
    get_part_a_formatted,
    get_part_b_formatted,
    get_part_c_formatted,
    get_part_e_formatted,
    get_part_f_formatted,
    generate_part_a,
    generate_part_b,
    generate_part_c,
    generate_part_e,
    generate_part_f,
)
from modules.documentation import (
    get_definition,
    format_definition,
    search_definitions,
    list_all_terms,
)
from modules.pdf_generator import generate_ipeds_report

# Ensure database exists on startup
create_database()

# IPEDS Parts mapping
IPEDS_PARTS = {
    "Part A - Enrollment by Race/Ethnicity and Gender": "A",
    "Part B - Enrollment by Age": "B",
    "Part C - First-Time Students by State": "C",
    "Part E - Retention Rates": "E",
    "Part F - Student-to-Faculty Ratio": "F",
}


def generate_ipeds_data(selected_part):
    """Generate IPEDS data for the selected part."""
    part_code = IPEDS_PARTS.get(selected_part, "A")

    if part_code == "A":
        return get_part_a_formatted()
    elif part_code == "B":
        return get_part_b_formatted()
    elif part_code == "C":
        return get_part_c_formatted()
    elif part_code == "E":
        return get_part_e_formatted()
    elif part_code == "F":
        return get_part_f_formatted()
    else:
        return "Please select a valid IPEDS part."


def answer_question(question):
    """Answer natural language questions about IPEDS data."""
    question_lower = question.lower()

    # Check for definition requests
    definition_keywords = ["what is", "define", "definition", "explain", "meaning"]
    is_definition_request = any(kw in question_lower for kw in definition_keywords)

    if is_definition_request:
        # Try to extract the term being asked about
        terms_to_check = [
            "first-time student", "first time student",
            "full-time student", "full time student",
            "part-time student", "part time student",
            "certificate-seeking", "certificate seeking",
            "non-certificate-seeking", "non certificate seeking",
            "transfer-in", "transfer in", "transfer student",
            "retention rate", "retention",
            "distance education", "distance ed", "online",
            "fte", "full-time equivalent",
            "race", "ethnicity",
        ]

        for term in terms_to_check:
            if term in question_lower:
                result = get_definition(term)
                if result:
                    return format_definition(term)

        # If no specific term found, search definitions
        matches = search_definitions(question)
        if matches:
            return format_definition(matches[0]['term'].lower())

        return list_all_terms()

    # Check for data requests
    if "retention" in question_lower:
        data = generate_part_e()
        ft_rate = data["Full-time"]["retention_rate"]
        pt_rate = data["Part-time"]["retention_rate"]

        total_adjusted = data["Full-time"]["adjusted_cohort"] + data["Part-time"]["adjusted_cohort"]
        total_retained = data["Full-time"]["retained"] + data["Part-time"]["retained"]
        overall_rate = (total_retained / total_adjusted * 100) if total_adjusted > 0 else 0

        return f"""RETENTION RATE SUMMARY
{'='*50}

Full-time retention rate: {ft_rate:.1f}%
  - Fall 2023 cohort: {data['Full-time']['original_cohort']}
  - Exclusions: {data['Full-time']['exclusions']}
  - Retained: {data['Full-time']['retained']}

Part-time retention rate: {pt_rate:.1f}%
  - Fall 2023 cohort: {data['Part-time']['original_cohort']}
  - Exclusions: {data['Part-time']['exclusions']}
  - Retained: {data['Part-time']['retained']}

Overall retention rate: {overall_rate:.1f}%

For detailed breakdown, see Part E in the IPEDS Data Generation tab."""

    if "first-time" in question_lower or "first time" in question_lower:
        if "how many" in question_lower or "count" in question_lower or "number" in question_lower:
            data = generate_part_a()
            total_ft_first = 0
            total_pt_first = 0

            for attendance in ["Full-time", "Part-time"]:
                for gender in ["Men", "Women"]:
                    for race_data in data[attendance][gender].values():
                        if attendance == "Full-time":
                            total_ft_first += race_data['first_time_cert']
                        else:
                            total_pt_first += race_data['first_time_cert']

            total = total_ft_first + total_pt_first

            return f"""FIRST-TIME STUDENT COUNT
{'='*50}

First-time certificate-seeking students:
  Full-time: {total_ft_first}
  Part-time: {total_pt_first}
  Total: {total}

For detailed breakdown by race/ethnicity and gender,
see Part A in the IPEDS Data Generation tab."""

    if "student" in question_lower and "faculty" in question_lower and "ratio" in question_lower:
        data = generate_part_f()
        return f"""STUDENT-TO-FACULTY RATIO
{'='*50}

Student FTE: {data['student_fte']:.1f}
  - Full-time students: {data['ft_students']}
  - Part-time students: {data['pt_students']}

Faculty FTE: {data['faculty_fte']:.1f}
  - Full-time faculty: {data['ft_faculty']}
  - Part-time faculty: {data['pt_faculty']}

Student-to-Faculty Ratio: {data['ratio']:.1f} to 1

FTE is calculated as: Full-time + (Part-time ÷ 3)"""

    if "enrollment" in question_lower or "total" in question_lower and "student" in question_lower:
        data = generate_part_b()
        total = sum(
            sum(age_counts.values())
            for attendance in data.values()
            for age_counts in attendance.values()
        )

        ft_total = sum(
            sum(age_counts.values())
            for age_counts in data["Full-time"].values()
        )
        pt_total = sum(
            sum(age_counts.values())
            for age_counts in data["Part-time"].values()
        )

        return f"""TOTAL ENROLLMENT
{'='*50}

Total headcount enrollment: {total}
  Full-time: {ft_total}
  Part-time: {pt_total}

For detailed breakdowns, see:
  - Part A for enrollment by race/ethnicity
  - Part B for enrollment by age"""

    if "age" in question_lower:
        return get_part_b_formatted()

    if "state" in question_lower or "residence" in question_lower:
        return get_part_c_formatted()

    if "race" in question_lower or "ethnicity" in question_lower:
        return get_part_a_formatted()

    # Default response
    return """I can help you with questions about:

• Retention rates (e.g., "What is our retention rate?")
• First-time student counts (e.g., "How many first-time students?")
• Student-to-faculty ratio (e.g., "What is the student-to-faculty ratio?")
• Total enrollment (e.g., "What is our total enrollment?")
• IPEDS definitions (e.g., "What is a first-time student?")
• Enrollment by age, race/ethnicity, or state

Or use the IPEDS Data Generation tab to view complete survey parts.

Available definitions:
""" + list_all_terms()


def generate_pdf_report(institution_name):
    """Generate and return the PDF report."""
    if not institution_name.strip():
        institution_name = "Sample Community College"

    pdf_content = generate_ipeds_report(institution_name)

    # Create temporary file
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"IPEDS_Fall_Enrollment_{timestamp}.pdf"

    temp_path = os.path.join(tempfile.gettempdir(), filename)
    with open(temp_path, 'wb') as f:
        f.write(pdf_content)

    return temp_path


def regenerate_database():
    """Regenerate the synthetic database."""
    reset_database()
    return "Database regenerated successfully with new synthetic data."


# Create Gradio interface
with gr.Blocks(
    title="IPEDS Fall Enrollment Assistant",
    theme=gr.themes.Soft(primary_hue="blue"),
    css="""
    .output-text {
        font-family: 'Courier New', monospace;
        font-size: 12px;
    }
    """
) as demo:
    gr.Markdown("""
    # IPEDS Fall Enrollment Assistant

    This application helps higher education institutional research offices complete their
    federal IPEDS Fall Enrollment surveys by automatically generating the required data
    from an institutional database.

    **Features:**
    - Generate data for IPEDS Fall Enrollment Parts A, B, C, E, and F
    - Ask natural language questions about your data
    - Download professional PDF reports
    """)

    with gr.Tabs():
        # Tab 1: IPEDS Data Generation
        with gr.Tab("IPEDS Data Generation"):
            gr.Markdown("### Generate IPEDS Survey Data")
            gr.Markdown("Select an IPEDS part to generate the corresponding data table.")

            with gr.Row():
                part_dropdown = gr.Dropdown(
                    choices=list(IPEDS_PARTS.keys()),
                    value=list(IPEDS_PARTS.keys())[0],
                    label="Select IPEDS Part",
                    interactive=True,
                )
                generate_btn = gr.Button("Generate Data", variant="primary")

            output_text = gr.Textbox(
                label="IPEDS Data Output",
                lines=30,
                max_lines=50,
                elem_classes=["output-text"],
            )

            generate_btn.click(
                fn=generate_ipeds_data,
                inputs=[part_dropdown],
                outputs=[output_text],
            )

            gr.Markdown("""
            **Part Descriptions:**
            - **Part A**: Enrollment counts by race/ethnicity and gender
            - **Part B**: Enrollment counts by age group
            - **Part C**: First-time students by state of residence
            - **Part E**: Retention rates for first-time cohort
            - **Part F**: Student-to-faculty ratio
            """)

        # Tab 2: Natural Language Questions
        with gr.Tab("Ask Questions"):
            gr.Markdown("### Ask Questions About Your Data")
            gr.Markdown("Enter a question about your IPEDS data or request a definition.")

            question_input = gr.Textbox(
                label="Your Question",
                placeholder="Enter your question here...",
                lines=2,
            )
            ask_btn = gr.Button("Ask", variant="primary")

            answer_output = gr.Textbox(
                label="Answer",
                lines=20,
                max_lines=40,
                elem_classes=["output-text"],
            )

            gr.Markdown("**Example Questions:**")
            with gr.Row():
                ex1_btn = gr.Button("What is our retention rate?", size="sm")
                ex2_btn = gr.Button("How many first-time students?", size="sm")
                ex3_btn = gr.Button("What is a first-time student?", size="sm")
                ex4_btn = gr.Button("Student-to-faculty ratio?", size="sm")

            ask_btn.click(
                fn=answer_question,
                inputs=[question_input],
                outputs=[answer_output],
            )

            # Example button handlers
            ex1_btn.click(
                fn=lambda: "What is our retention rate?",
                outputs=[question_input],
            ).then(
                fn=answer_question,
                inputs=[question_input],
                outputs=[answer_output],
            )

            ex2_btn.click(
                fn=lambda: "How many first-time students do we have?",
                outputs=[question_input],
            ).then(
                fn=answer_question,
                inputs=[question_input],
                outputs=[answer_output],
            )

            ex3_btn.click(
                fn=lambda: "What is the definition of a first-time student?",
                outputs=[question_input],
            ).then(
                fn=answer_question,
                inputs=[question_input],
                outputs=[answer_output],
            )

            ex4_btn.click(
                fn=lambda: "What is our student-to-faculty ratio?",
                outputs=[question_input],
            ).then(
                fn=answer_question,
                inputs=[question_input],
                outputs=[answer_output],
            )

        # Tab 3: PDF Report
        with gr.Tab("Generate PDF Report"):
            gr.Markdown("### Download Complete IPEDS Report")
            gr.Markdown(
                "Generate a professional PDF report containing all IPEDS Fall Enrollment "
                "data with formatted tables, color-coded headers, and institution branding."
            )

            institution_input = gr.Textbox(
                label="Institution Name",
                placeholder="Enter your institution name...",
                value="Sample Community College",
            )

            pdf_btn = gr.Button("Generate PDF Report", variant="primary")

            pdf_output = gr.File(
                label="Download Report",
            )

            pdf_btn.click(
                fn=generate_pdf_report,
                inputs=[institution_input],
                outputs=[pdf_output],
            )

            gr.Markdown("""
            **Report Contents:**
            - Part A: Enrollment by Race/Ethnicity and Gender
            - Part B: Enrollment by Age
            - Part C: First-Time Students by State
            - Part E: Retention Rates
            - Part F: Student-to-Faculty Ratio

            The report includes professional formatting with:
            - Color-coded table headers
            - Alternating row colors for readability
            - Institution name and generation timestamp
            """)

        # Tab 4: Settings
        with gr.Tab("Settings"):
            gr.Markdown("### Database Settings")
            gr.Markdown(
                "The application uses a synthetic database with approximately 1,500 students "
                "representing a typical Midwest community college."
            )

            regen_btn = gr.Button("Regenerate Database", variant="secondary")
            regen_output = gr.Textbox(label="Status", lines=2)

            regen_btn.click(
                fn=regenerate_database,
                outputs=[regen_output],
            )

            gr.Markdown("""
            **Database Characteristics:**
            - ~1,500 synthetic students
            - Realistic Midwest community college demographics
            - ~65% part-time enrollment
            - Slight female majority
            - ~70% White student population
            - Age distribution skewing younger with adult learners
            - Prior year cohort for retention calculations
            - Instructional staff for ratio calculations
            """)

    gr.Markdown("""
    ---
    *IPEDS Fall Enrollment Assistant | Designed for Institutional Research Offices*

    **Note:** This application uses synthetic data for demonstration purposes.
    Replace the database module with connections to your actual institutional data systems.
    """)


# Launch configuration for Hugging Face Spaces
if __name__ == "__main__":
    demo.launch()
