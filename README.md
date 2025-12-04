# IPEDS Fall Enrollment Assistant

A Gradio-based application that helps higher education institutional research offices complete their federal IPEDS Fall Enrollment surveys by automatically generating the required data from an institutional database.

## Features

- **IPEDS Data Generation**: Generate formatted data tables for IPEDS Fall Enrollment Parts A, B, C, E, and F
- **Natural Language Questions**: Ask questions about your enrollment data and get instant answers
- **PDF Reports**: Download professional PDF reports with all IPEDS data, formatted with color-coded headers and institutional branding
- **IPEDS Documentation**: Built-in lookup system for IPEDS terminology and definitions

## IPEDS Parts Supported

| Part | Description |
|------|-------------|
| Part A | Enrollment by Race/Ethnicity and Gender |
| Part B | Enrollment by Age Group |
| Part C | First-Time Students by State of Residence |
| Part E | Retention Rates |
| Part F | Student-to-Faculty Ratio |

## Installation

### Local Development

1. Clone the repository:
```bash
git clone https://github.com/yourusername/IPEDS-Data-Analyst.git
cd IPEDS-Data-Analyst
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the application:
```bash
python app.py
```

5. Open your browser to `http://localhost:7860`

## Deploy to Hugging Face Spaces

1. Create a new Space on [Hugging Face Spaces](https://huggingface.co/spaces)
2. Select "Gradio" as the SDK
3. Push this repository to your Space:
```bash
git remote add space https://huggingface.co/spaces/YOUR_USERNAME/YOUR_SPACE_NAME
git push space main
```

Or simply upload the files through the Hugging Face web interface.

## Project Structure

```
IPEDS-Data-Analyst/
├── app.py                 # Main Gradio application
├── requirements.txt       # Python dependencies
├── README.md              # This file
├── modules/
│   ├── __init__.py        # Module exports
│   ├── database.py        # SQLite database generator
│   ├── queries.py         # IPEDS query engine
│   ├── documentation.py   # IPEDS definitions lookup
│   └── pdf_generator.py   # PDF report generator
└── data/
    └── ipeds_data.db      # SQLite database (auto-generated)
```

## Synthetic Data

The application generates synthetic student data representing a typical Midwest community college with:

- ~1,500 students
- ~65% part-time enrollment
- Slight female majority (~55%)
- ~70% White student population
- Realistic age distribution (skewing younger with adult learners)
- Nine IPEDS race/ethnicity categories
- Prior year cohort for retention calculations
- Instructional staff for ratio calculations

### Database Tables

**students** - Current enrollment
- student_id, cohort_year, race_ethnicity, gender, attendance_status
- enrollment_type, seeking_status, age, state_of_residence, state_fips
- distance_ed_status, distance_ed_location, recent_hs_graduate

**prior_year_cohort** - Fall 2023 first-time cohort for retention
- student_id, cohort_year, attendance_status
- still_enrolled, completed_program, exclusion_reason

**instructional_staff** - Faculty for ratio calculation
- staff_id, status, teaches_credit_courses

## Usage

### IPEDS Data Generation Tab

1. Select an IPEDS part from the dropdown
2. Click "Generate Data"
3. View the formatted table matching IPEDS form structure

### Ask Questions Tab

Enter natural language questions like:
- "What is our retention rate?"
- "How many first-time students do we have?"
- "What is the definition of a first-time student?"
- "What is our student-to-faculty ratio?"

### Generate PDF Report Tab

1. Enter your institution name
2. Click "Generate PDF Report"
3. Download the professional PDF containing all IPEDS data

## Customization

To use with your actual institutional data:

1. Modify `modules/database.py` to connect to your data warehouse
2. Update the SQL queries in `modules/queries.py` to match your schema
3. Adjust field mappings as needed for your institution's data structure

## IPEDS Definitions Included

- First-time student
- Full-time student
- Part-time student
- Certificate-seeking
- Non-certificate-seeking
- Transfer-in student
- Retention rate
- Distance education
- FTE (Full-Time Equivalent)
- Race and ethnicity categories

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Disclaimer

This application is designed for demonstration and educational purposes. The synthetic data does not represent any real institution. Always verify generated data against your official institutional records before submitting to IPEDS.
