from typing import Optional

from pydantic import BaseModel


class LambdaOutput(BaseModel):
    image_url: Optional[str] = None

class LambdaResponse(BaseModel):
    status: str
    output: Optional[LambdaOutput]

