from typing import List
from pydantic import BaseModel


class ErrorResponseModel(BaseModel):
    """Standard error response returned by all endpoints."""
    Errors: List[str]
