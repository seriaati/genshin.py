"""Petit Planet battle chronicle component."""

import typing

from genshin import errors, types
from genshin.models import hoyolab as hoyolab_models
from genshin.models import planet as models

from . import base

__all__ = ("PlanetBattleChronicleClient",)


class PlanetBattleChronicleClient(base.BaseBattleChronicleClient):
    """Petit Planet battle chronicle component."""

    async def _get_planet_account(self, uid: typing.Optional[int]) -> hoyolab_models.GenshinAccount:
        """Get the bound Petit Planet account with the given UID, or the default one."""
        if uid is None:
            return await self._get_account(types.Game.PETIT_PLANET)

        for account in await self.get_game_accounts():
            if account.game is types.Game.PETIT_PLANET and account.uid == uid:
                return account

        raise errors.AccountNotFound(msg="There is no Petit Planet account with such UID.")

    async def _request_planet_record(
        self,
        endpoint: str,
        uid: typing.Optional[int] = None,
        *,
        lang: typing.Optional[str] = None,
    ) -> typing.Mapping[str, typing.Any]:
        """Get an arbitrary Petit Planet object."""
        # Server can't be derived from the UID yet (no known UID ranges), so it is read from the bound account.
        account = await self._get_planet_account(uid)

        return await self.request_game_record(
            endpoint,
            lang=lang,
            game=types.Game.PETIT_PLANET,
            params=dict(uid=account.uid, region=account.server),
        )

    async def get_planet_user(
        self, uid: typing.Optional[int] = None, *, lang: typing.Optional[str] = None
    ) -> models.PlanetUser:
        """Get a Petit Planet player's profile.

        Args:
            uid: UID of a Petit Planet account bound to the current cookies. Defaults to the highest level one.
            lang: Language of the returned data.

        Returns:
            The player's profile.

        Raises:
            AccountNotFound: No Petit Planet account with the given UID is bound to the cookies.
        """
        data = await self._request_planet_record("role/basicInfo", uid, lang=lang)
        return models.PlanetUser(**data)

    async def get_planet_stats(
        self, uid: typing.Optional[int] = None, *, lang: typing.Optional[str] = None
    ) -> models.PlanetStats:
        """Get a Petit Planet player's codex, achievement and background overview.

        Args:
            uid: UID of a Petit Planet account bound to the current cookies. Defaults to the highest level one.
            lang: Language of the returned data.

        Returns:
            The player's battle chronicle overview.

        Raises:
            AccountNotFound: No Petit Planet account with the given UID is bound to the cookies.
        """
        data = await self._request_planet_record("index", uid, lang=lang)
        return models.PlanetStats(**data)
