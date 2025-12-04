"""
IPEDS Query Engine for Fall Enrollment Survey

Generates data for each IPEDS Fall Enrollment component:
- Part A: Enrollment by race/ethnicity and gender
- Part B: Enrollment by age group
- Part C: First-time students by state of residence
- Part E: Retention rates
- Part F: Student-to-faculty ratio
"""

import sqlite3
from .database import get_connection

# IPEDS Race/Ethnicity categories in required order
RACE_ETHNICITY_ORDER = [
    "U.S. Nonresident",
    "Hispanic/Latino",
    "American Indian or Alaska Native",
    "Asian",
    "Black or African American",
    "Native Hawaiian or Other Pacific Islander",
    "White",
    "Two or more races",
    "Race and ethnicity unknown",
]

# Age groups for Part B
AGE_GROUPS = [
    ("Under 18", 0, 17),
    ("18-19", 18, 19),
    ("20-21", 20, 21),
    ("22-24", 22, 24),
    ("25-29", 25, 29),
    ("30-34", 30, 34),
    ("35-39", 35, 39),
    ("40-49", 40, 49),
    ("50-64", 50, 64),
    ("65 and over", 65, 200),
]


def generate_part_a():
    """
    Generate Part A: Enrollment by race/ethnicity and gender.

    Returns enrollment counts with columns for:
    - First-time certificate-seeking
    - Other certificate-seeking (Transfer-in + Continuing)
    - Non-certificate-seeking
    - Total

    Separated by full-time and part-time attendance status.
    """
    conn = get_connection()
    cursor = conn.cursor()

    results = {
        "Full-time": {"Men": {}, "Women": {}},
        "Part-time": {"Men": {}, "Women": {}},
    }

    for attendance in ["Full-time", "Part-time"]:
        for gender in ["Men", "Women"]:
            for race in RACE_ETHNICITY_ORDER:
                # First-time certificate-seeking
                cursor.execute("""
                    SELECT COUNT(*) FROM students
                    WHERE attendance_status = ?
                    AND gender = ?
                    AND race_ethnicity = ?
                    AND enrollment_type = 'First-time'
                    AND seeking_status = 'Certificate-seeking'
                """, (attendance, gender, race))
                first_time = cursor.fetchone()[0]

                # Other certificate-seeking (Transfer + Continuing)
                cursor.execute("""
                    SELECT COUNT(*) FROM students
                    WHERE attendance_status = ?
                    AND gender = ?
                    AND race_ethnicity = ?
                    AND enrollment_type IN ('Transfer-in', 'Continuing')
                    AND seeking_status = 'Certificate-seeking'
                """, (attendance, gender, race))
                other_cert = cursor.fetchone()[0]

                # Non-certificate-seeking
                cursor.execute("""
                    SELECT COUNT(*) FROM students
                    WHERE attendance_status = ?
                    AND gender = ?
                    AND race_ethnicity = ?
                    AND seeking_status = 'Non-certificate-seeking'
                """, (attendance, gender, race))
                non_cert = cursor.fetchone()[0]

                total = first_time + other_cert + non_cert

                results[attendance][gender][race] = {
                    "first_time_cert": first_time,
                    "other_cert": other_cert,
                    "non_cert": non_cert,
                    "total": total,
                }

    conn.close()
    return results


