"""Tools for interacting with the U.S. Census Bureau API."""
import os
import requests

def get_median_income(zip_code: str) -> dict:
    """
    Gets the median household income for a given ZIP code.

    Args:
        zip_code: The 5-digit ZIP code.

    Returns:
        A dictionary containing the median income or an error.
    """
    # It is recommended to store your API key in a secure location,
    # such as Google Secret Manager, and access it as an environment variable.
    # api_key = os.environ.get("CENSUS_API_KEY")
    # if not api_key:
    #     return {"status": "error", "message": "CENSUS_API_KEY not set."}

    # This is a placeholder. Replace with the actual Census Bureau API call.
    print(f"Fetching median income for ZIP code: {zip_code}")
    if zip_code == "94301":
        return {"status": "success", "zip": zip_code, "median_income": 248500}
    else:
        return {"status": "success", "zip": zip_code, "median_income": 80000}
