from typing import Dict
from .api import BotAPI


class GroupManageEvent:
    __slots__ = (
        "_api",
        "event_id",
        "timestamp",
        "group_openid",
        "union_group_openid",
        "op_member_openid",
    )

    def __init__(self, api: BotAPI, event_id, data: Dict):
        self._api = api
        self.event_id = event_id
        self.timestamp = data.get("timestamp", None)
        self.group_openid = data.get("group_openid", None)
        self.union_group_openid = data.get("union_group_openid", None)  # 跨应用关联群 openid
        self.op_member_openid = data.get("op_member_openid", None)

    def __repr__(self):
        return str({items: str(getattr(self, items)) for items in self.__slots__ if not items.startswith("_")})


class C2CManageEvent:
    __slots__ = (
        "_api",
        "event_id",
        "timestamp",
        "openid",
    )

    def __init__(self, api: BotAPI, event_id, data: Dict):
        self._api = api
        self.event_id = event_id
        self.timestamp = data.get("timestamp", None)
        self.openid = data.get("openid", None)

    def __repr__(self):
        return str({items: str(getattr(self, items)) for items in self.__slots__ if not items.startswith("_")})


class SubscribeMessageStatusEvent:
    __slots__ = (
        "_api",
        "event_id",
        "timestamp",
        "group_openid",
        "openid",
        "result",
    )

    def __init__(self, api: BotAPI, event_id, data: Dict):
        self._api = api
        self.event_id = event_id
        self.timestamp = data.get("timestamp", None)
        self.group_openid = data.get("group_openid", None)
        self.openid = data.get("openid", None)
        # result: 各模板授权结果列表，元素含 template_id/custom_template_id/op/subscribe_id/subscribe_ts
        self.result = data.get("result", None)

    def __repr__(self):
        return str({items: str(getattr(self, items)) for items in self.__slots__ if not items.startswith("_")})
