"""
Phone Lookup Module
-------------------
Core logic for validating Indian mobile numbers and extracting
carrier, location, country, and registered-name information.
"""

from __future__ import annotations

import phonenumbers
from phonenumbers import carrier, geocoder, timezone
import json
import os
import subprocess
import shutil
from circle_data import get_circle


# ──────────────────────────────────────────────
# Constants
# ──────────────────────────────────────────────
COUNTRY_CODE = "IN"
AUTH_TOKEN_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".truecaller_auth.json")


# ──────────────────────────────────────────────
# Validation
# ──────────────────────────────────────────────
def validate_indian_number(number_str: str) -> phonenumbers.PhoneNumber:
    """
    Parse and validate that the given string is a valid Indian mobile number.

    Accepts formats like:
        +919876543210, 919876543210, 09876543210, 9876543210

    Returns a parsed PhoneNumber object.
    Raises ValueError if invalid.
    """
    # If user didn't add country code, assume India
    cleaned = number_str.strip().replace(" ", "").replace("-", "")

    try:
        parsed = phonenumbers.parse(cleaned, COUNTRY_CODE)
    except phonenumbers.NumberParseException as e:
        raise ValueError(f"Could not parse number: {e}")

    if not phonenumbers.is_valid_number(parsed):
        raise ValueError("The number is not a valid phone number.")

    # Ensure it's an Indian number
    if parsed.country_code != 91:
        raise ValueError(
            f"This is not an Indian number (country code +{parsed.country_code}). "
            "This tool only supports Indian mobile numbers."
        )

    return parsed


# ──────────────────────────────────────────────
# Phone Info (phonenumbers library)
# ──────────────────────────────────────────────
def get_phone_info(parsed_number: phonenumbers.PhoneNumber) -> dict:
    """
    Extract carrier, location, timezone, and country info
    from a parsed PhoneNumber using Google's libphonenumber data.
    """
    # Format the number in international format
    formatted = phonenumbers.format_number(
        parsed_number, phonenumbers.PhoneNumberFormat.INTERNATIONAL
    )

    # Carrier / operator name
    carrier_name = carrier.name_for_number(parsed_number, "en") or "Unknown"

    # Geographic description (e.g. "Delhi", "Mumbai", "Karnataka")
    location = geocoder.description_for_number(parsed_number, "en") or "Unknown"

    # If geocoder returns generic "India", use telecom circle prefix lookup
    if location.lower() in ("india", "unknown", ""):
        national_number = str(parsed_number.national_number)
        circle = get_circle(national_number)
        if circle:
            location = circle

    # Timezone(s)
    tz_list = timezone.time_zones_for_number(parsed_number)
    tz_str = ", ".join(tz_list) if tz_list else "Unknown"

    return {
        "formatted_number": formatted,
        "country": "India",
        "country_code": "+91",
        "carrier": carrier_name,
        "location": location,
        "timezone": tz_str,
    }


# ──────────────────────────────────────────────
# Truecaller Name Lookup
# ──────────────────────────────────────────────
def _load_auth_token() -> str | None:
    """Load saved Truecaller auth token from disk."""
    if os.path.exists(AUTH_TOKEN_FILE):
        try:
            with open(AUTH_TOKEN_FILE, "r") as f:
                data = json.load(f)
                return data.get("token")
        except (json.JSONDecodeError, IOError):
            return None
    return None


def _save_auth_token(token: str):
    """Persist the Truecaller auth token to disk."""
    with open(AUTH_TOKEN_FILE, "w") as f:
        json.dump({"token": token}, f)


def is_truecaller_configured() -> bool:
    """Check whether a Truecaller auth token is saved."""
    return _load_auth_token() is not None


def get_caller_name(phone_number: str) -> str | None:
    """
    Search for the registered name via truecallerpy CLI.
    Returns the name string, or None if lookup fails.
    """
    token = _load_auth_token()
    if not token:
        return None

    # Check if truecallerpy is available
    if not shutil.which("truecallerpy"):
        return None

    try:
        result = subprocess.run(
            ["truecallerpy", "-s", phone_number, "--json"],
            capture_output=True,
            text=True,
            timeout=15,
            env={**os.environ, "TRUECALLER_AUTH_TOKEN": token},
        )

        if result.returncode == 0 and result.stdout.strip():
            data = json.loads(result.stdout)
            # truecallerpy returns data in various structures
            if isinstance(data, dict):
                # Try common response paths
                name = data.get("name", None)
                if name:
                    return name
                # Nested data path
                contact_data = data.get("data", [])
                if isinstance(contact_data, list) and len(contact_data) > 0:
                    return contact_data[0].get("name", None)
    except (subprocess.TimeoutExpired, json.JSONDecodeError, Exception):
        pass

    return None


# ──────────────────────────────────────────────
# Main Lookup Orchestrator
# ──────────────────────────────────────────────
def lookup(number_str: str) -> dict:
    """
    Full lookup pipeline:
      1. Validate the number
      2. Extract phone info (carrier, location, country)
      3. Attempt Truecaller name lookup

    Returns a dict with all available information.
    Raises ValueError for invalid numbers.
    """
    parsed = validate_indian_number(number_str)
    info = get_phone_info(parsed)

    # Attempt name lookup
    international = phonenumbers.format_number(
        parsed, phonenumbers.PhoneNumberFormat.E164
    )
    name = get_caller_name(international)
    info["registered_name"] = name if name else "N/A (Truecaller auth not configured)"

    return info
