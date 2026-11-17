# 更新日志

本文件由 `pyproject.toml` 的 `[project.urls].Changelog` 引用。

## 2.0.6

发布日期：2026-11-17

对齐官方 API v2 于 2026-10-21 ~ 2026-11-16 期间新增的能力。

### 新增接口
- `BotAPI.get_user_info`（`GET /v2/users/{user_openid}/info`）：获取用户基本信息，返回 `username` / `avatar` / `union_openid` / `allow_proactive_msg`（官方 11-16）
- 素材管理（官方 10-21）：`prepare_media_image`（`POST /v2/media-images/prepare`）、`complete_media_image`（`POST /v2/media-images/complete`）、`get_media_images`（`GET /v2/media-images`）、`delete_media_image`（`DELETE /v2/media-images/{image_id}/delete`），并封装高层辅助 `upload_media_image`（读文件 → 计算 MD5/SHA1 → prepare → PUT 直传 → complete，返回可直接写入 Markdown 的 `qqbot-media://` 引用）

### 消息能力
- 图文卡片消息（官方 10-28）：`post_group_message` / `post_c2c_message` 新增 `card` 参数（`MessageCard` / `MessageCardContent`，`msg_type=8`，卡片类型 `tuwen`），`GroupMessageType` 新增 `card = 8`
- 群聊 @全体成员（官方 10-26）：新增常量 `message.AT_ALL = "<qqbot-at-everyone />"`，可拼进群文本/Markdown 内容（需为群管理员，每群每天限 1 次）

### 事件字段
- 单聊消息 `C2CMessage.author`：新增 `username` / `avatar` / `id` / `bot` / `union_openid`（官方 11-16，此前仅有 `user_openid`）
- 群消息 `GroupMessage.author`：新增 `member_nickname`（群内昵称）/ `avatar`（头像）/ `user_openid`（官方 11-16）
- `union_group_openid`（跨应用关联群 openid，官方 11-16）：新增到 `GroupMessage`、`GroupManageEvent`（进群/退群等）、`GroupMemberEvent`（成员增减）、`GroupInfoPayload`（`get_group_info` 响应）

### 新增类型
- `botpy/types/user.py`：`UserInfoPayload`
- `botpy/types/message.py`：`MessageCard` / `MessageCardContent`、`AT_ALL` 常量、`MediaImagePrepareResult` / `MediaImageUploadResult` / `MediaImageInfo` / `MediaImageListPayload`

### 内部改动
- `_put_presigned` 新增可选 `headers` 参数并返回 COS 的 ETag（去引号），供素材上传完成登记使用；原有分片上传调用不受影响

### 示例
- 新增 `examples/demo_api_v2_2026.py`，覆盖用户基本信息、图文卡片、@全体与素材图片上传

### 影响提示
- 打包产物名为 `qq_botpy_community-2.0.6-py3-none-any.whl`。若消费方固定了旧文件名（`...-2.0.5-...`），需同步更新。

## 2.0.5

发布日期：2026-10-19

### 新增接口（对齐官方 API v2）
- C2C：`BotAPI.stream_c2c_message`（流式发送单聊消息 `POST /v2/users/{openid}/stream_messages`）、`BotAPI.recall_c2c_message`（撤回单聊消息 `DELETE /v2/users/{openid}/messages/{message_id}`）
- 富媒体分片上传：`upload_group_media_prepare` / `upload_group_media_part_finish` / `upload_c2c_media_prepare` / `upload_c2c_media_part_finish`，并封装高层辅助 `upload_group_media` / `upload_c2c_media`（自动 prepare→分片 PUT→part_finish→合并）
- `BotAPI.generate_url_link`（生成分享链接 `POST /v2/generate_url_link`）
- 群成员：`get_group_members`、`get_group_member`、`batch_remove_group_members`
- 入群申请与审批策略：`get_join_request_list`、`approval_join_request`、`create_join_approval_strategy`、`get_join_approval_strategies`、`update_join_approval_strategy`、`execute_join_approval_strategy`、`update_join_approval_strategy_whitelist`、`delete_join_approval_strategy`
- 群黑名单：`get_group_blacklist`、`update_group_blacklist`
- 群禁言/限聊：`get_restrict_chat_setting`、`set_restrict_chat_setting`
- `post_group_file` / `post_c2c_file` 新增可选参数 `upload_id`，用于分片上传完成后的合并

### 新增事件
- `SUBSCRIBE_MESSAGE_STATUS`（订阅消息授权状态变更，Intent 归属 `public_messages`）：`connection.py` 新增 `parse_subscribe_message_status`，`manage.py` 新增 `SubscribeMessageStatusEvent`

