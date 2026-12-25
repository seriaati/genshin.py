import genshin
from genshin.models import PlanetGreenmarketType, PlanetShopCategory


async def test_planet_market(planet_client: genshin.Client):
    data = await planet_client.get_planet_market()
    assert data.player.uid == planet_client.uid
    assert data.goods


async def test_planet_greenmarket_board(planet_client: genshin.Client):
    options = await planet_client.get_planet_market_options(PlanetGreenmarketType.CROP)
    board = await planet_client.get_planet_greenmarket_board(item_id=options[0].id)
    assert {listing.item.id for listing in board.listings} <= {options[0].id}


async def test_planet_greenmarket_board_seeds(planet_client: genshin.Client):
    assert await planet_client.get_planet_greenmarket_board(PlanetGreenmarketType.SEED)


async def test_planet_shop_board(planet_client: genshin.Client):
    categories = await planet_client.get_planet_shop_categories()
    assert {category.id for category in categories} == set(PlanetShopCategory)

    for category in categories:
        subcategory = category.subcategories[0]
        board = await planet_client.get_planet_shop_board(
            PlanetShopCategory(category.id), subcategory_id=subcategory.id
        )
        assert board.listings
        assert {listing.item.subcategory_id for listing in board.listings} == {subcategory.id}


async def test_planet_market_options(planet_client: genshin.Client):
    options = await planet_client.get_planet_market_options(PlanetShopCategory.CLOTHING, "socks", lang="en-us")
    assert options
    assert all("socks" in option.name.lower() for option in options)


async def test_planet_market_options_pagination(planet_client: genshin.Client):
    options = await planet_client.get_planet_market_options(PlanetShopCategory.FURNITURE)
    assert len(options) > 100
    assert len({option.id for option in options}) == len(options)
