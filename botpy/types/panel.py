# -*- coding: utf-8 -*-
from typing import TypedDict, List, Optional


class PanelItemPayload(TypedDict):
    name: str  # 元素名称，最多 14 个字符，约 7 个中文汉字
    desc: str  # 元素描述，最多 30 个字符，约 15 个中文汉字
    type: str  # 元素类型: "command"（指令）| "link"（链接跳转）
    only_admin: bool  # 是否仅管理员可操作，true 时仅频道/群管理员可点击
    link: Optional[str]  # 跳转链接 URL，仅 type="link" 时有效


class PanelPayload(TypedDict):
    items: List[PanelItemPayload]  # 面板元素列表，最多 20 个
    remark: str  # 面板备注，最多 255 个字符，不对用户展示
    version: int  # 面板版本号，创建时填 1


class PanelRecordPayload(TypedDict):
    panel_id: str  # 面板 ID
    scope: str  # 生效场景: "c2c"（单聊）| "group"（群聊）| "channel"（文字子频道）| "dm"（频道私信）
    target_type: str  # 生效对象: "all"（全部）| "specific"（指定对象）
    panel: PanelPayload  # 面板配置内容
    created_at: str  # 创建时间，ISO8601 格式
    updated_at: str  # 更新时间，ISO8601 格式
    version: int  # 面板版本号


class PanelListPayload(TypedDict):
    records: List[PanelRecordPayload]  # 面板记录列表，按设置时间倒序排列
    next_cursor: str  # 下一页游标，首次请求时为空串，后续传入上次响应的值
    is_end: bool  # 是否已到末尾，true 表示无更多数据


class PanelCreatePayload(TypedDict):
    scope: str  # 生效场景，可选值: c2c（单聊）/ group（群聊）/ channel（文字子频道）/ dm（频道私信）
    target_type: str  # 作用范围，可选值: all（全部）/ specific（指定对象）；仅 c2c/group 支持 specific，channel/dm 只能传 all
    user_openids: List[str]  # 用户 openid 列表，仅 c2c + target_type=specific 时有效，最多 20 个
    group_openids: List[str]  # 群 openid 列表，仅 group + target_type=specific 时有效，最多 20 个
    panel: PanelPayload  # 面板配置内容，定义面板中展示的指令和链接项


class PanelCreateResponsePayload(TypedDict):
    panel_id: str  # 新创建的面板 ID，后续修改/删除/查询详情均需使用此 ID


class PanelItemDetailPayload(TypedDict):
    name: str  # 元素名称，最多 14 个字符，约 7 个中文汉字
    desc: str  # 元素描述，最多 30 个字符，约 15 个中文汉字
    type: str  # 元素类型: "command"（指令）| "link"（链接跳转）
    only_admin: bool  # 是否仅管理员可操作，true 时仅频道/群管理员可点击
    link: str  # 跳转链接 URL，仅 type="link" 时有效，必须以 https:// 开头


class PanelDetailPayload(TypedDict):
    items: List[PanelItemDetailPayload]  # 面板元素列表，最多 20 个
    remark: str  # 面板备注，最多 255 个字符，不对用户展示
    version: int  # 当前版本号


class PanelDetailResponsePayload(TypedDict):
    panel_id: str  # 面板 ID
    scope: str  # 生效场景: "c2c"（单聊）| "group"（群聊）| "channel"（文字子频道）| "dm"（频道私信）
    target_type: str  # 作用范围: "all"（全局配置）| "specific"（指定用户/群生效），仅 c2c/group 场景可能为 specific
    panel: PanelDetailPayload  # 面板配置内容
    created_at: str  # 面板创建时间，RFC3339 格式（如 2024-01-15T10:30:00Z）
    updated_at: str  # 面板更新时间，RFC3339 格式（如 2024-01-15T10:30:00Z）
    version: int  # 面板版本号
    user_openids: List[str]  # 关联的用户 openid 列表，仅 c2c + target_type=specific 时返回，最多 1000 条
    group_openids: List[str]  # 关联的群 openid 列表，仅 group + target_type=specific 时返回，最多 1000 条


class PanelUpdateResponsePayload(TypedDict):
    version: int  # 本次修改后的面板版本号


class PanelAssociationUpdatePayload(TypedDict):
    operation: str  # 操作类型: "add"（添加关联）| "delete"（删除关联）
    openids: List[str]  # 要添加/删除的 openid 列表，c2c 场景为用户 openid，group 场景为群 openid，最多 1000 个