### 新增类型
- `botpy/types/message.py`：`StreamMessage` / `StreamMessageExtInfo`、`UploadPart` / `UploadConfig` / `UploadPrepareResult`
- `botpy/types/group.py`：`GroupMemberPayload` / `GroupMemberListPayload` / `BatchRemoveMembersPayload`、`JoinRequest` / `JoinRequestListPayload` / `JoinApprovalStrategy` 系列 / `WhitelistUsersPayload`、`BlacklistUser` / `GroupBlacklistPayload` / `MemberBlacklistOpPayload`、`MuteScheduleRule` / `MuteRecurringRule` / `GlobalMuteRule` / `MemberMuteState` / `RestrictChatSettingPayload` / `SetMemberMuteState`

### 修正
- 修复 `post_message` / `post_dms` / `patch_guild_message` / `post_group_message` / `post_c2c_message` / `post_group_file` / `post_c2c_file` 的 `payload = locals()` 反模式：此前会把路径参数（`channel_id`/`group_openid`/`openid`/`guild_id`）与文件句柄泄漏进请求体，并发送大量 `null` 可选字段；改为显式构造请求体并过滤未传字段
- `post_c2c_file` 与 `post_group_file` 参数对齐：`url` 改为可选并新增 `file_data`（本地 Base64 直传），保持向后兼容
- 移除 `botpy/api.py` 中错位的 `# 菜单接口` 无效注释

### 示例
- 新增 `examples/demo_menu.py`、`demo_panel.py`、`demo_group_member.py`、`demo_group_join.py`、`demo_group_mute.py`、`demo_c2c_recall_stream.py`、`demo_media_upload.py`

### 说明
- `get_ws_url` 仍使用 `GET /gateway/bot`：该端点返回 `url`/`shards`/`session_start_limit`，`Client` 的分片逻辑依赖后两者；官方 `GET /gateway`（通用 WSS 接入点）仅返回 `url`，不适用于当前分片实现，故保持不变。

## 2.0.4

发布日期：2026-10-18

### 新增
- `BotAPI.get_bot_state`：获取机器人在指定群内的状态（`GET /v2/groups/{group_openid}/bot_state`）
- `botpy/types/group.py`：新增 `GroupInfoPayload`、`BotStatePayload` 两个类型定义

### 修正
- `BotAPI.get_group_info` 返回类型收窄为 `GroupInfoPayload`
- `put_panel_target` 文档修正：`op` 取值为 `add` / `del`（此前误写为 `delete`；传 `delete` 会被平台返回 `40030017 操作类型不合法`）
- 文档 `docs/api_v2_menu_panel.md`：示例中不存在的 `put_panel_associations` 改为实际方法 `put_panel_target`
- 文档 `docs/事件监听.md`：音频上下麦事件名由 `on_audio_on_mic` / `on_audio_off_mic` 修正为 `on_on_mic` / `on_off_mic`；开放论坛段的错误代码示例（原为上一段音频示例的重复粘贴）重写；补充此前缺失的群 / C2C 消息事件与管理事件

### 打包与工程化
- **移除 `setup.py`**：`pyproject.toml`（PEP 621）成为打包元数据的唯一权威源，消除双份元数据冲突
  （原先 `setup.py` 的 `name` 为 `qq-botpy`、`version` 取自环境变量 `VERSION_NAME`，未设置时打包会失败）
- 移除 `README.rst`（仅被 `setup.py` 读取）、`requirements.txt`（与 `pyproject.toml` 依赖冲突，且仓库无 `.pre-commit-config.yaml` 配套）
- 移除失效配置 `.orange-ci.yml`（腾讯内部 CI，镜像停留在 Python 3.7）、`.flake8`（被 `setup.cfg` 抢占的死配置）
- `requires-python` 明确为 `>=3.10`（代码中已使用 PEP 604 语法）
- `license` 改用 SPDX 字符串写法并配套 `license-files`
- APScheduler 改为可选依赖 `pip install qq-botpy-community[apscheduler]`，不再强制所有使用者安装
- CI：`.github/workflows/python-publish.yml` 的 `checkout` 升级到 v4、`setup-python` 升级到 v5，构建固定 Python 3.10

### 影响提示
- 打包产物名为 `qq_botpy_community-2.0.4-py3-none-any.whl`。若消费方固定了旧文件名（`...-2.0.3-...`），需同步更新。
- 本地若仍有脚本使用 `python setup.py ...`，请改为 `python -m build`。

## 2.0.3

- 支持群全量信息
- 新增字段：昵称、`isbot`、群角色、`union_openid` 等
- 获取群信息接口（企业可用）
- 菜单与面板相关接口
- 支持撤回群消息
- 支持直接发送本地 base64 文件
- 修复日志格式设置无效、`msg_seq` 类型错误、按钮回调参数等问题

## 说明

2.0.1 / 2.0.2 为社区分支早期版本，未提供逐条记录。本仓库自 2.0.4 起维护本文件。
