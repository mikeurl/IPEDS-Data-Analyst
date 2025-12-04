"""
SQLite Database Generator for IPEDS Fall Enrollment Assistant

Generates synthetic student data with realistic weighted distributions
appropriate for a Midwest community college.
"""

import sqlite3
import random
import os
from pathlib import Path

# Database path
DB_PATH = Path(__file__).parent.parent / "data" / "ipeds_data.db"

# IPEDS Race/Ethnicity Categories with Midwest community college weights
RACE_ETHNICITY = [
    ("U.S. Nonresident", 0.02),
    ("Hispanic/Latino", 0.08),
    ("American Indian or Alaska Native", 0.01),
    ("Asian", 0.03),
    ("Black or African American", 0.10),
    ("Native Hawaiian or Other Pacific Islander", 0.002),
    ("White", 0.70),
    ("Two or more races", 0.04),
    ("Race and ethnicity unknown", 0.018),
]

# Gender distribution (slight female majority)
GENDER = [
    ("Women", 0.55),
    ("Men", 0.45),
]

# Attendance status (65% part-time for community college)
ATTENDANCE_STATUS = [
    ("Part-time", 0.65),
    ("Full-time", 0.35),
]

# Enrollment type
ENROLLMENT_TYPE = [
    ("First-time", 0.25),
    ("Transfer-in", 0.15),
    ("Continuing", 0.60),
]

# Seeking status (most community college students are certificate/degree-seeking)
SEEKING_STATUS = [
    ("Certificate-seeking", 0.85),
    ("Non-certificate-seeking", 0.15),
]

# Distance education status
DISTANCE_ED_STATUS = [
    ("Exclusively distance education", 0.15),
    ("Some distance education", 0.35),
    ("No distance education", 0.50),
]

# Distance education locations (for distance ed students)
DISTANCE_ED_LOCATIONS = [
    "Same state - same county",
    "Same state - different county",
    "Different state",
    "Foreign country",
]

# State FIPS codes (Midwest focus with some out-of-state)
STATE_FIPS = [
    ("Illinois", "17", 0.40),
    ("Indiana", "18", 0.15),
    ("Iowa", "19", 0.10),
    ("Michigan", "26", 0.08),
    ("Minnesota", "27", 0.05),
    ("Missouri", "29", 0.05),
    ("Ohio", "39", 0.07),
    ("Wisconsin", "55", 0.05),
    ("Other", "99", 0.05),
]

# Age distribution weights (skewing younger but with adult learners)
AGE_RANGES = [
    ((16, 17), 0.05),   # Under 18
    ((18, 19), 0.25),   # 18-19
    ((20, 21), 0.15),   # 20-21
    ((22, 24), 0.12),   # 22-24
    ((25, 29), 0.15),   # 25-29
    ((30, 34), 0.10),   # 30-34
    ((35, 39), 0.07),   # 35-39
    ((40, 49), 0.06),   # 40-49
    ((50, 64), 0.04),   # 50-64
    ((65, 75), 0.01),   # 65 and over
]


def weighted_choice(choices):
    """Select from weighted choices."""
    items = [c[0] for c in choices]
    weights = [c[1] for c in choices]
    return random.choices(items, weights=weights, k=1)[0]


def weighted_choice_with_data(choices):
    """Select from weighted choices with additional data."""
    weights = [c[2] for c in choices]
    selected = random.choices(choices, weights=weights, k=1)[0]
    return selected[0], selected[1]


def generate_age():
    """Generate age based on weighted distribution."""
    age_range = weighted_choice(AGE_RANGES)
    return random.randint(age_range[0], age_range[1])


