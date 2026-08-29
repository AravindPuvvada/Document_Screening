import re
from datetime import date


def clean_mrz_line(line: str) -> str:
    """Keep only characters normally used in MRZ."""
    return re.sub(r"[^A-Z0-9<]", "", line.upper())


def check_digit(data: str, expected: str) -> bool:
    """Validate an ICAO MRZ check digit."""

    weights = [7, 3, 1]

    values = {str(i): i for i in range(10)}

    for i, letter in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ"):
        values[letter] = 10 + i

    values["<"] = 0

    total = 0

    for index, char in enumerate(data):
        total += (
            values.get(char, 0)
            * weights[index % 3]
        )

    return str(total % 10) == expected


def parse_mrz_date(value: str, field: str) -> str:
    """
    Convert YYMMDD to YYYY-MM-DD.
    """

    if len(value) != 6 or not value.isdigit():
        return value

    yy = int(value[0:2])
    mm = int(value[2:4])
    dd = int(value[4:6])

    current_year = date.today().year % 100

    if field == "dob":
        year = (
            1900 + yy
            if yy > current_year
            else 2000 + yy
        )
    else:
        year = 2000 + yy if yy < 80 else 1900 + yy

    try:
        return date(year, mm, dd).isoformat()

    except ValueError:
        return value


def find_mrz_lines(ocr_text: str):
    """
    Find two passport MRZ lines from OCR output.
    """

    lines = [
        clean_mrz_line(line)
        for line in ocr_text.splitlines()
    ]

    lines = [line for line in lines if line]

    line1 = None
    line2 = None

    for i, line in enumerate(lines):

        # First passport MRZ line
        if line.startswith("P<"):

            line1 = line

            # Find second MRZ line
            for next_line in lines[i + 1:]:

                if (
                    len(next_line) >= 40
                    and "<" in next_line
                    and re.match(
                        r"^[A-Z0-9<]+$",
                        next_line
                    )
                ):
                    line2 = next_line
                    break

            break

    return line1, line2


def clean_passport_number(value: str) -> str:
    """Remove MRZ filler characters from passport number."""
    return value.replace("<", "").strip()


def clean_mrz_name(value: str) -> str:
    """Convert MRZ filler characters into normal spaces."""
    value = value.replace("<", " ")
    value = re.sub(r"\s+", " ", value)
    return value.strip()


def parse_mrz(ocr_text: str) -> dict:
    """
    Extract passport information from a two-line TD3 MRZ.
    """

    line1, line2 = find_mrz_lines(ocr_text)

    if not line1 or not line2:
        return {
            "status": "failed",
            "message": "MRZ lines not found"
        }

    # OCR can occasionally miss filler characters.
    line1 = line1[:44].ljust(44, "<")
    line2 = line2[:44].ljust(44, "<")

    # -----------------------------------------
    # FIRST MRZ LINE
    # -----------------------------------------

    document_type = line1[0]
    issuing_country = line1[2:5]

    name_field = line1[5:44]

    name_parts = name_field.split("<<", 1)

    surname = clean_mrz_name(
        name_parts[0]
    )

    given_names = ""

    if len(name_parts) > 1:
        given_names = clean_mrz_name(
            name_parts[1]
        )

    # -----------------------------------------
    # SECOND MRZ LINE
    # -----------------------------------------

    passport_number_raw = line2[0:9]
    passport_number_check = line2[9]

    nationality = line2[10:13]

    date_of_birth_raw = line2[13:19]
    date_of_birth_check = line2[19]

    sex = line2[20]

    expiry_raw = line2[21:27]
    expiry_check = line2[27]

    personal_number = line2[28:42]
    personal_number_check = line2[42]

    final_check = line2[43]

    # -----------------------------------------
    # CHECK DIGITS
    # -----------------------------------------

    passport_valid = check_digit(
        passport_number_raw,
        passport_number_check
    )

    dob_valid = check_digit(
        date_of_birth_raw,
        date_of_birth_check
    )

    expiry_valid = check_digit(
        expiry_raw,
        expiry_check
    )

    personal_valid = check_digit(
        personal_number,
        personal_number_check
    )

    composite_data = (
        line2[0:10]
        + line2[13:20]
        + line2[21:43]
    )

    composite_valid = check_digit(
        composite_data,
        final_check
    )

    all_checks_valid = all([
        passport_valid,
        dob_valid,
        expiry_valid,
        personal_valid,
        composite_valid
    ])

    # -----------------------------------------
    # RESULT
    # -----------------------------------------

    return {
        "status": "success",

        "document_type": document_type,

        "issuing_country": issuing_country,

        "surname": surname,

        "given_names": given_names,

        "passport_number": clean_passport_number(
            passport_number_raw
        ),

        "nationality": nationality,

        "date_of_birth": parse_mrz_date(
            date_of_birth_raw,
            "dob"
        ),

        "sex": sex,

        "date_of_expiry": parse_mrz_date(
            expiry_raw,
            "expiry"
        ),

        "personal_number": personal_number.replace(
            "<",
            ""
        ),

        "validation": {
            "passport_number": passport_valid,
            "date_of_birth": dob_valid,
            "date_of_expiry": expiry_valid,
            "personal_number": personal_valid,
            "composite": composite_valid,
            "mrz_valid": all_checks_valid
        },

        "mrz_lines": [
            line1,
            line2
        ]
    }