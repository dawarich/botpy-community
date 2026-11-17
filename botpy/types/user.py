# -*- coding: utf-8 -*-
from typing import TypedDict, List


class User(TypedDict):
    id: str
    username: str
    avatar: str
    bot: bool
    union_openid: str
    union_user_account: str


class UserInfoPayload(TypedDict):
    """GET /v2/users/{user_openid}/info 的响应（官方 2026-11-16 新增）。"""

    union_openid: str  # 跨应用关联用户 openid，绑定第三方应用时有效
    username: str  # 用户名/昵称
    avatar: str  # 用户头像原图 URL
    allow_proactive_msg: bool  # 是否接受机器人主动推送消息


class Member(TypedDict):
    user: User
    nick: str
    roles: List[str]
    joined_at: str


class GuildMemberPayload(Member):
    guild_id: str