def create_database(num_students=1500, force_recreate=False):
    """
    Create SQLite database with synthetic student data.

    Args:
        num_students: Number of students to generate (default 1500)
        force_recreate: If True, delete existing database and recreate
    """
    # Create data directory if it doesn't exist
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    if DB_PATH.exists() and not force_recreate:
        return str(DB_PATH)

    if DB_PATH.exists():
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Create students table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            student_id INTEGER PRIMARY KEY,
            cohort_year INTEGER NOT NULL,
            race_ethnicity TEXT NOT NULL,
            gender TEXT NOT NULL,
            attendance_status TEXT NOT NULL,
            enrollment_type TEXT NOT NULL,
            seeking_status TEXT NOT NULL,
            age INTEGER NOT NULL,
            state_of_residence TEXT NOT NULL,
            state_fips TEXT NOT NULL,
            distance_ed_status TEXT NOT NULL,
            distance_ed_location TEXT,
            recent_hs_graduate INTEGER NOT NULL
        )
    """)

    # Create prior_year_cohort table for retention calculations
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS prior_year_cohort (
            student_id INTEGER PRIMARY KEY,
            cohort_year INTEGER NOT NULL,
            attendance_status TEXT NOT NULL,
            still_enrolled INTEGER NOT NULL,
            completed_program INTEGER NOT NULL,
            exclusion_reason TEXT
        )
    """)

    # Create instructional_staff table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS instructional_staff (
            staff_id INTEGER PRIMARY KEY,
            status TEXT NOT NULL,
            teaches_credit_courses INTEGER NOT NULL
        )
    """)

    # Set random seed for reproducibility
    random.seed(42)

    # Generate current year students
    students = []
    for i in range(1, num_students + 1):
        race_ethnicity = weighted_choice(RACE_ETHNICITY)
        gender = weighted_choice(GENDER)
        attendance_status = weighted_choice(ATTENDANCE_STATUS)
        enrollment_type = weighted_choice(ENROLLMENT_TYPE)
        seeking_status = weighted_choice(SEEKING_STATUS)
        age = generate_age()
        state, state_fips = weighted_choice_with_data(STATE_FIPS)
        distance_ed_status = weighted_choice(DISTANCE_ED_STATUS)

        # Distance education location only for DE students
        distance_ed_location = None
        if distance_ed_status != "No distance education":
            distance_ed_location = random.choice(DISTANCE_ED_LOCATIONS)

        # Recent HS graduate - more likely for younger first-time students
        recent_hs_graduate = 0
        if enrollment_type == "First-time" and age <= 20:
            recent_hs_graduate = 1 if random.random() < 0.75 else 0
        elif enrollment_type == "First-time" and age <= 22:
            recent_hs_graduate = 1 if random.random() < 0.30 else 0

        students.append((
            i,  # student_id
            2024,  # cohort_year
            race_ethnicity,
            gender,
            attendance_status,
            enrollment_type,
            seeking_status,
            age,
            state,
            state_fips,
            distance_ed_status,
            distance_ed_location,
            recent_hs_graduate
        ))

    cursor.executemany("""
        INSERT INTO students VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, students)

    # Generate prior year cohort (Fall 2023 first-time students for retention)
    # Approximately 300 first-time students from prior year
    prior_cohort = []
    prior_cohort_size = 300

    for i in range(1, prior_cohort_size + 1):
        attendance_status = weighted_choice(ATTENDANCE_STATUS)

        # Retention outcomes - higher for full-time
        if attendance_status == "Full-time":
            still_enrolled = 1 if random.random() < 0.55 else 0
            completed = 1 if random.random() < 0.08 else 0
            exclusion = None
            if random.random() < 0.03:
                exclusion = random.choice(["Armed forces", "Deceased", "Church mission"])
        else:
            still_enrolled = 1 if random.random() < 0.40 else 0
            completed = 1 if random.random() < 0.05 else 0
            exclusion = None
            if random.random() < 0.02:
                exclusion = random.choice(["Armed forces", "Deceased", "Church mission"])

        prior_cohort.append((
            10000 + i,  # student_id (different range from current)
            2023,  # cohort_year
            attendance_status,
            still_enrolled,
            completed,
            exclusion
        ))

    cursor.executemany("""
        INSERT INTO prior_year_cohort VALUES (?, ?, ?, ?, ?, ?)
    """, prior_cohort)

    # Generate instructional staff
    # Approximately 150 staff members
    staff = []
    num_staff = 150

    for i in range(1, num_staff + 1):
        # Community colleges have more part-time faculty
        status = "Part-time" if random.random() < 0.60 else "Full-time"
        teaches_credit = 1 if random.random() < 0.85 else 0

        staff.append((
            i,
            status,
            teaches_credit
        ))

    cursor.executemany("""
        INSERT INTO instructional_staff VALUES (?, ?, ?)
    """, staff)

    conn.commit()
    conn.close()

    return str(DB_PATH)


def get_connection():
    """Get a connection to the database, creating it if necessary."""
    if not DB_PATH.exists():
        create_database()
    return sqlite3.connect(DB_PATH)


def reset_database():
    """Reset the database with fresh data."""
    return create_database(force_recreate=True)


if __name__ == "__main__":
    # Create database when run directly
    db_path = create_database(force_recreate=True)
    print(f"Database created at: {db_path}")

    # Print some stats
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM students")
    print(f"Total students: {cursor.fetchone()[0]}")

    cursor.execute("SELECT COUNT(*) FROM prior_year_cohort")
    print(f"Prior year cohort size: {cursor.fetchone()[0]}")

    cursor.execute("SELECT COUNT(*) FROM instructional_staff")
    print(f"Instructional staff: {cursor.fetchone()[0]}")

    conn.close()
