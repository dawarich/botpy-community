from typing import Dict, Optional

from .api import BotAPI


class GroupMemberEvent:
    """群成员加入/退出事件

    对应事件:
    - ``GROUP_MEMBER_ADD``    -> :func:`on_group_member_add`
    - ``GROUP_MEMBER_REMOVE`` -> :func:`on_group_member_remove`

    ``user_openid`` 仅 ``GROUP_MEMBER_REMOVE`` 事件可能携带（可能为空）。
    """

    __slots__ = (
        "_api",
        "event_id",
        "timestamp",
        "group_openid",
        "union_group_openid",
        "member_openid",
        "user_openid",
    )

    def __init__(self, api: BotAPI, event_id, data: Dict):
        self._api = api
        self.event_id = event_id
        self.timestamp = data.get("timestamp", None)
        self.group_openid = data.get("group_openid", None)
        self.union_group_openid = data.get("union_group_openid", None)  # 跨应用关联群 openid
        self.member_openid = data.get("member_openid", None)
        self.user_openid = data.get("user_openid", None)

    def __repr__(self):
        return str({item: str(getattr(self, item)) for item in self.__slots__ if not item.startswith("_")})


class GroupJoinRequestEvent:
    """用户申请加群事件

    对应事件: ``GROUP_JOIN_REQUEST`` -> :func:`on_group_join_request`

    仅当机器人为群管理员时才会收到。``verify_info`` 与 ``auto_approved``
    为官方定义的嵌套对象，此处保留为原始 ``dict`` 形态，避免过度建模。
    """

    __slots__ = (
        "_api",
        "event_id",
        "group_openid",
        "join_request_id",
        "risk_tips",
        "union_openid",
        "member_openid",
        "username",
        "apply_at",
        "apply_source",
        "invited_by",
        "bot",
        "verify_info",
        "auto_approved",
    )

    def __init__(self, api: BotAPI, event_id, data: Dict):
        self._api = api
        self.event_id = event_id
        self.group_openid = data.get("group_openid", None)
        self.join_request_id = data.get("join_request_id", None)
        self.risk_tips = data.get("risk_tips", None)
        self.union_openid = data.get("union_openid", None)
        self.member_openid = data.get("member_openid", None)
        self.username = data.get("username", None)
        self.apply_at = data.get("apply_at", None)
        self.apply_source = data.get("apply_source", None)
        self.invited_by = data.get("invited_by", None)
        self.bot = data.get("bot", None)
        self.verify_info = data.get("verify_info", None)
        self.auto_approved = data.get("auto_approved", None)

    def __repr__(self):
        return str({item: str(getattr(self, item)) for item in self.__slots__ if not item.startswith("_")})
