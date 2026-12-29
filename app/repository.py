"""Read-only queries against the two card tables in schemas/*.schema.json."""

import asyncpg

from .models import CardType, CategoryCount, SipCard, SpillCard

LIST_CARDS = {
    CardType.SPILL: (
        "SELECT id, category, question FROM date_night_spill_questions"
        " WHERE $1::text[] IS NULL OR category = ANY($1::text[]) ORDER BY id"
    ),
    CardType.SIP: (
        "SELECT id, category, challenge FROM date_night_sip_challenges"
        " WHERE $1::text[] IS NULL OR category = ANY($1::text[]) ORDER BY id"
    ),
}
LIST_CATEGORIES = {
    CardType.SPILL: (
        "SELECT category, COUNT(*) AS card_count FROM date_night_spill_questions"
        " GROUP BY category ORDER BY category"
    ),
    CardType.SIP: (
        "SELECT category, COUNT(*) AS card_count FROM date_night_sip_challenges"
        " GROUP BY category ORDER BY category"
    ),
}
MODELS = {CardType.SPILL: SpillCard, CardType.SIP: SipCard}


class CardRepository:
    def __init__(self, pool: asyncpg.Pool) -> None:
        self._pool = pool

    async def list_cards(
        self, card_type: CardType, categories: list[str] | None = None
    ) -> list[SpillCard | SipCard]:
        """Cards of one type; None means every category."""
        rows = await self._pool.fetch(LIST_CARDS[card_type], categories)
        return [MODELS[card_type](**row) for row in rows]

    async def list_categories(self) -> list[CategoryCount]:
        """Categories of both tables, each labelled with its card type."""
        return [
            CategoryCount(card_type=card_type, **row)
            for card_type, sql in LIST_CATEGORIES.items()
            for row in await self._pool.fetch(sql)
        ]
