import calendar
import datetime

import pytest

import genshin


async def test_daily_reward(lclient: genshin.Client):
    signed_in, claimed_rewards = await lclient.get_reward_info()

    try:
        reward = await lclient.claim_daily_reward()
    except genshin.DailyGeetestTriggered:
        pytest.skip("Geetest triggered on daily reward.")
    except genshin.AlreadyClaimed:
        assert signed_in
        return
    except genshin.GenshinException as e:
        if e.retcode == -10002:
            pytest.skip("No genshin account.")

        raise
    else:
        assert not signed_in

    rewards = await lclient.get_monthly_rewards()
    assert rewards[claimed_rewards].name == reward.name


async def test_starrail_daily_reward(lclient: genshin.Client):
    signed_in, claimed_rewards = await lclient.get_reward_info(game=genshin.types.Game.STARRAIL)

    try:
        reward = await lclient.claim_daily_reward(game=genshin.types.Game.STARRAIL)
    except genshin.DailyGeetestTriggered:
        pytest.skip("Geetest triggered on daily reward.")
    except genshin.AlreadyClaimed:
        assert signed_in
        return
    except genshin.GenshinException as e:
        if e.retcode == -10002:
            pytest.skip("No star rail account.")

        raise
    else:
        assert not signed_in

    rewards = await lclient.get_monthly_rewards(game=genshin.types.Game.STARRAIL)
    assert rewards[claimed_rewards].name == reward.name


async def test_planet_daily_reward(planet_client: genshin.Client):
    signed_in, claimed_rewards = await planet_client.get_reward_info()

    try:
        reward = await planet_client.claim_daily_reward()
    except genshin.DailyGeetestTriggered:
        pytest.skip("Geetest triggered on daily reward.")
    except genshin.AlreadyClaimed:
        assert signed_in
        return
    else:
        assert not signed_in

    rewards = await planet_client.get_monthly_rewards()
    assert rewards[claimed_rewards].name == reward.name


async def test_monthly_rewards(lclient: genshin.Client):
    rewards = await lclient.get_monthly_rewards()
    now = datetime.datetime.now(genshin.constants.CN_TIMEZONE)
    assert len(rewards) == calendar.monthrange(now.year, now.month)[1]


async def test_claimed_rewards(lclient: genshin.Client):
    claimed = await lclient.claimed_rewards(limit=10).flatten()
    assert claimed[0].time <= datetime.datetime.now(genshin.constants.CN_TIMEZONE)


async def test_resign_info(lclient: genshin.Client):
    info = await lclient.get_resign_info()
    assert info.monthly_limit >= info.resigns_this_month
    assert info.missed_days >= 0


async def test_daily_reward_tasks(lclient: genshin.Client):
    tasks = await lclient.get_daily_reward_tasks()
    for task in tasks:
        assert task.name
