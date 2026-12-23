import os
import typing

import pytest

import genshin


async def test_game_accounts(lclient: genshin.Client):
    data = await lclient.get_game_accounts()

    assert data


async def test_search(client: genshin.Client, hoyolab_id: int):
    users = await client.search_users("seria_ati")

    for user in users:
        if user.hoyolab_id == hoyolab_id:
            break
    else:
        raise AssertionError("Search did not return the correct users")

    assert user.nickname == "seria_ati"


async def test_hoyolab_user(client: genshin.Client, hoyolab_id: int):
    user = await client.get_hoyolab_user(hoyolab_id)

    assert user.nickname == "seria_ati"


async def test_genshin_announcements(client: genshin.Client):
    announcements = await client.get_genshin_announcements()

    assert len(announcements) > 10


async def test_starrail_announcements(client: genshin.Client):
    announcements = await client.get_starrail_announcements()

    assert len(announcements) > 10


async def test_zzz_announcements(client: genshin.Client):
    announcements = await client.get_zzz_announcements()

    assert len(announcements) > 10


async def test_redeem_code(lclient: genshin.Client):
    try:
        await lclient.redeem_code("GENSHINGIFT")
    except genshin.InvalidCookies:
        pytest.skip("Cookie token expired.")
    except genshin.RedemptionException as e:
        pytest.skip(f"Redemption code is inconsistent: {e}")
    except genshin.AccountNotFound:
        pytest.skip("No genshin account.")


async def test_starrail_redeem_code(lclient: genshin.Client):
    try:
        await lclient.redeem_code("HSRGRANDOPEN1", game=genshin.types.Game.STARRAIL)
    except genshin.InvalidCookies:
        pytest.skip("Cookie token expired.")
    except genshin.RedemptionException as e:
        pytest.skip(f"Redemption code is inconsistent: {e}")
    except genshin.AccountNotFound:
        pytest.skip("No star rail account.")


async def test_planet_redeem_code(planet_client: genshin.Client):
    try:
        await planet_client.redeem_code("CUPTPL1204")
    except genshin.InvalidCookies:
        pytest.skip("Cookie token expired.")
    except genshin.RedemptionException as e:
        pytest.skip(f"Redemption code is inconsistent: {e}")


async def test_get_accompany_characters(client: genshin.Client):
    characters = await client.get_accompany_characters()

    assert characters


async def test_get_accompany_character_posts(client: genshin.Client):
    page = await client.get_accompany_character_posts(topic_id=465967)
    next_page = await client.get_accompany_character_posts(topic_id=465967, previous=page)

    assert page.posts
    assert not {post.id for post in page.posts} & {post.id for post in next_page.posts}


async def test_browse_accompany_character_post(client: genshin.Client):
    page = await client.get_accompany_character_posts(topic_id=465967, tab="discussions", sort="new")
    await client.browse_accompany_character_post(post_id=page.posts[0].id, topic_id=465967)


async def test_get_web_events(client: genshin.Client):
    events = await client.get_web_events()

    assert events


async def test_get_game_servers():
    servers = await genshin.Client().get_game_servers(genshin.Game.GENSHIN)

    assert {server.server for server in servers} == {"os_usa", "os_euro", "os_asia", "os_cht"}


async def test_get_server_account(client: genshin.Client):
    account = await client.get_server_account("os_asia", game=genshin.Game.GENSHIN)

    assert account
    assert account.server == "os_asia"


async def test_get_server_account_missing(monkeypatch: pytest.MonkeyPatch):
    client = genshin.Client(game=genshin.Game.GENSHIN)

    async def request(*args: typing.Any, **kwargs: typing.Any) -> typing.Any:
        return {"list": []}

    monkeypatch.setattr(client, "request", request)

    assert await client.get_server_account("os_usa") is None


MIMO_ACT_INFO = {
    "game_id": 2,
    "version_id": 73,
    "expire_point": False,
    "point": 0,
    "start_time": "1797350400",
    "end_time": "1800806398",
}


@pytest.mark.parametrize(
    ("uid", "region", "bound_uid", "bound_server"),
    [("900000001", "os_cht", 900000001, "os_cht"), ("0", "", None, None)],
)
async def test_mimo_bound_account(
    monkeypatch: pytest.MonkeyPatch,
    uid: str,
    region: str,
    bound_uid: typing.Optional[int],
    bound_server: typing.Optional[str],
):
    client = genshin.Client(game=genshin.Game.GENSHIN)

    async def request(*args: typing.Any, **kwargs: typing.Any) -> typing.Any:
        return {"act_list": [{"act_info": MIMO_ACT_INFO, "uid": uid, "region": region}]}

    monkeypatch.setattr(client, "request", request)

    (mimo,) = await client.get_mimo_games()
    assert mimo.bound_uid == bound_uid
    assert mimo.bound_server == bound_server


async def test_bind_mimo_account(monkeypatch: pytest.MonkeyPatch):
    client = genshin.Client(game=genshin.Game.STARRAIL)
    calls: typing.List[typing.Tuple[str, typing.Any]] = []

    async def request(url: typing.Any, *, data: typing.Any = None, **kwargs: typing.Any) -> typing.Any:
        calls.append((url.path, data))
        return {"act_list": [{"act_info": MIMO_ACT_INFO, "uid": "0", "region": ""}]}

    monkeypatch.setattr(client, "request", request)

    await client.bind_mimo_account(900000001)
    assert calls == [
        ("/event/e2023mimotravel/qiuqiu/index", None),
        (
            "/event/e2023mimotravel/qiuqiu/bind_game_info",
            {"uid": "900000001", "region": "os_cht", "game_id": 2, "version_id": 73},
        ),
    ]


@pytest.mark.skipif(not os.getenv("TEST_COMMUNITY"), reason="Community tests not enabled")
async def test_join_topic(client: genshin.Client, hoyolab_topic_id: int):
    await client.join_topic(hoyolab_topic_id)


@pytest.mark.skipif(not os.getenv("TEST_COMMUNITY"), reason="Community tests not enabled")
async def test_leave_topic(client: genshin.Client, hoyolab_topic_id: int):
    await client.leave_topic(hoyolab_topic_id)


@pytest.mark.skipif(not os.getenv("TEST_COMMUNITY"), reason="Community tests not enabled")
async def test_reply_topic(client: genshin.Client, hoyolab_post_id: int):
    reply_id = await client.reply_to_post("test", post_id=hoyolab_post_id)
    await client.delete_reply(reply_id=reply_id, post_id=hoyolab_post_id)
