import json
from werkzeug.wrappers import Response
from pydantic import BaseModel, Field, computed_field, types
from datetime import date as Date
import frappe
import math


class ExampleSucessResponse(BaseModel):
	status_code: int = Field(...)
	message: str = Field(...)

	def _to_dict(self):
		return self.model_dump()


def api_response(success=False, data=None, message=None, status_code=200, pagination=None):
	"""
	Standardize API responses across the application

	Args:
	    success (bool): Whether the operation was successful
	    data (Any): Data to return on success
	    message (str): Error message or success message
	    status_code (int): HTTP status code
	    pagination (int): HTTP status code

	Returns:
	    None: Sets frappe.local.response with standardized format
	"""
	frappe.local.response.http_status_code = status_code

	response_data = {"status": "success" if success else "error"}

	# For success responses, include data
	if success and data is not None:
		response_data["data"] = data

	# For error responses, include message
	if not success and message is not None:
		response_data["message"] = message

	# For success responses with a message
	if success and message is not None:
		response_data["message"] = message

	if pagination:
		response_data["pagination"] = {
			"current_page": pagination["current_page"],
			"per_page": pagination["per_page"],
			"total_count": pagination["total_count"],
			"total_pages": math.ceil(pagination["total_count"] / int(pagination["per_page"])) or 1,
		}

	# Remove _debug_messages key in response
	response_data.pop("_debug_messages", None)

	frappe.local.response.update(response_data)


class ComplianceIssue(BaseModel):
	date: Date = Field(...)
	facility_name: str = Field(...)
	issue_status: str = Field(...)
	issue_description: str = Field(...)
	resolution_note: str = Field(...)
