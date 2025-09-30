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
from compliance_360.schemas.example_schema import ExampleSucessResponse, api_response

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
    return api_response(data=reg_bodies, status=200)

@frappe.whitelist()
def registered_employees():
    employees = frappe.get_all("Employee", fields = ["*"])
    return api_response(data=employees, status=200)

@frappe.whitelist()
def regulator_configurations():
    doc = frappe.get_doc("Regulator Configuration Settings")
    # types = doc.as_dict().get("facility_types")
    # all_types = []
    # for t in types:
    #     all_types.append(
    #         dict(facilty_type = t.get("facility_type"))
    #     )
    return api_response(data=doc.as_dict(), status=200)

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
        return api_response(data={"error": "Facility Type ID not found"}, status=400)

    parent.save()
    frappe.db.commit()
    return api_response(data={"id": id, "registration_fee": registration_fee, "message": "Update successful"}, status=200)



