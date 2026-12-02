from pydantic import BaseModel


class SuccessResponse(BaseModel):
    code: int = 0
    message: str = "success"
    data: object
