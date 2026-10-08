# 更新日志

本文件由 `pyproject.toml` 的 `[project.urls].Changelog` 引用。

## 2.0.4

发布日期：2026-10-08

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
