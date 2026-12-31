"""Detect eligible customers from the local dummy CSV file."""

import csv
from calendar import monthrange
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Dict, List, Optional


FREQUENT_DASHBOARD_VISITS_THRESHOLD = 4

PRODUCT_USAGE_CATEGORY = "Product usage and activity"
MILESTONE_CATEGORY = "Milestone achievers"
SUBSCRIPTION_CATEGORY = "Subscription lifecycle"
SUPPORT_CATEGORY = "Positive customer support experience"


@dataclass
class EligibleCustomer:
    customer_id: str
    first_name: str
    plugin_name: str
    triggers: Dict[str, List[str]]

def _read_boolean(customer: Dict[str, str], field_name: str) -> bool:
    value = customer.get(field_name, "")
    if value not in ("true", "false"):
        customer_id = customer.get("customer_id", "unknown")
        raise ValueError(
            f"{field_name} for customer {customer_id} must be 'true' or 'false'"
        )
    return value == "true"


def _read_count(customer: Dict[str, str], field_name: str) -> int:
    value = customer.get(field_name, "")
    try:
        count = int(value)
    except (TypeError, ValueError) as error:
        customer_id = customer.get("customer_id", "unknown")
        raise ValueError(
            f"{field_name} for customer {customer_id} must be a whole number"
        ) from error

    if count < 0:
        customer_id = customer.get("customer_id", "unknown")
        raise ValueError(f"{field_name} for customer {customer_id} cannot be negative")
    return count


def _read_install_date(customer: Dict[str, str]) -> Optional[date]:
    value = customer.get("install_date", "")
    if not value:
        return None

    try:
        install_date = date.fromisoformat(value)
    except (TypeError, ValueError) as error:
        customer_id = customer.get("customer_id", "unknown")
        raise ValueError(
            f"install_date for customer {customer_id} must use YYYY-MM-DD format"
        ) from error

    if install_date.isoformat() != value:
        customer_id = customer.get("customer_id", "unknown")
        raise ValueError(
            f"install_date for customer {customer_id} must use YYYY-MM-DD format"
        )
    return install_date


def _one_calendar_month_before(day: date) -> date:
    if day.month == 1:
        year = day.year - 1
        month = 12
    else:
        year = day.year
        month = day.month - 1

    last_day_of_month = monthrange(year, month)[1]
    day_of_month = min(day.day, last_day_of_month)
    return date(year, month, day_of_month)


def detect_customer_eligibility(
    customer: Dict[str, str], evaluation_date: Optional[date] = None
) -> Optional[EligibleCustomer]:
    """Return all matching triggers, or None for reviewed/ineligible customers."""
    if _read_boolean(customer, "review_submitted"):
        return None

    if evaluation_date is None:
        evaluation_date = date.today()

    triggers: Dict[str, List[str]] = {}

    def add_trigger(category: str, trigger: str) -> None:
        if category not in triggers:
            triggers[category] = []
        triggers[category].append(trigger)

    plugin_installed = _read_boolean(customer, "plugin_installed")
    install_date = _read_install_date(customer)
    if plugin_installed:
        add_trigger(PRODUCT_USAGE_CATEGORY, "Successfully installed the plugin")
        if install_date is not None and install_date <= _one_calendar_month_before(
            evaluation_date
        ):
            add_trigger(
                PRODUCT_USAGE_CATEGORY, "Used the plugin for at least one month"
            )

    dashboard_visits = _read_count(customer, "dashboard_visits_30d")
    if dashboard_visits >= FREQUENT_DASHBOARD_VISITS_THRESHOLD:
        add_trigger(PRODUCT_USAGE_CATEGORY, "Frequently visit the dashboard")

    tracked_conversions = _read_count(customer, "tracked_conversions")
    if tracked_conversions >= 100:
        add_trigger(MILESTONE_CATEGORY, "Achieved at least 100 tracked conversions")

    subscription_renewed = _read_boolean(customer, "subscription_renewed")
    upgraded_to_paid = _read_boolean(customer, "upgraded_to_paid")
    if subscription_renewed or upgraded_to_paid:
        add_trigger(SUBSCRIPTION_CATEGORY, "Subscription renewal or upgrade")

    if _read_boolean(customer, "returned_after_cancellation"):
        add_trigger(
            SUBSCRIPTION_CATEGORY,
            "Returned to Conversios after cancelling their subscription",
        )

    if _read_boolean(customer, "support_ticket_resolved"):
        add_trigger(SUPPORT_CATEGORY, "Successfully resolved support ticket")

    if _read_boolean(customer, "feature_request_released"):
        add_trigger(
            SUPPORT_CATEGORY, "Requested feature was developed and released"
        )

    if _read_boolean(customer, "plugin_issue_fixed"):
        add_trigger(
            SUPPORT_CATEGORY,
            "Reported plugin conflict or glitch was successfully fixed",
        )

    if not triggers:
        return None

    customer_id = customer.get("customer_id", "")
    if not customer_id:
        raise ValueError("customer_id is required for an eligible customer")

    return EligibleCustomer(
        customer_id=customer_id,
        first_name=customer.get("first_name", ""),
        plugin_name=customer.get("plugin_name", ""),
        triggers=triggers,
    )


def load_customers(csv_path: Optional[Path] = None) -> List[Dict[str, str]]:
    """Load customer rows from the project's dummy CSV file."""
    if csv_path is None:
        csv_path = Path(__file__).resolve().parent.parent / "data" / "customers.csv"

    with csv_path.open("r", newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        if reader.fieldnames is None:
            raise ValueError(f"{csv_path} does not contain a CSV header")
        return list(reader)


def find_eligible_customers(
    customers: List[Dict[str, str]], evaluation_date: Optional[date] = None
) -> List[EligibleCustomer]:
    eligible_customers = []
    for customer in customers:
        result = detect_customer_eligibility(customer, evaluation_date)
        if result is not None:
            eligible_customers.append(result)
    return eligible_customers


def main() -> None:
    eligible_customers = find_eligible_customers(load_customers())
    if not eligible_customers:
        print("No eligible customers found.")
        return

    for customer in eligible_customers:
        print(f"{customer.customer_id} - {customer.first_name} ({customer.plugin_name})")
        for category, trigger_names in customer.triggers.items():
            print(f"  {category}:")
            for trigger_name in trigger_names:
                print(f"    - {trigger_name}")


if __name__ == "__main__":
    main()