def format_part_a(results):
    """Format Part A results as a readable table."""
    output = []
    output.append("=" * 100)
    output.append("IPEDS FALL ENROLLMENT - PART A: ENROLLMENT BY RACE/ETHNICITY AND GENDER")
    output.append("=" * 100)

    for attendance in ["Full-time", "Part-time"]:
        output.append(f"\n{attendance.upper()} STUDENTS")
        output.append("-" * 100)

        # Header
        header = f"{'Race/Ethnicity':<45} {'First-Time':>12} {'Other Cert':>12} {'Non-Cert':>12} {'Total':>12}"
        output.append(header)
        output.append("-" * 100)

        for gender in ["Men", "Women"]:
            output.append(f"\n  {gender}")

            gender_totals = {"first_time_cert": 0, "other_cert": 0, "non_cert": 0, "total": 0}

            for race in RACE_ETHNICITY_ORDER:
                data = results[attendance][gender][race]
                row = f"    {race:<43} {data['first_time_cert']:>12} {data['other_cert']:>12} {data['non_cert']:>12} {data['total']:>12}"
                output.append(row)

                for key in gender_totals:
                    gender_totals[key] += data[key]

            output.append(f"    {'TOTAL ' + gender:<43} {gender_totals['first_time_cert']:>12} {gender_totals['other_cert']:>12} {gender_totals['non_cert']:>12} {gender_totals['total']:>12}")

        # Grand total for attendance status
        output.append("")
        grand_totals = {"first_time_cert": 0, "other_cert": 0, "non_cert": 0, "total": 0}
        for gender in ["Men", "Women"]:
            for race in RACE_ETHNICITY_ORDER:
                data = results[attendance][gender][race]
                for key in grand_totals:
                    grand_totals[key] += data[key]

        output.append(f"{'GRAND TOTAL ' + attendance:<45} {grand_totals['first_time_cert']:>12} {grand_totals['other_cert']:>12} {grand_totals['non_cert']:>12} {grand_totals['total']:>12}")

    return "\n".join(output)


def generate_part_b():
    """
    Generate Part B: Enrollment by age group.

    Returns enrollment counts by age group, gender, and attendance status.
    """
    conn = get_connection()
    cursor = conn.cursor()

    results = {
        "Full-time": {"Men": {}, "Women": {}},
        "Part-time": {"Men": {}, "Women": {}},
    }

    for attendance in ["Full-time", "Part-time"]:
        for gender in ["Men", "Women"]:
            for age_label, min_age, max_age in AGE_GROUPS:
                cursor.execute("""
                    SELECT COUNT(*) FROM students
                    WHERE attendance_status = ?
                    AND gender = ?
                    AND age >= ? AND age <= ?
                """, (attendance, gender, min_age, max_age))
                count = cursor.fetchone()[0]
                results[attendance][gender][age_label] = count

    conn.close()
    return results


def format_part_b(results):
    """Format Part B results as a readable table."""
    output = []
    output.append("=" * 80)
    output.append("IPEDS FALL ENROLLMENT - PART B: ENROLLMENT BY AGE")
    output.append("=" * 80)

    # Header
    output.append(f"\n{'Age Group':<20} {'FT Men':>10} {'FT Women':>10} {'PT Men':>10} {'PT Women':>10} {'Total':>10}")
    output.append("-" * 80)

    grand_total = 0
    totals = {"FT Men": 0, "FT Women": 0, "PT Men": 0, "PT Women": 0}

    for age_label, _, _ in AGE_GROUPS:
        ft_men = results["Full-time"]["Men"].get(age_label, 0)
        ft_women = results["Full-time"]["Women"].get(age_label, 0)
        pt_men = results["Part-time"]["Men"].get(age_label, 0)
        pt_women = results["Part-time"]["Women"].get(age_label, 0)
        row_total = ft_men + ft_women + pt_men + pt_women

        totals["FT Men"] += ft_men
        totals["FT Women"] += ft_women
        totals["PT Men"] += pt_men
        totals["PT Women"] += pt_women
        grand_total += row_total

        row = f"{age_label:<20} {ft_men:>10} {ft_women:>10} {pt_men:>10} {pt_women:>10} {row_total:>10}"
        output.append(row)

    output.append("-" * 80)
    total_row = f"{'TOTAL':<20} {totals['FT Men']:>10} {totals['FT Women']:>10} {totals['PT Men']:>10} {totals['PT Women']:>10} {grand_total:>10}"
    output.append(total_row)

    return "\n".join(output)


