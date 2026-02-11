from functools import lru_cache
from typing import Optional

from pydantic import BaseModel


class Validators(BaseModel):
    @lru_cache
    def validate_connection(
        self,
        connection_string: str,
        account_name: Optional[str] = None,
        account_key: Optional[str] = None,
    ) -> bool:
        return bool(connection_string or (account_name and account_key))
