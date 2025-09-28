from __future__ import annotations

from datetime import date
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, model_validator

FileType = Literal["PDF", "IMAGE"]


class DataSpecification(BaseModel):
    """Filters used to select data for a workspace or job.

    At least one of ``file_type``, ``date_from``, or ``date_to`` must be provided.

    Attributes:
        file_type: Allowed values are "PDF" or "IMAGE".
        date_from: Inclusive start date for filtering (UTC date).
        date_to: Inclusive end date for filtering (UTC date).

    Notes:
        - If both dates are provided, ``date_from`` must be <= ``date_to``.
        - ``date_from`` and ``date_to`` cannot be in the future.
        - Invalid date formats and enum values are rejected by Pydantic.

    Raises:
        ValueError: If semantic constraints (ordering/future dates) are violated.
        pydantic.ValidationError: Aggregated validation errors reported by Pydantic.
    """
    model_config = ConfigDict(extra="forbid")  # reject unknown fields

    file_type: Optional[FileType] = None
    date_from: Optional[date] = None
    date_to: Optional[date] = None

    @model_validator(mode="after")
    def validate_semantics(self) -> "DataSpecification":
        if self.file_type is None and self.date_from is None and self.date_to is None:
            raise ValueError(
                "At least one of file_type, date_from, date_to must be provided."
            )

        today = date.today()
        if self.date_from and self.date_from > today:
            raise ValueError("date_from cannot be in the future.")
        if self.date_to and self.date_to > today:
            raise ValueError("date_to cannot be in the future.")
        if self.date_from and self.date_to and self.date_from > self.date_to:
            raise ValueError("date_from cannot be greater than date_to.")

        return self
