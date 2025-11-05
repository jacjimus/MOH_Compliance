import frappe
from compliance_360.schemas.metrics import (
	CardMetrics,
	LicenseMetrics,
 	ComplianceCardTrendMetrics,
	MainDashboardMetrics
)
from compliance_360.schemas.license_record import LicenseStatusEnum
from compliance_360.schemas.format_response import api_response_formatter
from compliance_360.utils.apply_encryption import PIIEncryptionDecryption
from compliance_360.utils.metrics import compute_license_metrics
from compliance_360.utils.common import parse_param
from compliance_360.utils.licenses import RecordLicenseType, get_data
from compliance_360.utils.licenses import get_data_response as get_data_response
from compliance_360.utils.licenses import get_main_dashboard_metrics_data

@frappe.whitelist()
def fetch_main_dashboard_metrics(**kwargs):
	kwargs.pop("cmd", None)
	debug_mode = int(kwargs.get("debug_mode", 0))
	agent = frappe.request.headers.get("X-HIE-AGENT")

	response_data = {}

	(new_registrations,
  	health_professionals,
   	licensed_applicants,
   	unlicensed_applicants,
    health_facilities,
    facility_licenses,
    professional_licenses,
    compliance_trend_chart) = get_main_dashboard_metrics_data()

	metrics = MainDashboardMetrics(
			new_registrations=CardMetrics(**new_registrations),
			health_professionals=CardMetrics(**health_professionals),
			licensed_applicants=CardMetrics(**licensed_applicants),
			unlicensed_applicants=CardMetrics(**unlicensed_applicants),
			health_facilities=CardMetrics(**health_facilities),
			facility_licenses=LicenseMetrics(**facility_licenses),
			professional_licenses=LicenseMetrics(**professional_licenses),
			compliance_trend_chart=ComplianceCardTrendMetrics(**compliance_trend_chart),
		)
	response_data["dashboard_metrics"] = metrics.model_dump()

	try:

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
		frappe.local.response["error"] = "Unexpected error occurred. Please try again!"
		return

	except Exception as e:
		frappe.log_error("Failed to fetch dashboard metrics", str(e))
		return api_response_formatter(data="Unexpected error occurred. Please try again!", status=500, success=False)
