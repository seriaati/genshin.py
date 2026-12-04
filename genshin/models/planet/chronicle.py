"""Petit Planet battle chronicle models."""

import enum
import logging
import typing

from genshin.models.model import Aliased, APIModel, Unique, UnixDateTime

__all__ = (
    "PlanetAchievement",
    "PlanetBackground",
    "PlanetBackgrounds",
    "PlanetCodex",
    "PlanetCodexCategory",
    "PlanetCodexProgress",
    "PlanetCodexType",
    "PlanetStats",
    "PlanetUser",
)

logger: logging.Logger = logging.getLogger(__name__)


class PlanetUser(APIModel):
    """Petit Planet player profile."""

    nickname: str
    server: str = Aliased("region")
    level: int
    icon: str = Aliased("avatar")
    avatar_id: int
    galaxy_type: int
    galaxy_name: str
    main_land_name: str
    login_days: int = Aliased("cumulative_login_days")
    planet_tree_level: int
    is_online: bool
    register_time: UnixDateTime
    last_login_time: UnixDateTime


class PlanetCodexType(enum.IntEnum):
    """Petit Planet codex category type."""

    UNKNOWN = 0
    CREATURES = 1
    PLANTS = 2
    DISHES = 3
    FURNITURE = 4
    CLOTHING = 5
    MISCELLANEOUS = 6

    @classmethod
    def _missing_(cls, value: object) -> "PlanetCodexType":
        logger.warning("Unknown %s: %r, please report to developer", cls.__name__, value)
        return cls.UNKNOWN


class PlanetCodexCategory(APIModel, Unique):
    """Collection progress of a single codex category."""

    id: int
    # The API returns Chinese names regardless of language; use type for a stable category.
    name: str
    icon: str
    type: PlanetCodexType = Aliased("codex_type")
    collected: int = Aliased("cur")
    total: int


class PlanetCodexProgress(APIModel):
    """Overall codex collection progress."""

    collected: int = Aliased("cur")
    total: int
    percent: float


class PlanetCodex(APIModel):
    """Petit Planet codex (collection) overview."""

    categories: typing.Sequence[PlanetCodexCategory] = Aliased("list")
    progress: PlanetCodexProgress = Aliased("total_progress")
    score: int = Aliased("codex_score")
    most_recent_score: int


class PlanetAchievement(APIModel):
    """Petit Planet achievement overview."""

    most_recent_score: int


class PlanetBackground(APIModel, Unique):
    """Record card background."""

    id: int
    url: str


class PlanetBackgrounds(APIModel):
    """Available and selected record card backgrounds."""

    backgrounds: typing.Sequence[PlanetBackground] = Aliased("list")
    current: PlanetBackground


class PlanetStats(APIModel):
    """Petit Planet battle chronicle overview."""

    codex: PlanetCodex
    achievement: PlanetAchievement
    background: PlanetBackgrounds
