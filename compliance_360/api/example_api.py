"""
This file contains an example Frappe API and how one can execute
it with postman or frappe bench execute

To Note:
1. All the APIs should be whitelisted - use @frappe.whitelist()
2. Let's avoid using SQL related queries
3. Let's avoid use of `ignore_permissions = True`. For RBAC management, roles/permissions are mandatory for any database query.
4. Recommend: Use of frappe ORM (- The chosen ORM should not bypass frappe RBAC)

Executing the below example:
a) with bench execute
bench execute compliance_360.api.example_api.test_compliance

b) with postman
METHOD: GET
{{base_url}}/api/method/compliance_360.api.example_api.test_compliance
"""

import frappe
from compliance_360.schemas.example_schema import ExampleSucessResponse, api_response as ar
from compliance_360.schemas.format_response import SuccessResponse, FailedResponse, api_response
from compliance_360.utils.apply_encryption import PIIEncryptionDecryption
from consent_management.consent_management.api.auth import auth_required

@frappe.whitelist()
def test_compliance():
    message = "The file contains an example test of frappe API."
    response = ExampleSucessResponse(
        status_code = 200,
        message = "{}".format(message)
    )
    frappe.local.response["http_status_code"] = 200
    return response._to_dict()

@frappe.whitelist()
def regulatory_bodies():
    reg_bodies = frappe.get_all("Company", fields = ["*"])
    return ar(data=reg_bodies, status=200)

@frappe.whitelist()
def registered_employees():
    employees = frappe.get_all("Employee", fields = ["*"])
    return ar(data=employees, status=200)

@frappe.whitelist()
def regulator_configurations():
    doc = frappe.get_doc("Regulator Configuration Settings")
    # types = doc.as_dict().get("facility_types")
    # all_types = []
    # for t in types:
    #     all_types.append(
    #         dict(facilty_type = t.get("facility_type"))
    #     )
    return doc.as_dict()

@frappe.whitelist()
def edit_facility_type(id: str, registration_fee: float):
    """
    Update facility type child table;
    - registration_fee
    """
    parent = frappe.get_doc("Regulator Configuration Settings")
    found = False
    for row in parent.facility_types:
        if row.name == id:
            row.registration_fee = registration_fee
            found = True
            break

    if not found:
        frappe.local.response["http_status_code"] = 400
        return ar(data={"error": "Facility Type ID not found"}, status=400)

    parent.save()
    frappe.db.commit()
    return ar(data={"id": id, "registration_fee": registration_fee, "message": "Update successful"}, status=200)

@frappe.whitelist()
def create_issue():
    user = frappe.session.user or "Administrator"
    roles = frappe.get_roles(user)

    try:
        if not user or "Licensing Administrator" not in roles:
            response = FailedResponse(
                error="Missing required parameters."
            )
            return api_response(data=response, status=400, success=False)

        response = SuccessResponse(
            data=dict(roles=roles),
            message="Success"
        )
        return api_response(data=response, status=200, success=True)

    except frappe.PermissionError:
        response = FailedResponse(
            error="Permission error."
        )
        return api_response(data=response, status=403, success=False)

    except Exception:
        response = FailedResponse(
            error="Unexpected error."
        )
        return api_response(data=response, status=500, success=False)

### Encryption
@frappe.whitelist()
def encrypt_response(**kwargs):
    agent = frappe.request.headers.get("X-HIE-AGENT")
    message = kwargs.get("payload")
    if not agent:
        return api_response(data = "Missing X-HIE-AGENT", status = 400, success = False)
    if not message:
        return api_response(data = "Missing required parameter.", status = 400, success = False)
    try:
        return PIIEncryptionDecryption(payload=message,agent=agent).encrypt_payload()
    except Exception:
        return api_response(data = "Unexpected error occurred. Please try again!", status = 500, success = False)

### Decryption
@frappe.whitelist()
def decrypt_response(**kwargs):
    agent = frappe.request.headers.get("X-HIE-AGENT")
    pii = kwargs.get("encrypted_pii")
    if not agent:
        return api_response(data = "Missing X-HIE-AGENT", status = 400, success = False)
    if not pii:
        return api_response(data = "Missing required parameter.", status = 400, success = False)
    try:
        return PIIEncryptionDecryption(payload=pii,agent=agent).decrypt_payload()
    except Exception as e:
        frappe.log_error("Failed to Decrypt", "Affected agent: {}. Error: {}".format(agent, str(e)))
        return api_response(data = "Unexpected error occurred. Please try again!", status = 500, success = False)

# Professional Records
@frappe.whitelist()
def prof_records():
    docs = frappe.get_all("Professional License", pluck="name")
    result = [frappe.get_doc("Professional License", d).as_dict() for d in docs]
    return result

# @frappe.whitelist()
def fetch_companies(user):
    default_company = frappe.db.get_value("User Permission", dict(allow = "Company", user = user), "for_value")
    return default_company