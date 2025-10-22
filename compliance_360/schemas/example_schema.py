import json
from werkzeug.wrappers import Response
from pydantic import BaseModel, Field, computed_field, types
import frappe


class ExampleSucessResponse(BaseModel):
	status_code: int = Field(...)
	message: str = Field(...)

	def _to_dict(self):
		return self.model_dump()
	
def api_response(data, status: int = 200):
    return Response(
        json.dumps(data, default=str),
        content_type="application/json",
        status=status
    )