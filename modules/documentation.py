"""
IPEDS Documentation and Definitions Lookup System

Provides definitions for key IPEDS Fall Enrollment terms and concepts.
"""

# IPEDS Definitions Dictionary
IPEDS_DEFINITIONS = {
    "first-time student": {
        "term": "First-time Student",
        "definition": """A student who has no prior postsecondary experience (except as noted
below) attending any institution for the first time at the undergraduate level. This
includes students enrolled in academic or occupational programs. It also includes
students enrolled in the fall term who attended college for the first time in the
prior summer term, and students who entered with advanced standing (college credits
earned before graduation from high school).

Note: First-time students do NOT include:
- Students who transferred from another postsecondary institution
- Students who previously attended another institution at the same level
- Students returning after a gap in enrollment""",
        "keywords": ["first-time", "first time", "new student", "entering student", "freshman"],
    },
    "full-time student": {
        "term": "Full-time Student",
        "definition": """A student enrolled for 12 or more semester credits, or 12 or more
quarter credits, or 24 or more contact hours a week each term.

For IPEDS reporting purposes:
- Undergraduate: 12+ semester/quarter credits or 24+ contact hours per week
- Graduate: As defined by the institution (typically 9+ credits)

The full-time/part-time determination is based on the student's enrollment status
as of the institution's official fall reporting date (typically census date,
which is usually 2-3 weeks after the start of the term).""",
        "keywords": ["full-time", "full time", "ft", "12 credits"],
    },
    "part-time student": {
        "term": "Part-time Student",
        "definition": """A student enrolled for fewer than 12 semester credits, or fewer than
12 quarter credits, or fewer than 24 contact hours a week each term.

For IPEDS reporting purposes:
- Undergraduate: Fewer than 12 semester/quarter credits or fewer than 24 contact hours
- Graduate: As defined by the institution (typically fewer than 9 credits)

Community colleges typically have higher proportions of part-time students
compared to four-year institutions, often 60-70% of total enrollment.""",
        "keywords": ["part-time", "part time", "pt", "less than 12 credits"],
    },
    "certificate-seeking": {
        "term": "Certificate-seeking Student",
        "definition": """A student enrolled in a formal program leading to a certificate,
diploma, or degree. This includes students pursuing:

- Certificates of less than 1 academic year
- Certificates of at least 1 but less than 2 academic years
- Certificates of at least 2 but less than 4 academic years
- Associate degrees
- Bachelor's degrees
- Graduate certificates and degrees

For Fall Enrollment reporting, certificate-seeking is often combined with
degree-seeking to represent all students pursuing a formal credential.""",
        "keywords": ["certificate-seeking", "degree-seeking", "credential", "program"],
    },
    "non-certificate-seeking": {
        "term": "Non-certificate-seeking Student",
        "definition": """A student not enrolled in a formal program leading to a certificate,
diploma, or degree. This includes:

- Students taking courses for personal enrichment
- Students taking courses for professional development (non-credit)
- Dual enrollment high school students not pursuing a college credential
- Visiting students from other institutions
- Students enrolled only in non-credit courses

Non-certificate-seeking students are reported separately in IPEDS Fall Enrollment
but are still counted in total headcount enrollment.""",
        "keywords": ["non-certificate", "non-degree", "non certificate", "non degree", "personal enrichment"],
    },
    "transfer-in student": {
        "term": "Transfer-in Student",
        "definition": """A student entering the reporting institution for the first time
but known to have previously attended a postsecondary institution at the same
level (e.g., undergraduate, graduate).

Key characteristics:
- Has prior postsecondary experience at another institution
- May or may not transfer credits
- Includes students who previously attended but did not complete at another institution
- Does NOT include students who only took dual enrollment courses in high school

Transfer students are distinct from first-time students and are reported
separately in IPEDS surveys.""",
        "keywords": ["transfer", "transfer-in", "transfer in", "transferred"],
    },
    "retention rate": {
        "term": "Retention Rate",
        "definition": """The percentage of first-time students who return to the institution
to continue their studies the following fall, or who complete their program
before that time.

IPEDS Retention Rate Calculation:
1. Start with the fall first-time cohort from the prior year
2. Subtract allowable exclusions:
   - Students called to active duty in the Armed Forces
   - Students who died
   - Students who left for church missions (religious institutions only)
3. Calculate adjusted cohort = Original cohort - Exclusions
4. Count students who:
   - Are still enrolled at the institution in the current fall, OR
   - Completed their program before the current fall
5. Retention Rate = (Still Enrolled + Completers) / Adjusted Cohort × 100

Full-time and part-time students are calculated separately, as retention
rates typically differ significantly between these populations.""",
        "keywords": ["retention", "retention rate", "persist", "persistence", "return rate"],
    },
    "distance education": {
        "term": "Distance Education",
        "definition": """Education that uses one or more technologies to deliver instruction
to students who are separated from the instructor and to support regular and
substantive interaction between the students and the instructor synchronously
or asynchronously.

IPEDS Distance Education Categories:
1. Exclusively distance education: Student takes all courses via distance education
2. Some but not all distance education: Student takes at least one but not all
   courses via distance education
3. No distance education: Student takes no distance education courses

Technologies may include:
- Internet-based courses (synchronous or asynchronous)
- Two-way and one-way video transmissions
- Audio/video conferencing
- CD-ROM or DVD-based instruction

Correspondence courses are NOT considered distance education for IPEDS purposes.""",
        "keywords": ["distance education", "distance ed", "online", "remote", "virtual"],
    },
    "fte": {
        "term": "Full-Time Equivalent (FTE)",
        "definition": """A standardized measure that converts student or faculty headcount
to a common metric based on full-time status.

IPEDS FTE Calculation for Fall Enrollment:
- Student FTE = Full-time headcount + (Part-time headcount ÷ 3)
- Faculty FTE = Full-time headcount + (Part-time headcount ÷ 3)

The student-to-faculty ratio uses FTE calculations:
- Student-to-Faculty Ratio = Student FTE ÷ Instructional Faculty FTE

Note: Only instructional staff teaching credit courses are included in the
faculty FTE calculation for this ratio. Administrative staff and non-credit
instructors are excluded.""",
        "keywords": ["fte", "full-time equivalent", "student to faculty", "ratio"],
    },
    "race ethnicity": {
        "term": "Race and Ethnicity Categories",
        "definition": """IPEDS uses nine mutually exclusive race/ethnicity categories
for reporting student demographics:

1. U.S. Nonresident: A person who is not a citizen or national of the United
   States and who is in this country on a visa or temporary basis.

2. Hispanic/Latino: A person of Cuban, Mexican, Puerto Rican, South or Central
   American, or other Spanish culture or origin, regardless of race.

3. American Indian or Alaska Native: A person having origins in any of the
   original peoples of North and South America who maintains cultural identification.

4. Asian: A person having origins in any of the original peoples of the Far East,
   Southeast Asia, or the Indian subcontinent.

5. Black or African American: A person having origins in any of the Black racial
   groups of Africa.

6. Native Hawaiian or Other Pacific Islander: A person having origins in any of
   the original peoples of Hawaii, Guam, Samoa, or other Pacific Islands.

7. White: A person having origins in any of the original peoples of Europe,
   the Middle East, or North Africa.

8. Two or more races: A person who identifies with two or more race categories.

9. Race and ethnicity unknown: A person whose race and ethnicity are not known.

Note: Ethnicity (Hispanic/Latino) is collected separately from race. Hispanic/Latino
students are reported in that category regardless of race.""",
        "keywords": ["race", "ethnicity", "demographic", "hispanic", "white", "black", "asian"],
    },
}


