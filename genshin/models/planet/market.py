"""Petit Planet Starmigo Market models."""

import datetime
import enum
import typing

import pydantic

from genshin.models.model import Aliased, APIModel, Unique, UnixDateTime

__all__ = (
    "PlanetGreenmarketBoard",
    "PlanetGreenmarketListing",
    "PlanetGreenmarketType",
    "PlanetMarket",
    "PlanetMarketCategory",
    "PlanetMarketCountdown",
    "PlanetMarketCrop",
    "PlanetMarketGoods",
    "PlanetMarketItem",
    "PlanetMarketListing",
    "PlanetMarketOption",
    "PlanetMarketPlayer",
    "PlanetMarketStarCode",
    "PlanetShopBoard",
    "PlanetShopCategory",
    "PlanetShopListing",
)


class PlanetGreenmarketType(str, enum.Enum):
    """Type of items on the Greenmarket Board."""

    CROP = "Crop"
    SEED = "Seed"


class PlanetShopCategory(enum.IntEnum):
    """Top-level category of items on the Shop Board."""

    FURNITURE = 4
    CLOTHING = 5


class PlanetMarketItem(APIModel, Unique):
    """Item in the Starmigo Market."""

    id: int = Aliased("item_id")
    name: str
    icon: str = Aliased("icon_url")
    price: int


class PlanetMarketCrop(PlanetMarketItem):
    """Crop bought by Today's Greenmarket."""

    price_multiplier: float


class PlanetMarketGoods(PlanetMarketItem):
    """Item sold in Glenn's Goods."""

    category_id: int = Aliased("category_l1")
    subcategory_id: int = Aliased("category_l2")
    # Name of the subcategory, or of the category when the item has no subcategory (ID 0).
    category_name: str


class PlanetMarketCountdown(APIModel):
    """Time until a section of the market refreshes."""

    remaining_time: datetime.timedelta = Aliased("remain_seconds")
    last_refresh_time: UnixDateTime = Aliased("refresh_start_time")
    refresh_time: UnixDateTime = Aliased("refresh_end_time")
    logged_in: bool = Aliased("logged_in_current_slot")
    """Whether the player has logged into the game since the last refresh."""

    @pydantic.field_validator("remaining_time", mode="before")
    @classmethod
    def __parse_remaining_time(cls, value: typing.Union[str, int]) -> datetime.timedelta:
        return datetime.timedelta(seconds=int(value))


class PlanetMarketStarCode(APIModel):
    """Star Code other players can use to visit the player's planet."""

    available: bool
    code: str


class PlanetMarketPlayer(APIModel):
    """Player the market belongs to."""

    uid: int
    nickname: str
    server: str = Aliased("region_name")
    avatar_id: int
    icon: str = Aliased("avatar_url")


class PlanetMarket(APIModel):
    """A player's Starmigo Market."""

    player: PlanetMarketPlayer
    crops: typing.Sequence[PlanetMarketCrop]
    seeds: typing.Sequence[PlanetMarketItem]
    goods: typing.Sequence[PlanetMarketGoods]
    crop_countdown: PlanetMarketCountdown
    seed_countdown: PlanetMarketCountdown
    goods_countdown: PlanetMarketCountdown
    crop_price_from_market_pool: bool
    star_code: PlanetMarketStarCode = Aliased("visit_code")


class PlanetMarketCategory(APIModel, Unique):
    """Category of items on the Shop Board."""

    id: int
    name: str
    subcategories: typing.Sequence["PlanetMarketCategory"] = Aliased("children")


class PlanetMarketOption(APIModel, Unique):
    """Item the market boards can be filtered by."""

    id: int
    name: str = Aliased("value")


class PlanetMarketListing(APIModel):
    """Item shared by a player on a market board."""

    # Not unique across listings, a post can contain multiple items.
    post_id: int = Aliased("publish_id")
    publisher: PlanetMarketPlayer
    star_code: str = Aliased("visit_code")
    """Star Code to visit the publisher's planet, empty if they didn't share it."""
    is_stale: bool = Aliased("stale_period")
    """Whether the item was shared before the last refresh."""


class PlanetGreenmarketListing(PlanetMarketListing):
    """Crop or seed shared by a player on the Greenmarket Board."""

    item: PlanetMarketItem


class PlanetShopListing(PlanetMarketListing):
    """Item from Glenn's Goods shared by a player on the Shop Board."""

    item: PlanetMarketGoods


class PlanetGreenmarketBoard(APIModel):
    """Crops or seeds shared by players on the Greenmarket Board."""

    listings: typing.Sequence[PlanetGreenmarketListing] = Aliased("entries")
    refresh_time: UnixDateTime = Aliased("cur_refresh_end_time")


class PlanetShopBoard(APIModel):
    """Glenn's Goods items shared by players on the Shop Board."""

    listings: typing.Sequence[PlanetShopListing] = Aliased("entries")
    refresh_time: UnixDateTime = Aliased("cur_refresh_end_time")
