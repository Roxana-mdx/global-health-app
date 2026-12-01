"""Data transfer objects: exactly what crosses the network.

They are part of the presentation layer and are built from the types of the
service layer. Clients depend on these field names, not on the domain types.
"""
from pydantic import BaseModel

from app.domain import IndicatorInfo, Option


class CountryResponse(BaseModel):
    iso3: str
    name: str

    @classmethod
    def from_option(cls, option: Option) -> "CountryResponse":
        return cls(iso3=option.value, name=option.label)


class IndicatorResponse(BaseModel):
    code: str
    name: str

    @classmethod
    def from_info(cls, info: IndicatorInfo) -> "IndicatorResponse":
        return cls(code=info.code, name=info.name)