def get_definition(term):
    """
    Look up a definition for an IPEDS term.

    Args:
        term: The term to look up (case-insensitive)

    Returns:
        Dictionary with term, definition, and keywords, or None if not found
    """
    term_lower = term.lower().strip()

    # Direct match
    if term_lower in IPEDS_DEFINITIONS:
        return IPEDS_DEFINITIONS[term_lower]

    # Search by keywords
    for key, value in IPEDS_DEFINITIONS.items():
        for keyword in value["keywords"]:
            if keyword in term_lower or term_lower in keyword:
                return value

    return None


def get_all_definitions():
    """Return all IPEDS definitions."""
    return IPEDS_DEFINITIONS


def format_definition(term):
    """
    Format a definition for display.

    Args:
        term: The term to look up

    Returns:
        Formatted string with the definition, or error message if not found
    """
    result = get_definition(term)

    if result is None:
        return f"Definition not found for: '{term}'\n\nAvailable terms:\n" + \
               "\n".join(f"  - {v['term']}" for v in IPEDS_DEFINITIONS.values())

    output = []
    output.append("=" * 70)
    output.append(f"IPEDS DEFINITION: {result['term']}")
    output.append("=" * 70)
    output.append("")
    output.append(result['definition'].strip())
    output.append("")

    return "\n".join(output)


def search_definitions(query):
    """
    Search definitions for a query string.

    Args:
        query: Search query

    Returns:
        List of matching definitions
    """
    query_lower = query.lower()
    matches = []

    for key, value in IPEDS_DEFINITIONS.items():
        # Check term name
        if query_lower in value['term'].lower():
            matches.append(value)
            continue

        # Check keywords
        for keyword in value['keywords']:
            if query_lower in keyword or keyword in query_lower:
                matches.append(value)
                break

        # Check definition text
        if query_lower in value['definition'].lower():
            if value not in matches:
                matches.append(value)

    return matches


def list_all_terms():
    """Return a formatted list of all available terms."""
    output = []
    output.append("=" * 50)
    output.append("AVAILABLE IPEDS DEFINITIONS")
    output.append("=" * 50)
    output.append("")

    for value in IPEDS_DEFINITIONS.values():
        output.append(f"  - {value['term']}")

    output.append("")
    output.append("Use the documentation lookup to get detailed definitions.")

    return "\n".join(output)


if __name__ == "__main__":
    # Test the documentation system
    print(list_all_terms())
    print("\n")
    print(format_definition("first-time student"))
    print("\n")
    print(format_definition("retention rate"))
