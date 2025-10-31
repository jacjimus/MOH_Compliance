import frappe

from typing import List, Optional
from compliance_360.utils.licenses import get_data_response, get_data
from compliance_360.utils.licenses import RecordLicenseType
from compliance_360.schemas.format_response import api_response_formatter
from compliance_360.utils.common import parse_param
from compliance_360.schemas.license_record import LicenseRecord


class ProfessionalLicense(LicenseRecord):
	identification_number: Optional[str]


@frappe.whitelist()
def get_professional_licenses(**kwargs):

	if isinstance(kwargs, str):
		kwargs = frappe.parse_json(kwargs)

	page = parse_param(kwargs.get("page"), 1)
	page_size = parse_param(kwargs.get("page_size"), 5)
	license_number = parse_param(kwargs.get("license_number"))
	identification_number = parse_param(kwargs.get("identification_number"))
	license_status = parse_param(kwargs.get("license_status"), preserve_case=False)
	is_archived = parse_param(kwargs.get("is_archived"), False)
	payment_status = parse_param(kwargs.get("payment_status"), False)
	professional_record_id = parse_param(kwargs.get("registration_number"))
	minimize = 0
	start = (page - 1) * page_size
	end = start + page_size
	filters = {}

	if license_number:
		filters["license_number"] = license_number
	if professional_record_id:
		filters["registration_number"] = professional_record_id
	if identification_number:
		filters["identification_number"] = identification_number
	if payment_status:
		filters["payment_status"] = payment_status
	if license_status:
		filters["license_status"] = license_status
	if is_archived:
		filters["is_archived"] = is_archived

	items = get_data(filters=filters, page_size=page_size, start=start, record_type=RecordLicenseType.PROFESSIONAL.value)
	professionals, total_count = get_data_response(items=items, record_type=RecordLicenseType.PROFESSIONAL.value, minimize=minimize)
	response = []


	for profession in professionals:
		licenses = profession.get("licenses", [])
		identification_number =  profession.get("identification_number", None)
		if licenses and isinstance(licenses, List) and len(licenses) > 0:
			for license in licenses:
				response.append(ProfessionalLicense(
					license_number=license.get("license_number", None),
					professional_record_id=license.get("professional_record_id", None),
					identification_number=identification_number,
					license_type=license.get("license_type", None),
					payment_status=license.get("payment_status", None),
					license_status=license.get("license_status", None),
					is_archived=bool(license.get("is_archived", False))
				))


	return api_response_formatter(
		success=True,
		data=response,
		status_code=200,
		pagination=dict(
			current_page=page,
			page_size=page_size,
			start=start,
			end=min(end, total_count),
			count=total_count,
		),
	)
