import re
from datetime import datetime


# =========================================================
# MRZ CHARACTER CHECK DIGIT
# =========================================================

def calculate_check_digit(value):
    """
    Calculate ICAO MRZ check digit.

    Character values:
        0-9 -> 0-9
        A-Z -> 10-35
        <   -> 0

    Repeating weights:
        7, 3, 1
    """

    weights = [7, 3, 1]
    total = 0

    for index, char in enumerate(value):

        if char.isdigit():
            number = int(char)

        elif "A" <= char <= "Z":
            number = ord(char) - ord("A") + 10

        elif char == "<":
            number = 0

        else:
            # Unknown character
            number = 0

        total += number * weights[index % 3]

    return total % 10


# =========================================================
# NORMALIZE OCR OUTPUT
# =========================================================

def normalize_mrz_line(line):
    """
    Clean OCR text so it can be compared with MRZ format.
    """

    if not line:
        return ""

    line = str(line).upper().strip()

    # Common OCR substitutions
    replacements = {
        "«": "<",
        "‹": "<",
        "≤": "<",
        "—": "<",
        "_": "<",
    }

    for old, new in replacements.items():
        line = line.replace(old, new)

    # Keep only valid MRZ characters
    line = re.sub(r"[^A-Z0-9<]", "", line)

    return line


# =========================================================
# MRZ LINE SCORE
# =========================================================

def mrz_line_score(line, first_line=False, second_line=False):
    """
    Give a score showing how likely a line is to be
    a passport TD3 MRZ line.
    """

    score = 0

    length = len(line)

    # TD3 MRZ = 44 characters
    if length == 44:
        score += 10

    elif 42 <= length <= 46:
        score += 7

    elif 38 <= length <= 48:
        score += 4

    else:
        return 0

    # MRZ uses a lot of <
    less_than_count = line.count("<")

    if less_than_count >= 10:
        score += 8

    elif less_than_count >= 5:
        score += 5

    elif less_than_count >= 2:
        score += 2

    # First line of TD3 starts with P<
    if first_line:

        if line.startswith("P<"):
            score += 20

        elif line.startswith("P"):
            score += 8

    # Second line normally contains many digits
    if second_line:

        digit_count = sum(char.isdigit() for char in line)

        if digit_count >= 8:
            score += 10

        elif digit_count >= 5:
            score += 6

        elif digit_count >= 2:
            score += 2

    return score


# =========================================================
# FIND PASSPORT MRZ
# =========================================================

def find_mrz_lines(ocr_text):
    """
    Find the two TD3 passport MRZ lines from OCR output.

    Returns:
        (line1, line2)

    or:

        (None, None)
    """

    if not ocr_text:
        return None, None

    normalized_lines = []

    for index, text in enumerate(ocr_text):

        cleaned = normalize_mrz_line(text)

        if not cleaned:
            continue

        normalized_lines.append(
            {
                "index": index,
                "text": cleaned,
            }
        )

    # -----------------------------------------------------
    # Find best possible first MRZ line
    # -----------------------------------------------------

    first_candidates = []

    for item in normalized_lines:

        line = item["text"]

        score = mrz_line_score(
            line,
            first_line=True
        )

        if score > 0:

            first_candidates.append(
                {
                    "index": item["index"],
                    "text": line,
                    "score": score,
                }
            )

    # Strong preference for actual P< line
    first_candidates.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    # -----------------------------------------------------
    # Search each first-line candidate
    # -----------------------------------------------------

    for first in first_candidates:

        first_index = first["index"]
        first_line = first["text"]

        # Only consider nearby OCR lines as second line.
        second_candidates = []

        for item in normalized_lines:

            second_index = item["index"]
            second_line = item["text"]

            # Second line should occur after first line
            if second_index <= first_index:
                continue

            # OCR should normally detect MRZ lines close together
            if second_index - first_index > 4:
                continue

            score = mrz_line_score(
                second_line,
                second_line=True
            )

            if score > 0:

                second_candidates.append(
                    {
                        "index": second_index,
                        "text": second_line,
                        "score": score,
                    }
                )

        second_candidates.sort(
            key=lambda x: x["score"],
            reverse=True
        )

        for second in second_candidates:

            second_line = second["text"]

            # Must contain digits
            if not any(char.isdigit() for char in second_line):
                continue

            # A TD3 second line should contain at least
            # enough characters to hold passport fields.
            if len(second_line) < 35:
                continue

            # Prefer a first line that really starts P<
            if first_line.startswith("P<"):

                return (
                    first_line.ljust(44, "<")[:44],
                    second_line.ljust(44, "<")[:44]
                )

    # -----------------------------------------------------
    # Fallback:
    # Search for any strong pair containing P
    # -----------------------------------------------------

    for i, item in enumerate(normalized_lines):

        line1 = item["text"]

        if not line1.startswith("P"):
            continue

        if len(line1) < 35:
            continue

        for j in range(i + 1, len(normalized_lines)):

            if j - i > 4:
                break

            line2 = normalized_lines[j]["text"]

            if len(line2) < 35:
                continue

            if not any(char.isdigit() for char in line2):
                continue

            if line1.count("<") < 3:
                continue

            return (
                line1.ljust(44, "<")[:44],
                line2.ljust(44, "<")[:44]
            )

    return None, None


# =========================================================
# DATE CONVERSION
# =========================================================

