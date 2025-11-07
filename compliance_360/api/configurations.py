import frappe

@frappe.whitelist()
def get_license_status_options():
    default_options = [
        "In Review",
        "Approved",
        "Denied",
        "Under Review for Renewal",
        "Request for Further Information",
        "Expired"
    ]
    try:
        config = frappe.get_doc("Regulator Configuration Settings")
        options = [row.license_status_name for row in config.license_status]
        return options or default_options
    except Exception:
        return default_options

@frappe.whitelist()
def get_license_types():
    try:
        config = frappe.get_doc("Regulator Configuration Settings")
        options = [row.license_name for row in config.license_types]
        return options
    except Exception:
        return []
@frappe.whitelist()
def get_category_of_practices():
    try:
        config = frappe.get_doc("Regulator Configuration Settings")
        options = [row.category_name for row in config.category_of_practices]
        return options
    except Exception:
        return []

@frappe.whitelist()
def get_payment_status():
    try:
        config = frappe.get_doc("Regulator Configuration Settings")
        options = [row.status_name for row in config.payment_status]
        return options
    except Exception:
        return []

@frappe.whitelist()
def get_compliance_issue_status():
    try:
        config = frappe.get_doc("Regulator Configuration Settings")
        options = [row.issues_status for row in config.compliance_issue_status]
        return options
    except Exception:
        return []

@frappe.whitelist()
def get_facility_classifications():
    try:
        config = frappe.get_doc("Regulator Configuration Settings")
        options = [row.classification_name for row in config.facility_classifications]
        return options
    except Exception:
        return []

@frappe.whitelist()
def non_compliance_types():
    try:
        config = frappe.get_doc("Regulator Configuration Settings")
        options = [row.non_compliance_type for row in config.non_compliance_issue_types]
        return options
    except Exception:
        return []

def get_facility_categories():
    try:
        config = frappe.get_doc("Regulator Configuration Settings")
        options = [row.category_name for row in config.facility_categories]
        return options
    except Exception:
        return []

def get_notification_channels():
    try:
        config = frappe.get_doc("Regulator Configuration Settings")
        options = [row.channel for row in config.notification_channels]
        return options
    except Exception:
        return []

@frappe.whitelist()
def combine_configurations_status():
    return dict(
        license_status = get_license_status_options(),
        license_types = get_license_types(),
        compliance_issue_status = get_compliance_issue_status(),
        facility_classifications = get_facility_classifications(),
        category_of_practice = get_category_of_practices(),
        payment_status = get_payment_status(),
        non_compliance_type = non_compliance_types(),
        facility_categories = get_facility_categories(),
        notification_channels = get_notification_channels()
        )
