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