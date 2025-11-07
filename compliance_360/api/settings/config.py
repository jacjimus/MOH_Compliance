import frappe

from compliance_360.schemas.format_response import api_response_formatter
from compliance_360.schemas.configs import ConfigSettings, ComplianceIssueStatus, CategoryOfPractise, LicenseStatus, LicenseAction, NotificationChannel, NotificationType
from compliance_360.utils.apply_encryption import PIIEncryptionDecryption


@frappe.whitelist()
def fetch_non_compliance_actions(**kwargs):
    try:
        debug_mode = int(kwargs.get("debug_mode", 0))
        config = frappe.get_doc("Regulator Configuration Settings")
        agent = frappe.request.headers.get("X-HIE-AGENT")

        options = []
        for row in config.non_compliance_issue_types:
            item = ConfigSettings(
                id = row.get("name"),
                non_compliance_type = row.get("non_compliance_type"),
                associated_fee = float(row.get("associated_fee", "")))
            options.append(item.model_dump())
        if debug_mode:
            return api_response_formatter(
                success=True,
                data=options,
                status_code=200
            )
        if not agent:
            frappe.local.response["http_status_code"] = 401
            frappe.local.response["error"] = "Failed to authorize the request."
            return
        return PIIEncryptionDecryption(payload=options, agent=agent).encrypt_payload()
    except Exception:
        return api_response_formatter(
            success=False,
            message = "Unexpected error occurred. Please try again!",
            status_code=500
        )

@frappe.whitelist()
def fetch_compliance_issue_status(**kwargs):
    try:
        debug_mode = int(kwargs.get("debug_mode", 0))
        config = frappe.get_doc("Regulator Configuration Settings")
        agent = frappe.request.headers.get("X-HIE-AGENT")

        options = []
        for row in config.compliance_issue_status:
            item = ComplianceIssueStatus(
                id = row.get("name"),
                status = row.get("issues_status", ""))
            options.append(item.model_dump())
        if debug_mode:
            return api_response_formatter(
                success=True,
                data=options,
                status_code=200
            )
        if not agent:
            frappe.local.response["http_status_code"] = 401
            frappe.local.response["error"] = "Failed to authorize the request."
            return
        return PIIEncryptionDecryption(payload=options, agent=agent).encrypt_payload()
    except Exception:
        return api_response_formatter(
            success=False,
            message = "Unexpected error occurred. Please try again!",
            status_code=500
        )


@frappe.whitelist()
def fetch_professional_license_actions(**kwargs):
    try:
        debug_mode = int(kwargs.get("debug_mode", 0))
        config = frappe.get_doc("Regulator Configuration Settings")
        agent = frappe.request.headers.get("X-HIE-AGENT")
        return_to_function = int(kwargs.get("return_to_function", 0))

        options = []
        for row in config.professional_license_actions:
            item = LicenseAction(
                id = row.get("name"),
                action = row.get("action", ""))
            options.append(item)

        if return_to_function:
        	return options

        if debug_mode:
            return api_response_formatter(
                success=True,
                data=options,
                status_code=200
            )
        if not agent:
            frappe.local.response["http_status_code"] = 401
            frappe.local.response["error"] = "Failed to authorize the request."
            return
        return PIIEncryptionDecryption(payload=options, agent=agent).encrypt_payload()
    except Exception:
        return api_response_formatter(
            success=False,
            message = "Unexpected error occurred. Please try again!",
            status_code=500
        )

@frappe.whitelist()
def fetch_facility_license_actions(**kwargs):
    try:
        debug_mode = int(kwargs.get("debug_mode", 0))
        config = frappe.get_doc("Regulator Configuration Settings")
        agent = frappe.request.headers.get("X-HIE-AGENT")
        return_to_function = int(kwargs.get("return_to_function", 0))

        options = []
        for row in config.facility_license_actions:
            item = LicenseAction(
                id = row.get("name"),
                action = row.get("action", ""))
            options.append(item)

        if return_to_function:
        	return options

        if debug_mode:
            return api_response_formatter(
                success=True,
                data=options,
                status_code=200
            )
        if not agent:
            frappe.local.response["http_status_code"] = 401
            frappe.local.response["error"] = "Failed to authorize the request."
            return
        return PIIEncryptionDecryption(payload=options, agent=agent).encrypt_payload()
    except Exception:
        return api_response_formatter(
            success=False,
            message = "Unexpected error occurred. Please try again!",
            status_code=500
        )

