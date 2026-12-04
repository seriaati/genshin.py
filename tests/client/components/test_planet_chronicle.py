import genshin


async def test_planet_user(planet_client: genshin.Client):
    data = await planet_client.get_planet_user()
    assert data


async def test_planet_stats(planet_client: genshin.Client):
    data = await planet_client.get_planet_stats()
    assert data.codex.categories


async def test_planet_record_card(planet_client: genshin.Client):
    cards = await planet_client.get_record_cards()
    assert any(card.game is genshin.Game.PETIT_PLANET for card in cards)
