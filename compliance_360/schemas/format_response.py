import json
import math
import frappe
from typing import Union
from pydantic import BaseModel
from werkzeug.wrappers import Response

class SuccessResponse(BaseModel):
    data: Union[dict, list, str]
    message: str

    def _to_dict(self):
        return self.model_dump()

class FailedResponse(BaseModel):
    error: str
    
    def _to_dict(self):
        return self.model_dump()

def api_response(
        data: Union[SuccessResponse, FailedResponse, dict, str, list],
        status: int = 200,
        success: bool = True
    ):

    if isinstance(data, (SuccessResponse, FailedResponse)):
        payload = data._to_dict()
    else:
        if success:
            payload = SuccessResponse(data=data, message="Success")._to_dict()
        else:
            payload = FailedResponse(error=str(data))._to_dict()

    return Response(
        json.dumps(payload, default=str),
        content_type="application/json",
        status=status
    )


def api_response_formatter(success=False, data=None, message=None, status_code=200, pagination=None):
    frappe.local.response.http_status_code = status_code
    response_data = {"status": "success" if success else "error"}
    if success and data is not None:
        response_data["data"] = data
    if not success and message is not None:
        response_data["message"] = message
    if success and message is not None:
        response_data["message"] = message
    if pagination:
        response_data["pagination"] = {
			"current_page": pagination.get("current_page", 1),
			"page_size": pagination.get("page_size", 30),
			"start": pagination.get("start", 0),
			"end": pagination.get("end", 0),
			"count": pagination.get("count", 0),
		}
    response_data.pop("_debug_messages", None)
    frappe.local.response.update(response_data)

