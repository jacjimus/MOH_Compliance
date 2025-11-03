import frappe
from compliance_360.schemas.metrics import (
    CardMetrics,
    LicenseMetrics,
    DashboardLicenseMetrics
)
from compliance_360.schemas.license_record import LicenseStatusEnum
from compliance_360.schemas.format_response import api_response_formatter
from compliance_360.utils.apply_encryption import PIIEncryptionDecryption
from compliance_360.utils.metrics import compute_license_metrics
from compliance_360.utils.common import parse_param
from compliance_360.utils.licenses import RecordLicenseType, get_data
from compliance_360.utils.licenses import get_data_response as get_data_response


@frappe.whitelist()
def fetch_metrics(**kwargs):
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
        

        if license_type in [RecordLicenseType.PROFESSIONAL.value, "all"]:

            approved_professional_licenses_count = get_data_response(
                items=get_data(
                    filters=dict(license_status=LicenseStatusEnum.APPROVED.value),
                    record_type=RecordLicenseType.PROFESSIONAL.value
                ),
                record_type=RecordLicenseType.PROFESSIONAL.value
            )[1]
            denied_professional_licenses_count = get_data_response(
                items=get_data(
                    filters=dict(license_status=LicenseStatusEnum.DENIED.value),
                    record_type=RecordLicenseType.PROFESSIONAL.value
                ),
                record_type=RecordLicenseType.PROFESSIONAL.value
            )[1]
            expired_professional_licenses_count = get_data_response(
                items=get_data(filters=dict(license_status=LicenseStatusEnum.EXPIRED.value), record_type=RecordLicenseType.PROFESSIONAL.value),
                record_type=RecordLicenseType.PROFESSIONAL.value
            )[1]
            suspended_professional_licenses_count = get_data_response(
                items=get_data(filters=dict(license_status=LicenseStatusEnum.SUSPENDED.value), record_type=RecordLicenseType.PROFESSIONAL.value),
                record_type=RecordLicenseType.PROFESSIONAL.value
            )[1]
            all_professional_licenses_count = get_data_response(
                items=get_data(filters={}, record_type=RecordLicenseType.PROFESSIONAL.value),
                record_type=RecordLicenseType.PROFESSIONAL.value
            )[1]
            in_review_professional_licenses_count = get_data_response(
                items=get_data(filters=dict(license_status=LicenseStatusEnum.IN_REVIEW.value), record_type=RecordLicenseType.PROFESSIONAL.value),
                record_type=RecordLicenseType.PROFESSIONAL.value
            )[1]
            professional_metrics_dict = compute_license_metrics("professional", period_days, totals=dict(
                total_all=all_professional_licenses_count,
                total_approved=approved_professional_licenses_count,
                total_denied=denied_professional_licenses_count,
                total_in_review=in_review_professional_licenses_count,
                total_suspended=suspended_professional_licenses_count,
                total_expired=expired_professional_licenses_count
            ))
            # return professional_metrics_dict

            professional_metrics = LicenseMetrics(
                total_licenses=CardMetrics(**professional_metrics_dict["total_licenses"]),
                approved_licenses=CardMetrics(**professional_metrics_dict["approved_licenses"]),
                denied_licenses=CardMetrics(**professional_metrics_dict["denied_licenses"]),
                expired_licenses=CardMetrics(**professional_metrics_dict["expired_licenses"]),
                in_review_licenses=CardMetrics(**professional_metrics_dict["in_review_licenses"]),
                suspended_licenses=CardMetrics(**professional_metrics_dict["suspended_licenses"]),
            )
            response_data["health_professionals"] = professional_metrics.model_dump()

        # Get facility metrics if requested
        if license_type in [RecordLicenseType.FACILITY.value, "all"]:
            approved_facility_licenses_count = get_data_response(
                items=get_data(
                    filters=dict(license_status=LicenseStatusEnum.APPROVED.value),
                    record_type=RecordLicenseType.FACILITY.value
                ),
                record_type=RecordLicenseType.FACILITY.value
            )[1]
            denied_facility_licenses_count = get_data_response(
                items=get_data(
                    filters=dict(license_status=LicenseStatusEnum.DENIED.value),
                    record_type=RecordLicenseType.FACILITY.value
                ),
                record_type=RecordLicenseType.FACILITY.value
            )[1]
            expired_facility_licenses_count = get_data_response(
                items=get_data(filters=dict(license_status=LicenseStatusEnum.EXPIRED.value), record_type=RecordLicenseType.FACILITY.value),
                record_type=RecordLicenseType.FACILITY.value
            )[1]
            suspended_facility_licenses_count = get_data_response(
                items=get_data(filters=dict(license_status=LicenseStatusEnum.SUSPENDED.value), record_type=RecordLicenseType.FACILITY.value),
                record_type=RecordLicenseType.FACILITY.value
            )[1]
            in_review_facility_licenses_count = get_data_response(
                items=get_data(filters=dict(license_status=LicenseStatusEnum.IN_REVIEW.value), record_type=RecordLicenseType.FACILITY.value),
                record_type=RecordLicenseType.FACILITY.value
            )[1]
            all_facility_licenses_count = get_data_response(
                items=get_data(filters={}, record_type=RecordLicenseType.FACILITY.value),
                record_type=RecordLicenseType.FACILITY.value
            )[1]

            facility_metrics_dict = compute_license_metrics("facility", period_days, totals=dict(
                total_all=all_facility_licenses_count,
                total_approved=approved_facility_licenses_count,
                total_denied=denied_facility_licenses_count,
                total_expired=expired_facility_licenses_count,
                total_in_review=in_review_facility_licenses_count,
                total_suspended=suspended_facility_licenses_count
            ))
            
            facility_metrics = LicenseMetrics(
                total_licenses=CardMetrics(**facility_metrics_dict["total_licenses"]),
                approved_licenses=CardMetrics(**facility_metrics_dict["approved_licenses"]),
                denied_licenses=CardMetrics(**facility_metrics_dict["denied_licenses"]),
                expired_licenses=CardMetrics(**facility_metrics_dict["expired_licenses"]),
                in_review_licenses=CardMetrics(**facility_metrics_dict["in_review_licenses"]),
                suspended_licenses=CardMetrics(**facility_metrics_dict["suspended_licenses"])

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
