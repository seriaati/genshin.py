# Petit Planet Starmigo Market

This is a HoYoLAB feature that shows what a player's Greenmarket buys and what Glenn's Goods sells, along with boards where players share theirs.

Cookies are required. The API additionally needs an `e_hyg_token` cookie which the client obtains automatically; when the account's cookie token has expired, an `stoken` cookie is required to mint a new one.

## Example

```py
import genshin
from genshin.models import PlanetGreenmarketType, PlanetShopCategory

client = genshin.Client(cookies, game=genshin.Game.PETIT_PLANET, lang="en-us")

market = await client.get_planet_market()  # (1)
for crop in market.crops:
    print(f"{crop.name}: {crop.price}")

crops = await client.get_planet_market_options(PlanetGreenmarketType.CROP)  # (2)
board = await client.get_planet_greenmarket_board(item_id=crops[0].id)  # (3)
for listing in board.listings:
    print(f"{listing.publisher.uid} buys {listing.item.name} for {listing.item.price}")

socks = await client.get_planet_market_options(PlanetShopCategory.CLOTHING, "socks")  # (4)
shop = await client.get_planet_shop_board(PlanetShopCategory.CLOTHING, item_id=socks[0].id)
for listing in shop.listings:
    print(f"{listing.publisher.uid} sells {listing.item.name} for {listing.item.price}")
```

1. The player's own market.
2. The items a board can be filtered by.
3. The boards return a different random selection of up to 100 listings on every call.
4. Items can be searched by name. The Shop Board can also be filtered by subcategory, see `get_planet_shop_categories`.