@frappe.whitelist()
def fetch_notification_channels(**kwargs):
    try:
        debug_mode = int(kwargs.get("debug_mode", 0))
        config = frappe.get_doc("Regulator Configuration Settings")
        agent = frappe.request.headers.get("X-HIE-AGENT")
        return_to_function = int(kwargs.get("return_to_function", 0))

        options = []
        for row in config.notification_channels:
            item = NotificationChannel(
                id = row.get("name"),
                channel = row.get("channel", ""))
            options.append(item)

        if return_to_function:
        	return options

        if debug_mode:
            return api_response_formatter(
                success=True,
                data=options,
                status_code=200
            )
        if not agent:
            frappe.local.response["http_status_code"] = 401
            frappe.local.response["error"] = "Failed to authorize the request."
            return
        return PIIEncryptionDecryption(payload=options, agent=agent).encrypt_payload()
    except Exception:
        return api_response_formatter(
            success=False,
            message = "Unexpected error occurred. Please try again!",
            status_code=500
        )

@frappe.whitelist()
def fetch_notification_types(**kwargs):
    try:
        debug_mode = int(kwargs.get("debug_mode", 0))
        config = frappe.get_doc("Regulator Configuration Settings")
        agent = frappe.request.headers.get("X-HIE-AGENT")
        return_to_function = int(kwargs.get("return_to_function", 0))

        options = []
        for row in config.notification_types:
            item = NotificationType(
                id = row.get("name"),
                type = row.get("type", ""))
            options.append(item)

        if return_to_function:
        	return options

        if debug_mode:
            return api_response_formatter(
                success=True,
                data=options,
                status_code=200
            )
        if not agent:
            frappe.local.response["http_status_code"] = 401
            frappe.local.response["error"] = "Failed to authorize the request."
            return
        return PIIEncryptionDecryption(payload=options, agent=agent).encrypt_payload()
    except Exception:
        return api_response_formatter(
            success=False,
            message = "Unexpected error occurred. Please try again!",
            status_code=500
        )

@frappe.whitelist()
def fetch_practice_categories(**kwargs):
    try:
        debug_mode = int(kwargs.get("debug_mode", 0))
        config = frappe.get_doc("Regulator Configuration Settings")
        agent = frappe.request.headers.get("X-HIE-AGENT")

        options = []
        for row in config.category_of_practices:
            item = CategoryOfPractise(
                id = row.get("name"),
                category = row.get("category_name", ""))
            options.append(item.model_dump())
        if debug_mode:
            return api_response_formatter(
                success=True,
                data=options,
                status_code=200
            )
        if not agent:
            frappe.local.response["http_status_code"] = 401
            frappe.local.response["error"] = "Failed to authorize the request."
            return
        return PIIEncryptionDecryption(payload=options, agent=agent).encrypt_payload()
    except Exception:
        return api_response_formatter(
            success=False,
            message = "Unexpected error occurred. Please try again!",
            status_code=500
        )

@frappe.whitelist()
def fetch_license_status(**kwargs):
    try:
        debug_mode = int(kwargs.get("debug_mode", 0))
        config = frappe.get_doc("Regulator Configuration Settings")
        agent = frappe.request.headers.get("X-HIE-AGENT")

        options = []
        for row in config.license_status:
            item = LicenseStatus(
                id = row.get("name"),
                status = row.get("license_status_name", ""))
            options.append(item.model_dump())
        if debug_mode:
            return api_response_formatter(
                success=True,
                data=options,
                status_code=200
            )
        if not agent:
            frappe.local.response["http_status_code"] = 401
            frappe.local.response["error"] = "Failed to authorize the request."
            return
        return PIIEncryptionDecryption(payload=options, agent=agent).encrypt_payload()
    except Exception:
        return api_response_formatter(
            success=False,
            message = "Unexpected error occurred. Please try again!",
            status_code=500
        )
