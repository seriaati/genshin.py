"""Battle chronicle component."""

from . import genshin, honkai, planet, starrail, zzz

__all__ = ["BattleChronicleClient"]


class BattleChronicleClient(
    genshin.GenshinBattleChronicleClient,
    honkai.HonkaiBattleChronicleClient,
    planet.PlanetBattleChronicleClient,
    starrail.StarRailBattleChronicleClient,
    zzz.ZZZBattleChronicleClient,
):
    """Battle chronicle component."""
