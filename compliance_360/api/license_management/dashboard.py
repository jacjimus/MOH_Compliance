import frappe
from compliance_360.schemas.metrics import (
    CardMetrics,
    LicenseMetrics,
    DashboardLicenseMetrics
)
from compliance_360.schemas.format_response import api_response_formatter
from compliance_360.utils.apply_encryption import PIIEncryptionDecryption
from compliance_360.utils.metrics import compute_license_metrics
from compliance_360.utils.common import parse_param
from compliance_360.utils.licenses import RecordLicenseType


@frappe.whitelist()
def fetch_metrics(**kwargs):
    """
    Get dashboard metrics for health professionals and/or facility licenses.

    Parameters:
        license_type: "professional", "facility", or "all" (default: "all")
                     - "professional": Only health professionals metrics
                     - "facility": Only health facilities metrics
                     - "all": Both health professionals and facilities metrics
        period: "weekly" (7 days) or "monthly" (30 days, default)
        debug_mode: 0/1 for encryption toggle

    Returns:
        DashboardLicenseMetrics with requested metrics
        - If license_type="professional": Only health_professionals field
        - If license_type="facility": Only health_facilities field
        - If license_type="all": Both fields
    """

    kwargs.pop("cmd", None)

    license_type = parse_param(kwargs.get("license_type", "all"), preserve_case=False)
    period = kwargs.get("period", "monthly")
    debug_mode = int(kwargs.get("debug_mode", 0))
    agent = frappe.request.headers.get("X-HIE-AGENT")

    # Validate license_type parameter
    if license_type not in [RecordLicenseType.PROFESSIONAL.value, RecordLicenseType.FACILITY.value, "all"]:
        frappe.local.response["http_status_code"] = 400
        frappe.local.response["error"] = "Invalid license_type. Must be 'professional', 'facility', or 'all'."
        return

    # Determine period in days
    if period and period.lower() == "weekly":
        period_days = 7
    else:
        period_days = 30

    try:
        response_data = {}

        # Get professional metrics if requested
        if license_type in [RecordLicenseType.PROFESSIONAL.value, "all"]:
            professional_metrics_dict = compute_license_metrics("professional", period_days)
            professional_metrics = LicenseMetrics(
                total_licenses=CardMetrics(**professional_metrics_dict["total_licenses"]),
                approved_licenses=CardMetrics(**professional_metrics_dict["approved_licenses"]),
                denied_licenses=CardMetrics(**professional_metrics_dict["denied_licenses"]),
                expired_licenses=CardMetrics(**professional_metrics_dict["expired_licenses"])
            )
            response_data["health_professionals"] = professional_metrics.model_dump()

        # Get facility metrics if requested
        if license_type in ["facility", "all"]:
            facility_metrics_dict = compute_license_metrics("facility", period_days)
            facility_metrics = LicenseMetrics(
                total_licenses=CardMetrics(**facility_metrics_dict["total_licenses"]),
                approved_licenses=CardMetrics(**facility_metrics_dict["approved_licenses"]),
                denied_licenses=CardMetrics(**facility_metrics_dict["denied_licenses"]),
                expired_licenses=CardMetrics(**facility_metrics_dict["expired_licenses"])
            )
            response_data["health_facilities"] = facility_metrics.model_dump()

        # Return response with optional encryption
        if debug_mode:
            return api_response_formatter(
                success=True,
                data=response_data,
                status_code=200
            )

        # Require agent header for encryption
        if not agent:
            frappe.local.response["http_status_code"] = 401
            frappe.local.response["error"] = "Failed to authorize the request."
            return

        encrypted_response = PIIEncryptionDecryption(
            payload=response_data,
            agent=agent
        ).encrypt_payload()

        return api_response_formatter(
            success=True,
            data=encrypted_response,
            status_code=200
        )

    except Exception as e:
        frappe.log_error("Dashboard license metrics error", str(e))
        frappe.local.response["http_status_code"] = 500
        frappe.local.response["error"] = "Unexpected error occurred. Please try again."
        return
