import frappe
from consent_management.consent_management.api.auth import auth_required

from compliance_360.schemas.format_response import api_response_formatter
from compliance_360.schemas.license_record import LicenseStatusEnum
from compliance_360.schemas.metrics import CardMetrics, DashboardLicenseMetrics, LicenseMetrics
from compliance_360.utils.apply_encryption import PIIEncryptionDecryption
from compliance_360.utils.common import parse_param
from compliance_360.utils.licenses import RecordLicenseType, get_data, get_metrics_data
from compliance_360.utils.licenses import get_data_response as get_data_response
from compliance_360.utils.metrics import compute_license_metrics


@frappe.whitelist()
@auth_required()
def fetch_metrics(**kwargs):
	kwargs.pop("cmd", None)

	license_type = parse_param(kwargs.get("license_type", "all"), preserve_case=False)
	# period = kwargs.get("period", "monthly")
	debug_mode = int(kwargs.get("debug_mode"))
	agent = frappe.request.headers.get("X-HIE-AGENT")

	# Validate license_type parameter
	if license_type not in [RecordLicenseType.PROFESSIONAL.value, RecordLicenseType.FACILITY.value, "all"]:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = "Invalid license_type. Must be 'professional', 'facility', or 'all'."
		return

	# Determine period in days
	# if period and period.lower() == "weekly":
	# 	period_days = 7
	# else:
	# 	period_days = 30

	try:
		response_data = {}
		_build_filters = {}
		if not license_type == "all":
			if license_type == RecordLicenseType.FACILITY.value:
				license_grouping = RecordLicenseType.FACILITY_CATEGORY.value
				_build_filters["facility_record_id"] = ["!=", None]
			elif license_type == RecordLicenseType.PROFESSIONAL.value:
				license_grouping = RecordLicenseType.PROFESSIONAL_CATEGORY.value
				_build_filters["professional_record_id"] = ["!=", None]

			_build_filters["license_grouping"] = license_grouping
		# Get professional metrics if requested
		(
			total_licenses,
			approved_licenses,
			denied_licenses,
			expired_licenses,
			in_review_licenses,
			suspended_licenses,
		) = get_metrics_data(_build_filters)

		metrics = LicenseMetrics(
			total_licenses=CardMetrics(**total_licenses),
			approved_licenses=CardMetrics(**approved_licenses),
			denied_licenses=CardMetrics(**denied_licenses),
			expired_licenses=CardMetrics(**expired_licenses),
			in_review_licenses=CardMetrics(**in_review_licenses),
			suspended_licenses=CardMetrics(**suspended_licenses),
		)
		response_data["license_metrics"] = metrics.model_dump()

		# Return response with optional encryption
		if debug_mode:
			return api_response_formatter(success=True, data=response_data, status_code=200)

		# Require agent header for encryption
		if not agent:
			frappe.local.response["http_status_code"] = 401
			frappe.local.response["error"] = "Failed to authorize the request."
			return

		encrypted_response = PIIEncryptionDecryption(payload=response_data, agent=agent).encrypt_payload()

		return api_response_formatter(success=True, data=encrypted_response, status_code=200)

	except Exception as e:
		frappe.log_error("Dashboard license metrics error", str(e))
		frappe.local.response["http_status_code"] = 500
		frappe.local.response["error"] = "Unexpected error occurred. Please try again!"
		return
