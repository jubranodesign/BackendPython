import logging
import requests

API_URL = "https://clinicaltrials.gov/api/v2/studies"
logger = logging.getLogger(__name__)


def fetch_studies(page_size: int = 5) -> list[dict]:
    if not isinstance(page_size, int) or page_size <= 0:
        raise ValueError("page_size must be a positive integer greater than 0.")

    params = {"pageSize": page_size, "format": "json"}

    try:
        response = requests.get(API_URL, params=params, timeout=10)
        response.raise_for_status()
        return response.json().get("studies", [])

    except requests.exceptions.Timeout:
        logger.error("Timeout exceeded while fetching studies from API (timeout=10s).")
        return []
        
    except requests.exceptions.HTTPError as http_err:
        # 🎯 התיקון המושלם: שולפים את הסטטוס מתוך אובייקט השגיאה בבטחה!
        status_code = http_err.response.status_code if http_err.response is not None else "Unknown"
        logger.error(f"HTTP error occurred: {http_err} - Status: {status_code}")
        return []
        
    except requests.exceptions.RequestException as req_err:
        logger.error(f"Network error occurred while contacting API: {req_err}")
        return []