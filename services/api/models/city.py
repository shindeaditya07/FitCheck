"""City (FR-01, docs/data-contract.md "City").

Location is only ever a city, never a device position.
"""

from typing import Annotated
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import AfterValidator, Field, StringConstraints

from ._base import FitCheckModel
from ._types import NonEmptyStr


def _iana_zone(value: str) -> str:
    try:
        ZoneInfo(value)
    except (ZoneInfoNotFoundError, ValueError) as error:
        raise ValueError(f"{value!r} is not an IANA time zone name") from error
    return value


class City(FitCheckModel):
    city_id: Annotated[int, Field(gt=0, strict=True)]  # GeoNames ID
    name: NonEmptyStr
    admin1: str
    country_code: Annotated[str, StringConstraints(pattern=r"^[A-Z]{2}$")]
    latitude: Annotated[float, Field(ge=-90, le=90)]  # the city's published centroid
    longitude: Annotated[float, Field(ge=-180, le=180)]
    timezone: Annotated[str, AfterValidator(_iana_zone)]