def generate_part_c():
    """
    Generate Part C: First-time certificate-seeking students by state of residence.

    Returns counts by state with subset for recent high school graduates
    (enrolled within 12 months of HS graduation).
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Get all first-time certificate-seeking students by state
    cursor.execute("""
        SELECT state_of_residence, state_fips, COUNT(*) as total,
               SUM(recent_hs_graduate) as recent_hs
        FROM students
        WHERE enrollment_type = 'First-time'
        AND seeking_status = 'Certificate-seeking'
        GROUP BY state_of_residence, state_fips
        ORDER BY total DESC
    """)

    results = []
    for row in cursor.fetchall():
        results.append({
            "state": row[0],
            "fips": row[1],
            "total": row[2],
            "recent_hs": row[3] or 0,
        })

    conn.close()
    return results


def format_part_c(results):
    """Format Part C results as a readable table."""
    output = []
    output.append("=" * 70)
    output.append("IPEDS FALL ENROLLMENT - PART C: FIRST-TIME STUDENTS BY STATE")
    output.append("=" * 70)
    output.append("\nFirst-time certificate-seeking undergraduates by state of residence")
    output.append("with subset enrolled within 12 months of high school graduation\n")

    # Header
    output.append(f"{'State':<30} {'FIPS':>8} {'Total':>12} {'Recent HS Grad':>15}")
    output.append("-" * 70)

    total_all = 0
    total_recent = 0

    for row in results:
        line = f"{row['state']:<30} {row['fips']:>8} {row['total']:>12} {row['recent_hs']:>15}"
        output.append(line)
        total_all += row['total']
        total_recent += row['recent_hs']

    output.append("-" * 70)
    output.append(f"{'TOTAL':<30} {'':>8} {total_all:>12} {total_recent:>15}")

    return "\n".join(output)


def generate_part_e():
    """
    Generate Part E: Retention rates.

    Calculates retention for Fall 2023 first-time cohort showing:
    - Original cohort size
    - Exclusions (Armed forces, Deceased, Church mission)
    - Adjusted cohort (original - exclusions)
    - Number retained (still enrolled + completers)
    - Retention rate percentage

    Separated by full-time and part-time.
    """
    conn = get_connection()
    cursor = conn.cursor()

    results = {}

    for attendance in ["Full-time", "Part-time"]:
        # Original cohort
        cursor.execute("""
            SELECT COUNT(*) FROM prior_year_cohort
            WHERE cohort_year = 2023 AND attendance_status = ?
        """, (attendance,))
        original = cursor.fetchone()[0]

        # Exclusions
        cursor.execute("""
            SELECT COUNT(*) FROM prior_year_cohort
            WHERE cohort_year = 2023 AND attendance_status = ?
            AND exclusion_reason IS NOT NULL
        """, (attendance,))
        exclusions = cursor.fetchone()[0]

        # Adjusted cohort
        adjusted = original - exclusions

        # Still enrolled
        cursor.execute("""
            SELECT COUNT(*) FROM prior_year_cohort
            WHERE cohort_year = 2023 AND attendance_status = ?
            AND still_enrolled = 1 AND exclusion_reason IS NULL
        """, (attendance,))
        still_enrolled = cursor.fetchone()[0]

        # Completed program
        cursor.execute("""
            SELECT COUNT(*) FROM prior_year_cohort
            WHERE cohort_year = 2023 AND attendance_status = ?
            AND completed_program = 1 AND exclusion_reason IS NULL
        """, (attendance,))
        completed = cursor.fetchone()[0]

        # Retained = still enrolled + completed
        retained = still_enrolled + completed

        # Retention rate
        retention_rate = (retained / adjusted * 100) if adjusted > 0 else 0

        results[attendance] = {
            "original_cohort": original,
            "exclusions": exclusions,
            "adjusted_cohort": adjusted,
            "still_enrolled": still_enrolled,
            "completed": completed,
            "retained": retained,
            "retention_rate": retention_rate,
        }

    conn.close()
    return results


def format_part_e(results):
    """Format Part E results as a readable table."""
    output = []
    output.append("=" * 80)
    output.append("IPEDS FALL ENROLLMENT - PART E: RETENTION RATES")
    output.append("=" * 80)
    output.append("\nFall 2023 First-time Cohort Retention (as of Fall 2024)\n")

    # Header
    output.append(f"{'Metric':<35} {'Full-time':>20} {'Part-time':>20}")
    output.append("-" * 80)

    metrics = [
        ("Fall 2023 Cohort", "original_cohort"),
        ("Exclusions", "exclusions"),
        ("Adjusted Cohort", "adjusted_cohort"),
        ("Still Enrolled Fall 2024", "still_enrolled"),
        ("Completed Program", "completed"),
        ("Total Retained", "retained"),
    ]

    for label, key in metrics:
        ft_val = results["Full-time"][key]
        pt_val = results["Part-time"][key]
        output.append(f"{label:<35} {ft_val:>20} {pt_val:>20}")

    output.append("-" * 80)
    ft_rate = results["Full-time"]["retention_rate"]
    pt_rate = results["Part-time"]["retention_rate"]
    output.append(f"{'RETENTION RATE':<35} {ft_rate:>19.1f}% {pt_rate:>19.1f}%")

    # Calculate overall retention
    total_adjusted = results["Full-time"]["adjusted_cohort"] + results["Part-time"]["adjusted_cohort"]
    total_retained = results["Full-time"]["retained"] + results["Part-time"]["retained"]
    overall_rate = (total_retained / total_adjusted * 100) if total_adjusted > 0 else 0

    output.append("")
    output.append(f"{'OVERALL RETENTION RATE':<35} {overall_rate:>40.1f}%")

    return "\n".join(output)


def generate_part_f():
    """
    Generate Part F: Student-to-faculty ratio.

    FTE calculation:
    - Student FTE = Full-time count + (Part-time count / 3)
    - Faculty FTE = Full-time count + (Part-time count / 3)

    Only includes instructional staff who teach credit courses.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Student counts
    cursor.execute("SELECT COUNT(*) FROM students WHERE attendance_status = 'Full-time'")
    ft_students = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM students WHERE attendance_status = 'Part-time'")
    pt_students = cursor.fetchone()[0]

    student_fte = ft_students + (pt_students / 3)

    # Faculty counts (only those teaching credit courses)
    cursor.execute("""
        SELECT COUNT(*) FROM instructional_staff
        WHERE status = 'Full-time' AND teaches_credit_courses = 1
    """)
    ft_faculty = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM instructional_staff
        WHERE status = 'Part-time' AND teaches_credit_courses = 1
    """)
    pt_faculty = cursor.fetchone()[0]

    faculty_fte = ft_faculty + (pt_faculty / 3)

    # Student-to-faculty ratio
    ratio = student_fte / faculty_fte if faculty_fte > 0 else 0

    conn.close()

    return {
        "ft_students": ft_students,
        "pt_students": pt_students,
        "student_fte": student_fte,
        "ft_faculty": ft_faculty,
        "pt_faculty": pt_faculty,
        "faculty_fte": faculty_fte,
        "ratio": ratio,
    }


def format_part_f(results):
    """Format Part F results as a readable table."""
    output = []
    output.append("=" * 60)
    output.append("IPEDS FALL ENROLLMENT - PART F: STUDENT-TO-FACULTY RATIO")
    output.append("=" * 60)

    output.append("\nSTUDENT ENROLLMENT")
    output.append("-" * 60)
    output.append(f"  Full-time students:         {results['ft_students']:>10}")
    output.append(f"  Part-time students:         {results['pt_students']:>10}")
    output.append(f"  Student FTE (FT + PT/3):    {results['student_fte']:>10.1f}")

    output.append("\nINSTRUCTIONAL STAFF (Teaching Credit Courses)")
    output.append("-" * 60)
    output.append(f"  Full-time faculty:          {results['ft_faculty']:>10}")
    output.append(f"  Part-time faculty:          {results['pt_faculty']:>10}")
    output.append(f"  Faculty FTE (FT + PT/3):    {results['faculty_fte']:>10.1f}")

    output.append("\n" + "=" * 60)
    output.append(f"  STUDENT-TO-FACULTY RATIO:   {results['ratio']:>10.1f} to 1")
    output.append("=" * 60)

    return "\n".join(output)


# Convenience functions that return formatted output
def get_part_a_formatted():
    """Generate and format Part A data."""
    return format_part_a(generate_part_a())


def get_part_b_formatted():
    """Generate and format Part B data."""
    return format_part_b(generate_part_b())


def get_part_c_formatted():
    """Generate and format Part C data."""
    return format_part_c(generate_part_c())


def get_part_e_formatted():
    """Generate and format Part E data."""
    return format_part_e(generate_part_e())


def get_part_f_formatted():
    """Generate and format Part F data."""
    return format_part_f(generate_part_f())


if __name__ == "__main__":
    # Test all parts
    print(get_part_a_formatted())
    print("\n\n")
    print(get_part_b_formatted())
    print("\n\n")
    print(get_part_c_formatted())
    print("\n\n")
    print(get_part_e_formatted())
    print("\n\n")
    print(get_part_f_formatted())
