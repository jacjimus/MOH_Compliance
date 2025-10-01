import json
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
