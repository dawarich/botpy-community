# -*- coding: utf-8 -*-
from typing import TypedDict, List, Optional


class SwitchPayload(TypedDict):
    switch_id: str  # 开关唯一标识


class SubMenuItemPayload(TypedDict):
    name: str  # 子菜单名称，最多 14 个字符
    type: str  # 子菜单类型: "send_message"（发送消息）| "link"（跳转链接），不支持 "menu"
    send_message: Optional[str]  # 点击后发送的消息内容，仅 type="send_message" 时有效
    link: Optional[str]  # 跳转链接，仅 type="link" 时有效，必须以 https:// 开头


class MenuItemPayload(TypedDict):
    name: str  # 菜单按钮名称，最多 10 个字符
    type: str  # 菜单类型: "switch" | "send_message" | "link" | "menu"
    sub_menu_items: Optional[List[SubMenuItemPayload]]  # 子菜单列表，仅 type="menu" 时有效，最多 5 个
    send_message: Optional[str]  # 点击后发送的消息内容，仅 type="send_message" 时有效
    link: Optional[str]  # 跳转链接，仅 type="link" 时有效，必须以 https:// 开头
    switch: Optional[SwitchPayload]  # 开关配置，仅 type="switch" 时有效


class MenuPayload(TypedDict):
    items: List[MenuItemPayload]  # 菜单项列表，最多 10 个