def convert_mrz_date(value):
    """
    Convert YYMMDD to YYYY-MM-DD.

    For this prototype:
        00-29 -> 2000-2029
        30-99 -> 1930-1999
    """

    if len(value) != 6:
        return None

    if not value.isdigit():
        return None

    year = int(value[0:2])
    month = int(value[2:4])
    day = int(value[4:6])

    if year <= 29:
        full_year = 2000 + year
    else:
        full_year = 1900 + year

    try:

        date_value = datetime(
            full_year,
            month,
            day
        )

        return date_value.strftime("%Y-%m-%d")

    except ValueError:

        return None


# =========================================================
# PARSE TD3 PASSPORT MRZ
# =========================================================

def parse_passport_mrz(line1, line2):
    """
    Parse ICAO TD3 passport MRZ.

    TD3:

    Line 1:
        P<ISSUER<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<

    Line 2:
        PASSPORTNO<C
        NATIONALITY
        DOB<C
        SEX
        EXPIRY<C
        PERSONALNUMBER<C
        FINALCHECK
    """

    line1 = normalize_mrz_line(line1)
    line2 = normalize_mrz_line(line2)

    # Normalize to exactly 44 characters
    line1 = line1.ljust(44, "<")[:44]
    line2 = line2.ljust(44, "<")[:44]

    # =====================================================
    # LINE 1
    # =====================================================

    document_type = line1[0]

    issuing_country = line1[2:5]

    name_section = line1[5:44]

    # Split surname and given names
    if "<<" in name_section:

        surname_part, given_name_part = name_section.split(
            "<<",
            1
        )

    else:

        surname_part = name_section
        given_name_part = ""

    surname = surname_part.replace(
        "<",
        " "
    ).strip()

    given_names = given_name_part.replace(
        "<",
        " "
    ).strip()

    # =====================================================
    # LINE 2
    # =====================================================

    passport_number = line2[0:9]
    passport_check = line2[9]

    nationality = line2[10:13]

    date_of_birth_raw = line2[13:19]
    date_of_birth_check = line2[19]

    sex = line2[20]

    date_of_expiry_raw = line2[21:27]
    date_of_expiry_check = line2[27]

    personal_number = line2[28:42]
    personal_number_check = line2[42]

    final_check = line2[43]

    # =====================================================
    # CLEAN VALUES
    # =====================================================

    passport_number = passport_number.replace(
        "<",
        ""
    )

    personal_number = personal_number.replace(
        "<",
        ""
    )

    # =====================================================
    # CHECK DIGIT VALIDATION
    # =====================================================

    passport_check_valid = False

    if passport_check.isdigit():

        passport_check_valid = (
            calculate_check_digit(
                line2[0:9]
            )
            == int(passport_check)
        )

    date_of_birth_check_valid = False

    if date_of_birth_check.isdigit():

        date_of_birth_check_valid = (
            calculate_check_digit(
                line2[13:19]
            )
            == int(date_of_birth_check)
        )

    date_of_expiry_check_valid = False

    if date_of_expiry_check.isdigit():

        date_of_expiry_check_valid = (
            calculate_check_digit(
                line2[21:27]
            )
            == int(date_of_expiry_check)
        )

    personal_number_check_valid = False

    if personal_number_check.isdigit():

        personal_number_check_valid = (
            calculate_check_digit(
                line2[28:42]
            )
            == int(personal_number_check)
        )

    # =====================================================
    # FINAL MRZ CHECK
    # =====================================================

    final_check_valid = False

    if final_check.isdigit():

        final_input = (
            line2[0:10]
            + line2[13:20]
            + line2[21:28]
            + line2[28:43]
        )

        final_check_valid = (
            calculate_check_digit(
                final_input
            )
            == int(final_check)
        )

    # =====================================================
    # OVERALL VALIDITY
    # =====================================================

    mrz_valid = all(
        [
            passport_check_valid,
            date_of_birth_check_valid,
            date_of_expiry_check_valid,
            personal_number_check_valid,
            final_check_valid,
        ]
    )

    # =====================================================
    # RESULT
    # =====================================================

    return {
        "document_type": document_type,
        "issuing_country": issuing_country,
        "passport_number": passport_number,
        "surname": surname,
        "given_names": given_names,
        "nationality": nationality,
        "date_of_birth": convert_mrz_date(
            date_of_birth_raw
        ),
        "sex": sex,
        "date_of_expiry": convert_mrz_date(
            date_of_expiry_raw
        ),
        "personal_number": personal_number,

        "validation": {
            "passport_number_check": passport_check_valid,
            "date_of_birth_check": date_of_birth_check_valid,
            "date_of_expiry_check": date_of_expiry_check_valid,
            "personal_number_check": personal_number_check_valid,
            "final_check": final_check_valid,
            "mrz_valid": mrz_valid,
        },

        "raw_mrz": [
            line1,
            line2
        ],
    }


# =========================================================
# OCR TEXT -> MRZ -> STRUCTURED DATA
# =========================================================

def parse_mrz_from_ocr(ocr_text):
    """
    Complete OCR-to-MRZ pipeline.
    """

    line1, line2 = find_mrz_lines(
        ocr_text
    )

    if not line1 or not line2:

        return {
            "success": False,
            "error": "Passport MRZ not detected.",
            "data": None,
        }

    try:

        data = parse_passport_mrz(
            line1,
            line2
        )

        return {
            "success": True,
            "error": None,
            "data": data,
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error),
            "data": None,
        }