from typing import List, TypedDict, Union


class GroupInfoPayload(TypedDict):
    group_openid: str
    group_name: str
    group_finger_memo: str  # 群简介
    group_class_text: str  # 群分类
    group_tags: List[str]  # 群标签，无标签时可能为空列表
    group_member_num: int  # 群成员数
    union_group_openid: str  # 跨应用关联群 openid，绑定第三方应用时有效（官方 2026-11-16 新增）


class BotStatePayload(TypedDict):
    # 机器人在群内的状态；非白名单机器人调用可能返回错误码 11253（无权限）
    member_openid: str
    joined_at: str  # RFC3339 字符串
    allow_proactive_msg: bool  # 是否允许主动消息
    recv_msg_setting: str  # 消息接收设置
    member_role: str  # 机器人在群内的角色


class GroupMemberPayload(TypedDict):
    member_openid: str  # 成员 OpenID
    username: str  # 用户昵称
    member_role: str  # 群成员角色：member 普通成员 / owner 群主 / admin 管理员
    bot: bool  # 是否机器人
    joined_at: str  # 入群时间戳（RFC3339）
    union_openid: str  # 用户在应用/开放平台下的统一标识（如有）


class GroupMemberListPayload(TypedDict):
    members: List[GroupMemberPayload]  # 成员列表，每次最多返回 30 条
    next_cursor: str  # 下一页游标，空串表示已到末页


class BatchRemoveMembersPayload(TypedDict):
    remove_members_result: str  # 成功时返回 "success"
    add_to_member_blacklist_fail_openids: List[str]  # 拉黑失败的 openid


class JoinRequestReviewQA(TypedDict, total=False):
    question: str  # 管理员设置的问题
    answer: str  # 申请人填写的答案


class JoinRequestVerifyInfo(TypedDict, total=False):
    method: str  # 入群验证方式：verify_message / admin_review_qa
    verify_message: str  # 验证消息内容；仅 method=verify_message 时可能携带
    review_qa_list: List[JoinRequestReviewQA]  # 问答列表；仅 method=admin_review_qa 时可能携带


class JoinRequest(TypedDict):
    join_request_id: str  # 申请 ID，需要在审批接口回传
    risk_tips: str  # 安全提示语
    union_openid: str  # 用户在应用/开放平台下的统一标识（如有）
    member_openid: str  # 申请人 openid
    username: str  # 申请人昵称
    apply_at: str  # 申请时间戳（RFC3339）
    apply_source: str  # 申请来源：self_apply 主动申请 / invited 被邀请
    invited_by: str  # 邀请人 openid（apply_source=invited 时有效）
    bot: bool  # 是否为机器人账号
    verify_info: JoinRequestVerifyInfo  # 用户入群验证方式


class JoinRequestListPayload(TypedDict):
    list: List[JoinRequest]  # 入群申请列表
    next_cursor: str  # 下一页游标，空串表示已到末页


class JoinApprovalStrategy(TypedDict, total=False):
    strategy_id: str
    group_openids: List[str]  # 关联的群 openid 列表（创建时使用 group_openids 时返回）
    group_ids: List[Union[int, str]]  # 关联的 QQ 群号列表（创建时使用 group_ids 时返回）
    whitelist_user_count: int  # 白名单号码数量（估算）
    is_enable: str  # on 启用 / off 关闭
    expire_at: str  # 过期时间（RFC3339）
    created_at: str  # 创建时间（RFC3339）
    updated_at: str  # 最近更新时间（RFC3339）
    remark: str  # 策略备注


class JoinApprovalStrategyListPayload(TypedDict):
    strategies: List[JoinApprovalStrategy]  # 生效中的策略列表
    next_cursor: str  # 下一页游标，空串表示已到末页


class JoinApprovalStrategyCreatePayload(TypedDict):
    strategy_id: str  # 服务端生成的策略 ID
    is_enable: str  # on 启用 / off 关闭
    expire_at: str  # 过期时间（RFC3339）


class JoinApprovalStrategyUpdatePayload(TypedDict):
    is_enable: str  # on 启用 / off 关闭
    expire_at: str  # 过期时间（RFC3339）


class WhitelistUsersPayload(TypedDict):
    strategy_id: str  # 策略 ID
    whitelist_user_count: int  # 操作后策略当前白名单号码数（估算）
    updated_at: str  # 策略更新时间（RFC3339）


class BlacklistUser(TypedDict):
    union_openid: str  # 用户在应用/开放平台下的统一标识（如有）
    member_openid: str  # 用户 openid
    username: str  # 用户昵称
    banned_at: str  # 拉黑时间戳（RFC3339）
    bot: bool  # 是否为机器人账号


class GroupBlacklistPayload(TypedDict):
    users: List[BlacklistUser]  # 黑名单用户列表
    next_cursor: str  # 下一页游标，空串表示已到末页


class MemberBlacklistOpPayload(TypedDict):
    fail_openids: List[str]  # op=add 拉黑失败 / op=del 移出失败的 openid


class MuteScheduleRule(TypedDict, total=False):
    task_id: str  # 定时禁言任务 ID
    start_at: str  # 禁言开始时间（RFC3339）
    end_at: str  # 禁言结束时间（RFC3339）
    enabled: bool  # 此规则是否启用


class MuteRecurringRule(TypedDict, total=False):
    task_id: str  # 周期禁言规则 ID
    weekdays: List[int]  # 生效星期几，1~7（1=周一，7=周日），可多选
    start_time: str  # 时段开始时间，HH:mm（北京时间）
    end_time: str  # 时段结束时间，HH:mm；小于 start_time 表示跨天到次日
    enabled: bool  # 此规则是否启用


class GlobalMuteRule(TypedDict, total=False):
    mode: str  # 全员禁言模式：none 未开启 / always 始终禁言 / schedule 定时禁言
    schedule_rules: List[MuteScheduleRule]  # 定时禁言规则列表
    recurring_rules: List[MuteRecurringRule]  # 周期禁言规则列表


class MemberMuteState(TypedDict):
    member_openid: str  # 被禁言成员的 openid
    mute_expire_at: str  # 禁言到期时间（RFC3339）
    username: str  # 被禁言成员的昵称
    union_openid: str  # 用户在应用/开放平台下的统一标识（如有）


class RestrictChatSettingPayload(TypedDict):
    global_rule: GlobalMuteRule  # 群级禁言规则（全员禁言配置）
    members: List[MemberMuteState]  # 当前处于禁言中的用户列表（不含已过期）


class SetMemberMuteState(TypedDict, total=False):
    op: str  # add 增加禁言 / update 更新到期时间 / del 解除禁言
    member_openid: str  # 被禁言成员的 openid
    mute_expire_at: str  # 禁言到期时间（RFC3339）；op=del 可传空串立即解除
