"""Enigma of the Labyrinth models."""

import datetime
import typing

import pydantic

from genshin.models.model import Aliased, APIModel

__all__ = (
    "LabyrinthBadge",
    "LabyrinthBadges",
    "LabyrinthCollectible",
    "LabyrinthCollectibles",
    "LabyrinthCommissionProgress",
    "LabyrinthMap",
    "LabyrinthSeason",
    "LabyrinthSeasonCoins",
    "LabyrinthSeasonQuests",
    "LabyrinthSummary",
)


class LabyrinthCommissionProgress(APIModel):
    """Enigma of the Labyrinth weekly commission progress model."""

    current: int = Aliased("cur_duty")
    total: int = Aliased("max_duty")


class LabyrinthSeasonQuests(APIModel):
    """Enigma of the Labyrinth season quest progress model."""

    current: int = Aliased("cur_quest")
    total: int = Aliased("max_quest")


class LabyrinthSeasonCoins(APIModel):
    """Enigma of the Labyrinth season coin progress model."""

    current: int = Aliased("cur_coin")
    total: int = Aliased("max_coin")


class LabyrinthSeason(APIModel):
    """Enigma of the Labyrinth season model."""

    id: int = Aliased("cur_season_id")
    level: int = Aliased("season_level")
    quests: LabyrinthSeasonQuests = Aliased("season_quest")
    coins: LabyrinthSeasonCoins = Aliased("season_coin")
    time_remaining: datetime.timedelta = Aliased("refresh_time")
    stage: int = Aliased("season_stage")


class LabyrinthMap(APIModel):
    """Enigma of the Labyrinth map model."""

    id: int = Aliased("map_id")
    name: str = Aliased("map_name")
    challenged: bool = Aliased("is_challenge")
    hard_unlocked: bool = Aliased("hard_unlock")
    hell_unlocked: bool = Aliased("hell_unlock")

    evacuation_rate: int = Aliased("leave_percent")
    max_extracted: str = Aliased("max_price")
    """Abbreviated by the API, e.g. '305.32K'."""
    max_rank: int
    show_percent: bool = Aliased("is_show_percent")


class LabyrinthBadge(APIModel):
    """Enigma of the Labyrinth badge model."""

    id: int = Aliased("medal_id")
    name: str
    icon: str = Aliased("medal_icon")
    unlocked: bool = Aliased("unlock")


class LabyrinthBadges(APIModel):
    """Enigma of the Labyrinth badge wall model."""

    list: typing.Sequence[LabyrinthBadge]
    unlocked: int = Aliased("cur")
    total: int


class LabyrinthCollectible(APIModel):
    """Enigma of the Labyrinth collection showcase item model."""

    id: int = Aliased("goods_id")
    name: str
    icon: str = Aliased("goods_icon")
    count: int = Aliased("number")
    unlocked: bool = Aliased("unlock")


class LabyrinthCollectibles(APIModel):
    """Enigma of the Labyrinth collection showcase model."""

    list: typing.Sequence[LabyrinthCollectible]
    unlocked: int = Aliased("cur")
    total: int


class LabyrinthSummary(APIModel):
    """Enigma of the Labyrinth summary model."""

    nickname: str = Aliased("nick_name")
    icon: str = Aliased("avatar_icon")

    unlocked: bool = Aliased("abyss_unlock")
    weekly_time_remaining: datetime.timedelta = Aliased("refresh_time")
    weekly_commissions: typing.Optional[LabyrinthCommissionProgress] = Aliased("abyss_duty", default=None)

    # These three are display strings: the API abbreviates large numbers, e.g. '478.35K'.
    total_extracted: str = Aliased("collect_total_value")
    z_rank_valuables: str = Aliased("big_red_num")
    million_evacuations: str = Aliased("millions_evacuations")

    max_rank: int
    show_percent: bool = Aliased("is_show_percent")

    season_unlocked: bool = Aliased("season_unlock")
    season: LabyrinthSeason = Aliased("season_data")

    maps: typing.Sequence[LabyrinthMap] = Aliased("map_list")
    badges: LabyrinthBadges
    collectibles: LabyrinthCollectibles

    @pydantic.model_validator(mode="before")
    @classmethod
    def __unnest_collection_data(cls, values: dict[str, typing.Any]) -> dict[str, typing.Any]:
        if "collection_data" not in values:
            return values
        collection = values.pop("collection_data")
        return {**values, "badges": collection["medal_data"], "collectibles": collection["goods_data"]}
