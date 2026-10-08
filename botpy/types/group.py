from typing import List, TypedDict


class GroupInfoPayload(TypedDict):
    group_openid: str
    group_name: str
    group_finger_memo: str  # 群简介
    group_class_text: str  # 群分类
    group_tags: List[str]  # 群标签，无标签时可能为空列表
    group_member_num: int  # 群成员数


class BotStatePayload(TypedDict):
    # 机器人在群内的状态；非白名单机器人调用可能返回错误码 11253（无权限）
    member_openid: str
    joined_at: str  # RFC3339 字符串
    allow_proactive_msg: bool  # 是否允许主动消息
    recv_msg_setting: str  # 消息接收设置
    member_role: str  # 机器人在群内的角色
