import os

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
