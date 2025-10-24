import frappe
import json

from compliance_360.schemas.license_record import ProfessionalRecord, HealthFacilityRecord, LicenseOwner
from compliance_360.utils.licenses import RecordLicenseType
from compliance_360.utils.common import parse_param
from compliance_360.api.license_management.facility_license import fetch_health_facility_licenses
from compliance_360.api.license_management.professional_license import fetch_health_professional_licenses


@frappe.whitelist()
def fetch_licenses(**kwargs):
	if kwargs and isinstance(kwargs, str):
		kwargs = json.loads(kwargs)

	license_type = parse_param(kwargs.get("type"), RecordLicenseType.FACILITY.value) # default to type is facility

	if license_type == RecordLicenseType.FACILITY.value:
		hie_facility_id = parse_param(kwargs.get("facility_id"))
		facility_name = parse_param(kwargs.get("facility_name"))
		license_id = parse_param(kwargs.get("id"))
		license_status = parse_param(kwargs.get("status"))
		minimize = parse_param(kwargs.get("minimize"), False)

		debug_mode = parse_param(kwargs.get("debug_mode"), False)
		page = parse_param(kwargs.get("page"), 1)
		page_size = parse_param(kwargs.get("page_size"), 5)

		return fetch_health_facility_licenses(
			facility_id=hie_facility_id,
			facility_name=facility_name,
			id=license_id,
			page=page,
			page_size=page_size,
			debug_mode=debug_mode,
			license_id=license_id,
			status=license_status,
			minimize=minimize
		)
	elif license_type == RecordLicenseType.PROFESSIONAL.value:
		license_no = parse_param(kwargs.get("license_no"))
		identification_no = parse_param(kwargs.get("identification_no"))
		identification_type = parse_param(kwargs.get("identification_type"))
		first_name = parse_param(kwargs.get("first_name"))
		middle_name = parse_param(kwargs.get("middle_name"))
		last_name = parse_param(kwargs.get("last_name"))
		license_status = parse_param(kwargs.get("status"))

		minimize = parse_param(kwargs.get("minimize"), False)
		debug_mode = parse_param(kwargs.get("debug_mode"), False)
		page = parse_param(kwargs.get("page"), 1)
		page_size = parse_param(kwargs.get("page_size"), 5)

		return fetch_health_professional_licenses(
			license_no=license_no,
			identification_no=identification_no,
			identification_type=identification_type,
			first_name=first_name,
			middle_name=middle_name,
			last_name=last_name,
			status=license_status,
			minimize=minimize,
			debug_mode=debug_mode,
			page=page,
			page_size=page_size
		)
	else:
		frappe.local.response["http_status_code"] = 400
		frappe.local.response["error"] = f"Invalid 'license_type' parameter. Allowed: '{RecordLicenseType.FACILITY.value}', '{RecordLicenseType.PROFESSIONAL.value}'"
		return

@frappe.whitelist()
def create_license(**kwargs):
    payload = kwargs

    if isinstance(payload, str):
        payload = json.loads(payload)

    owner_key = (payload.get("owner") or "").lower().strip()
    licensing_body = payload.get("licensing_body", "")
    license_start = payload.get("license_start", "")
    license_end = payload.get("license_end", "")
    license_cost = payload.get("license_cost", 0.0)
    license_status = payload.get("license_status", "")
    comments = payload.get("comments", "")
    category_of_practice = payload.get("category_of_practice", "")
    license_type = payload.get("license_type", "")
    payment_status = payload.get("payment_status", "")
    professional_record_id = payload.get("professional_id", "")
    facility_record_id = payload.get("facility_id", "")
    license_reference = payload.get("license_reference")

    if not owner_key:
        frappe.local.response["http_status_code"] = 400
        frappe.local.response["error"] = "Missing 'owner' parameter."
        return

    OWNER_ALIAS_MAP = {
            "facility": LicenseOwner.FACILITY.value,
            "professional": LicenseOwner.PROFESSIONAL.value,
        }
    mapped_owner = OWNER_ALIAS_MAP.get(owner_key)

    if not mapped_owner:
        frappe.local.response["http_status_code"] = 400
        frappe.local.response["error"] = "Invalid license owner key."
        return

    args = None
    if owner_key == "facility":
        if not frappe.db.exists("Facility Record", facility_record_id):
            frappe.local.response["error"] = "Health facility record does not exist."
            frappe.local.response["http_status_code"] = 400
            return
        args = dict(
            license_grouping = mapped_owner,
            licensing_body = licensing_body,
            license_start = license_start,
            license_end = license_end,
            license_cost = license_cost,
            license_status = license_status,
            payment_status = payment_status,
            comments = comments,
            facility_record_id = facility_record_id,
            license_reference = license_reference
        )
        args = HealthFacilityRecord(**args).model_dump()
    if owner_key == "professional":
        # Validate professional exists
        # professional_record = frappe.get_list(
        #     "Professional Record",
        #     filters={"name": professional_record_id},
        #     pluck = "name",
        #     limit=1
        # )

        if not frappe.db.exists("Professional Record", professional_record_id):
            frappe.local.response["error"] = "Health professional record does not exist."
            frappe.local.response["http_status_code"] = 400
            return

        args = dict(
            license_grouping = mapped_owner,
            licensing_body = licensing_body,
            license_start = license_start,
            license_end = license_end,
            license_cost = license_cost,
            license_status = license_status,
            comments = comments,
            category_of_practice = category_of_practice,
            license_type = license_type,
            payment_status = payment_status,
            professional_record_id = professional_record_id,
            license_reference = license_reference
        )
        args = ProfessionalRecord(**args).model_dump()

    doc = frappe.get_doc({"doctype": "License Records", **args})
    doc.save()
    frappe.db.commit()

    # Step 2: Update corresponding parent (Facility License or Professional License)
    if owner_key == "facility" and facility_record_id:
        update_facility_licenses(facility_record_id, doc.name)
    elif owner_key == "professional" and professional_record_id:
        update_professional_licenses(professional_record_id, doc.name)

    return "License created and linked to {owner}.".format(owner = mapped_owner)

def update_facility_licenses(facility_record_id, license_name):
    facility_doc = frappe.get_doc("Facility Record", facility_record_id)

    facility_doc.append("facility_licenses", {
        "license_reference": license_name,
        "license_status": frappe.get_doc("License Records", license_name).license_status
    })

    facility_doc.save()
    frappe.db.commit()


def update_professional_licenses(professional_record_id, license_name):
    professional_doc = frappe.get_doc("Professional Record", professional_record_id)

    professional_doc.append("licenses", {
        "license_reference": license_name,
        "license_status": frappe.get_doc("License Records", license_name).license_status
    })

    professional_doc.save()
    frappe.db.commit()
