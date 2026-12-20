import os

from dotenv import load_dotenv
from datetime import date, timedelta

load_dotenv()


class Config:
    URL = os.getenv("BASE_URL", "http://localhost:8000")


def defect_enabled(name):
    return os.getenv(f"BUG_{name}", "").strip().lower() in ("1", "true", "yes", "on")


class SeededDefect(Exception):
    """The response is exactly what a switched-on seeded defect answers."""


def check_seeded_defect(name, response, status, message):
    """Raise SeededDefect if the defect is on and the response is its known answer."""
    if defect_enabled(name) and response.status_code == status and message in response.text:
        raise SeededDefect(f"BUG_{name}: {status} {message}")


class OrderData:
    @staticmethod
    def get_order_data():
        return {
            "firstName": "Max",
            "lastName": "Payne",
            "address": "123 Main St",
            "station": 1,
            "phone": "+7234567890",
            "rentTime": 5,
            "deliveryDate": (date.today() + timedelta(days=7)).isoformat(),
            "comment": "Leave at the front door",
        }
