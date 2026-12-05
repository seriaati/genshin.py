"""Daily reward models."""

import datetime
import enum
import typing

import pydantic

from genshin.constants import CN_TIMEZONE
from genshin.models.model import Aliased, APIModel, TZDateTime, Unique, prevent_enum_error

__all__ = [
    "ClaimedDailyReward",
    "DailyReward",
    "DailyRewardInfo",
    "DailyRewardResignInfo",
    "DailyRewardTask",
    "DailyRewardTaskStatus",
    "DailyRewardTaskType",
]


class DailyRewardInfo(typing.NamedTuple):
    """Information about the current daily reward status."""

    signed_in: bool
    claimed_rewards: int

    @property
    def missed_rewards(self) -> int:
        now = datetime.datetime.now(CN_TIMEZONE)
        return now.day - self.claimed_rewards


class DailyReward(APIModel):
    """Claimable daily reward."""

    name: str
    amount: int = Aliased("cnt", default=0)
    icon: str


class ClaimedDailyReward(APIModel, Unique):
    """Claimed daily reward."""

    id: int
    name: str
    amount: int = Aliased("cnt")
    icon: str = Aliased("img")
    time: TZDateTime = Aliased("created_at")


class DailyRewardResignInfo(APIModel):
    """Make-up (resign) status of the daily check-in for the current month."""

    missed_days: int = Aliased("sign_cnt_missed", default=0)
    resigns_today: int = Aliased("resign_cnt_daily", default=0)
    resigns_this_month: int = Aliased("resign_cnt_monthly", default=0)
    daily_limit: int = Aliased("resign_limit_daily", default=0)
    monthly_limit: int = Aliased("resign_limit_monthly", default=0)
    cards: int = Aliased("quality_cnt", default=0)
    cards_this_month: int = Aliased("month_quality_cnt", default=0)
    cost: int = 1
    signed_in: bool = Aliased("signed", default=False)
    claimed_rewards: int = Aliased("sign_cnt", default=0)

    @property
    def cards_available(self) -> int:
        """Make-up cards that can be spent right now.

        The Genshin page reads ``quality_cnt``; the luna pages (ZZZ, HSR...) compute
        ``month_quality_cnt - resign_cnt_monthly`` instead, so fall back to that.
        """
        if self.cards:
            return self.cards
        return max(self.cards_this_month - self.resigns_this_month, 0)

    @property
    def daily_limit_reached(self) -> bool:
        return self.resigns_today >= self.daily_limit

    @property
    def monthly_limit_reached(self) -> bool:
        return self.resigns_this_month >= self.monthly_limit

    @property
    def can_resign(self) -> bool:
        """Whether a missed day can be made up right now."""
        return (
            self.missed_days > 0
            and self.cards_available >= self.cost
            and not self.daily_limit_reached
            and not self.monthly_limit_reached
        )


class DailyRewardTaskStatus(str, enum.Enum):
    """Status of a make-up card task."""

    UNFINISHED = "TT_Ready"
    """Not done yet."""

    FINISHED = "TT_Done"
    """Done, the make-up card can be claimed."""

    CLAIMED = "TT_Award"
    """Done and the make-up card was already claimed."""


class DailyRewardTaskType(str, enum.Enum):
    """Type of a make-up card task."""

    JUMP = "TT_JUMP"
    """Visit a page; completed by reporting it with ``complete_daily_reward_task``."""

    BBS = "TT_BBS"
    """Do something on HoYoLAB (post, like...); can't be completed through the API."""


class DailyRewardTask(APIModel, Unique):
    """Task that gives make-up cards for the daily check-in."""

    id: int
    name: str
    status: typing.Union[DailyRewardTaskStatus, str]
    type: typing.Union[DailyRewardTaskType, str]
    jump_url: str = ""
    current: int = 0
    total: int = 0

    @pydantic.field_validator("status", mode="before")
    def __parse_status(cls, v: str) -> typing.Union[DailyRewardTaskStatus, str]:
        return prevent_enum_error(v, DailyRewardTaskStatus)

    @pydantic.field_validator("type", mode="before")
    def __parse_type(cls, v: str) -> typing.Union[DailyRewardTaskType, str]:
        return prevent_enum_error(v, DailyRewardTaskType)
