from __future__ import annotations

from pydantic import BaseModel


class Administration(BaseModel):
    code: str
    name: str
    type: str = ""
    region: str = ""
    city: str = ""
    cap: str = ""
    province: str = ""
    address: str = ""
    email: str = ""
    pec: str = ""
    website: str = ""
    transparency_url: str = ""
    cf: str = ""
    last_update: str = ""
