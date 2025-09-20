from pydantic import BaseModel, Field, computed_field

class ExampleSucessResponse(BaseModel):
    status_code:int = Field(...)
    message:str = Field(...)

    def _to_dict(self):
        return self.model_dump()