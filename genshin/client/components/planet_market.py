"""Petit Planet Starmigo Market component."""

import typing

from genshin import types, utility
from genshin.client import routes
from genshin.client.components import badge
from genshin.client.components.chronicle import planet
from genshin.models.planet import market as models

__all__ = ("PlanetMarketClient",)


class PlanetMarketClient(planet.PlanetBattleChronicleClient, badge.BadgeLoginClient):
    """Petit Planet Starmigo Market component."""

    _planet_market_uid: typing.Optional[int] = None
    """UID the current badge token was minted for."""

    async def _request_planet_market(
        self,
        endpoint: str,
        uid: typing.Optional[int] = None,
        *,
        lang: typing.Optional[str] = None,
        params: typing.Optional[typing.Mapping[str, typing.Any]] = None,
    ) -> typing.Mapping[str, typing.Any]:
        """Make a request towards the Starmigo Market API."""
        account = await self._get_planet_account(uid)

        # The endpoints take no UID, the player is determined solely by who the badge token was minted for.
        if self._planet_market_uid != account.uid:
            await self._badge_login(
                types.Game.PETIT_PLANET,
                account.uid,
                lang=lang,
                stale_token=self._get_badge_token(types.Game.PETIT_PLANET),
                server=account.server,
            )
            self._planet_market_uid = account.uid

        return await self._request_with_badge(
            types.Game.PETIT_PLANET,
            routes.HYG_MARKET_URL.get_url(self.region) / endpoint,
            account.uid,
            lang=lang,
            params={
                "game_biz": utility.get_prod_game_biz(self.region, types.Game.PETIT_PLANET),
                "lang": lang or self.lang,
                **(params or {}),
            },
            server=account.server,
        )

    async def get_planet_market(
        self, uid: typing.Optional[int] = None, *, lang: typing.Optional[str] = None
    ) -> models.PlanetMarket:
        """Get a Petit Planet player's current Starmigo Market crops, seeds and goods.

        Args:
            uid: UID of a Petit Planet account bound to the current cookies. Defaults to the highest level one.
            lang: Language of the returned data.

        Returns:
            The player's Starmigo Market.

        Raises:
            AccountNotFound: No Petit Planet account with the given UID is bound to the cookies.
        """
        data = await self._request_planet_market("shop/home", uid, lang=lang)
        return models.PlanetMarket(**data)

    async def get_planet_greenmarket_board(
        self,
        item_type: models.PlanetGreenmarketType = models.PlanetGreenmarketType.CROP,
        *,
        item_id: typing.Optional[int] = None,
        uid: typing.Optional[int] = None,
        lang: typing.Optional[str] = None,
    ) -> models.PlanetGreenmarketBoard:
        """Get crops or seeds shared by other players on the Greenmarket Board.

        The API returns a different random selection of up to 100 listings on every call.

        Args:
            item_type: Whether to get crops or seeds.
            item_id: Only return listings of this item, see `get_planet_market_options`.
            uid: UID of a Petit Planet account bound to the current cookies. Defaults to the highest level one.
            lang: Language of the returned data.

        Returns:
            The Greenmarket Board.

        Raises:
            AccountNotFound: No Petit Planet account with the given UID is bound to the cookies.
        """
        params = {"type": models.PlanetGreenmarketType(item_type).value, "filter_item_id": item_id or 0}
        data = await self._request_planet_market("market/list", uid, lang=lang, params=params)
        return models.PlanetGreenmarketBoard(**data)

    async def get_planet_shop_board(
        self,
        category: models.PlanetShopCategory,
        *,
        subcategory_id: typing.Optional[int] = None,
        item_id: typing.Optional[int] = None,
        uid: typing.Optional[int] = None,
        lang: typing.Optional[str] = None,
    ) -> models.PlanetShopBoard:
        """Get Glenn's Goods items shared by other players on the Shop Board.

        The API returns a different random selection of up to 100 listings on every call.

        Args:
            category: Category of items to get.
            subcategory_id: Only return listings in this subcategory, see `get_planet_shop_categories`.
            item_id: Only return listings of this item, see `get_planet_market_options`.
            uid: UID of a Petit Planet account bound to the current cookies. Defaults to the highest level one.
            lang: Language of the returned data.

        Returns:
            The Shop Board.

        Raises:
            AccountNotFound: No Petit Planet account with the given UID is bound to the cookies.
        """
        params = {
            "category_l1": models.PlanetShopCategory(category).value,
            "category_l2": subcategory_id or 0,
            "filter_item_id": item_id or 0,
        }
        data = await self._request_planet_market("goods/list", uid, lang=lang, params=params)
        return models.PlanetShopBoard(**data)

    async def get_planet_shop_categories(
        self, uid: typing.Optional[int] = None, *, lang: typing.Optional[str] = None
    ) -> typing.Sequence[models.PlanetMarketCategory]:
        """Get the categories and subcategories of the Shop Board.

        Args:
            uid: UID of a Petit Planet account bound to the current cookies. Defaults to the highest level one.
            lang: Language of the returned data.

        Returns:
            The top-level categories with their subcategories.

        Raises:
            AccountNotFound: No Petit Planet account with the given UID is bound to the cookies.
        """
        data = await self._request_planet_market("goods/categories", uid, lang=lang)
        return [models.PlanetMarketCategory(**category) for category in data["categories"]]

    async def get_planet_market_options(
        self,
        item_type: typing.Union[models.PlanetGreenmarketType, models.PlanetShopCategory],
        query: typing.Optional[str] = None,
        *,
        subcategory_id: typing.Optional[int] = None,
        uid: typing.Optional[int] = None,
        lang: typing.Optional[str] = None,
    ) -> typing.Sequence[models.PlanetMarketOption]:
        """Get the items the Greenmarket Board or the Shop Board can be filtered by.

        Args:
            item_type: Greenmarket item type or Shop Board category to get the items of.
            query: Only return items whose name in the requested language matches this text.
            subcategory_id: Only return items in this Shop Board subcategory.
            uid: UID of a Petit Planet account bound to the current cookies. Defaults to the highest level one.
            lang: Language of the returned data.

        Returns:
            All matching items.

        Raises:
            AccountNotFound: No Petit Planet account with the given UID is bound to the cookies.
        """
        params: typing.Dict[str, typing.Any] = {"dict_type": item_type.name.lower(), "offset": 0, "limit": 100}
        if query:
            params["value"] = query
        if subcategory_id:
            params["type"] = subcategory_id

        options: typing.List[models.PlanetMarketOption] = []
        while True:
            data = await self._request_planet_market("market/filter_options", uid, lang=lang, params=params)
            options.extend(models.PlanetMarketOption(**item) for item in data["items"])
            if not data["has_more"]:
                return options
            params["offset"] = data["offset"]
