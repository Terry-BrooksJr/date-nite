"""API models. Fields follow schemas/*.schema.json.

card_type and card_key are application-level values, not database columns.
Ids are unique only within a table, so card_key identifies a card across both.
"""

from enum import StrEnum
from typing import Annotated, Literal

from pydantic import BaseModel, Field, computed_field


class CardType(StrEnum):
    SPILL = "spill"
    SIP = "sip"


class SpillCard(BaseModel):
    card_type: Literal["spill"] = "spill"
    id: int
    category: str
    question: str

    @computed_field
    @property
    def card_key(self) -> str:
        return f"{self.card_type}:{self.id}"


class SipCard(BaseModel):
    card_type: Literal["sip"] = "sip"
    id: int
    category: str
    challenge: str

    @computed_field
    @property
    def card_key(self) -> str:
        return f"{self.card_type}:{self.id}"


Card = Annotated[SpillCard | SipCard, Field(discriminator="card_type")]


class CategoryCount(BaseModel):
    card_type: CardType
    category: str
    card_count: int
