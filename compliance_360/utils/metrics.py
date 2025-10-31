import frappe
from frappe.utils import now_datetime, add_days
from datetime import datetime
from typing import Tuple, Dict, Any
from .licenses import RecordLicenseType


def compute_trend(current: int, previous: int) -> Tuple[str, float]:

    if previous == 0:
        return "neutral", 0.0

    change = ((current - previous) / previous) * 100
    direction = "positive" if change > 0 else "negative" if change < 0 else "neutral"
    return direction, round(change, 1)


def get_license_count(
    record_type: str,
    license_status: str = None,
    start_date: datetime = None,
    end_date: datetime = None,
    is_expired: bool = False
) -> int:
    """
    Get count of licenses based on filters.

    Args:
        record_type: "professional" or "facility"
        license_status: License status filter (e.g., "Approved", "Denied")
        start_date: Filter licenses created after this date
        end_date: Filter licenses created before this date
        is_expired: If True, filter by expired licenses (license_end_date < today)

    Returns:
        Count of matching licenses
    """
    filters = {}

    # Filter by record type
    if record_type == RecordLicenseType.PROFESSIONAL.value:
        filters["professional_record_id"] = ["is", "set"]
    elif record_type == RecordLicenseType.FACILITY.value:
        filters["facility_record_id"] = ["is", "set"]
    else:
        raise ValueError(f"Invalid record_type: {record_type}")

    # Filter by license status
    if license_status:
        filters["license_status"] = license_status

    # Filter by creation date range
    if start_date and end_date:
        filters["creation"] = [">=", start_date]
        filters["creation"] = ["<=", end_date]
    elif start_date:
        filters["creation"] = [">=", start_date]
    elif end_date:
        filters["creation"] = ["<=", end_date]

    # Filter by expiration
    if is_expired:
        today = now_datetime().date()
        filters["license_end_date"] = ["<", today]

    try:
        licenses = frappe.get_list("License Records", filters=filters)
        return len(licenses) if licenses else 0
    except Exception as e:
        frappe.log_error(f"Error getting license count: {str(e)}")
        return 0


def compute_license_metrics(record_type: str, period_days: int = 30) -> Dict[str, Any]:
    """
    Compute all license metrics for a given record type.

    Args:
        record_type: "professional" or "facility"
        period_days: Number of days for current period (default 30)

    Returns:
        Dictionary with metrics for total, approved, denied, and expired licenses
    """
    now = now_datetime()
    current_start = add_days(now, -period_days)
    previous_start = add_days(current_start, -period_days)

    metrics = {}

    # Total Licenses
    total_current = get_license_count(record_type, start_date=current_start, end_date=now)
    total_previous = get_license_count(record_type, start_date=previous_start, end_date=current_start)
    total_all = get_license_count(record_type)

    total_direction, total_change = compute_trend(total_current, total_previous)
    metrics["total_licenses"] = {
        "total": total_all,
        "trend_direction": total_direction,
        "trend_value": total_change
    }

    # Approved Licenses
    approved_current = get_license_count(
        record_type,
        license_status="Approved",
        start_date=current_start,
        end_date=now
    )
    approved_previous = get_license_count(
        record_type,
        license_status="Approved",
        start_date=previous_start,
        end_date=current_start
    )
    approved_all = get_license_count(record_type, license_status="Approved")

    approved_direction, approved_change = compute_trend(approved_current, approved_previous)
    metrics["approved_licenses"] = {
        "total": approved_all,
        "trend_direction": approved_direction,
        "trend_value": approved_change
    }

    # Denied Licenses
    denied_current = get_license_count(
        record_type,
        license_status="Denied",
        start_date=current_start,
        end_date=now
    )
    denied_previous = get_license_count(
        record_type,
        license_status="Denied",
        start_date=previous_start,
        end_date=current_start
    )
    denied_all = get_license_count(record_type, license_status="Denied")

    denied_direction, denied_change = compute_trend(denied_current, denied_previous)
    metrics["denied_licenses"] = {
        "total": denied_all,
        "trend_direction": denied_direction,
        "trend_value": denied_change
    }

    # Expired Licenses
    expired_current = get_license_count(
        record_type,
        is_expired=True,
        start_date=current_start,
        end_date=now
    )
    expired_previous = get_license_count(
        record_type,
        is_expired=True,
        start_date=previous_start,
        end_date=current_start
    )
    expired_all = get_license_count(record_type, is_expired=True)

    expired_direction, expired_change = compute_trend(expired_current, expired_previous)
    metrics["expired_licenses"] = {
        "total": expired_all,
        "trend_direction": expired_direction,
        "trend_value": expired_change
    }

    return metrics
