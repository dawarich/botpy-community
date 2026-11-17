<div align="center">

![botpy](https://socialify.git.ci/tencent-connect/botpy/image?description=1&font=Source%20Code%20Pro&forks=1&issues=1&language=1&logo=https%3A%2F%2Fgithub.com%2Ftencent-connect%2Fbot-docs%2Fblob%2Fmain%2Fdocs%2F.vuepress%2Fpublic%2Ffavicon-64px.png%3Fraw%3Dtrue&owner=1&pattern=Circuit%20Board&pulls=1&stargazers=1&theme=Light)

[![Language](https://img.shields.io/badge/language-python-green.svg?style=plastic)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-orange.svg?style=plastic)](https://github.com/dawarich/botpy-community/blob/main/LICENSE)
![Python](https://img.shields.io/badge/python-3.10+-blue)
![PyPI](https://img.shields.io/pypi/v/qq-botpy-community)

_✨ 基于 [机器人开放平台API](https://bot.q.qq.com/wiki/develop/api/) 实现的机器人框架 ✨_

_✨ 为开发者提供一个易使用、开发效率高的开发框架 ✨_

> 本仓库是 `tencent-connect/botpy` 的**社区维护分支**（上游自 2024-03 起停止维护）。
> PyPI 包名为 **`qq-botpy-community`**，请务必与已停维护的 `qq-botpy` 区分。

[文档](https://bot.q.qq.com/wiki/develop/pythonsdk/)
·
[下载](https://github.com/dawarich/botpy-community/tags)
·
[安装](https://pypi.org/project/qq-botpy-community/)
·
[更新日志](./CHANGELOG.md)

</div>

## 准备工作

### 安装

```bash
pip install qq-botpy-community
```

更新包的话需要添加 `--upgrade` `兼容版本：python3.10+`

如果需要使用 `botpy.ext.cog_apscheduler`（导入即启动调度器），需额外安装可选依赖：

```bash
pip install qq-botpy-community[apscheduler]
```

### 使用

需要使用的地方`import botpy`

```python
import botpy
```

## 版本更新说明

完整记录见 [CHANGELOG.md](./CHANGELOG.md)。

### v2.0.6
1. 对齐官方 2026-10-21 ~ 11-16 新增能力：`get_user_info` 获取用户基本信息，素材管理四接口（`prepare_media_image` / `complete_media_image` / `get_media_images` / `delete_media_image`）+ 高层辅助 `upload_media_image`（上传图片得 `qqbot-media://` 引用）
2. 图文卡片消息：`post_group_message` / `post_c2c_message` 新增 `card` 参数（`msg_type=8`，`GroupMessageType.card`）
3. 群聊 @全体：常量 `message.AT_ALL`（拼进文本/Markdown 内容，需群管理员、每群每天限 1 次）
4. 事件字段：单聊/群消息作者新增昵称与头像、群消息作者新增 `member_nickname`；`union_group_openid` 补进群消息、群管理、群成员事件与 `get_group_info`
5. 新增示例 `demo_api_v2_2026`

### v2.0.5
1. 对齐官方 API v2 补齐接口：C2C 流式消息与撤回、富媒体分片上传（`upload_group_media` / `upload_c2c_media`）、生成分享链接、群成员管理、入群申请与自动审批策略、群黑名单、群禁言/限聊
2. 新增事件 `SUBSCRIBE_MESSAGE_STATUS`（订阅消息授权状态变更，归属 `public_messages` 意图）
3. 修复 `post_message` / `post_dms` / `post_group_message` / `post_c2c_message` 等 7 个方法的 `payload = locals()` 反模式，避免把路径参数与大量 `null` 泄漏进请求体
4. 新增示例：`demo_menu` / `demo_panel` / `demo_group_member` / `demo_group_join` / `demo_group_mute` / `demo_c2c_recall_stream` / `demo_media_upload`

### v2.0.4
1. 新增 `get_bot_state`：获取机器人在指定群内的状态
2. `get_group_info` 返回类型收窄为 `GroupInfoPayload`，新增 `types/group.py`
3. 修正 `put_panel_target` 文档：`op` 取值为 `add` / `del`（非 `delete`，否则平台返回 40030017）
4. 打包改造：移除与 `pyproject.toml` 冲突的 `setup.py` / `README.rst` / `requirements.txt`，PEP 621 成为唯一权威源
5. 明确 Python 版本底线为 **3.10+**（代码中已使用 PEP 604 语法）
6. 清理失效配置：`.orange-ci.yml`、`.flake8`；修正 README 与 docs 中的过期内容

### v2.0.3
1. 支持群全量信息
2. 添加一些新的的字段，昵称，isbot，群角色，union_openid（不知道干嘛）等
3. 获取群信息（企业可用）
4. 菜单和面板相关接口

## 使用方式

### 快速入门

#### 步骤1

通过继承实现`bot.Client`, 实现自己的机器人Client 

#### 步骤2

实现机器人相关事件的处理方法,如 `on_at_message_create`， 详细的事件监听列表，请参考 [事件监听.md](./docs/事件监听.md)

如下，是定义机器人被@的后自动回复:

```python
import botpy
from botpy.message import Message

class MyClient(botpy.Client):
    async def on_at_message_create(self, message: Message):
        await message.reply(content=f"机器人{self.robot.name}收到你的@消息了: {message.content}")
```

``注意:每个事件会下发具体的数据对象，如`message`相关事件是`message.Message`的对象 (部分事件透传了后台数据，暂未实现对象缓存)``

#### 步骤3

设置机器人需要监听的事件通道，并启动`client`

```python
import botpy
from botpy.message import Message

class MyClient(botpy.Client):
    async def on_at_message_create(self, message: Message):
        await self.api.post_message(channel_id=message.channel_id, content="content")

intents = botpy.Intents(public_guild_messages=True) 
client = MyClient(intents=intents)
client.run(appid="12345", secret="xxxx")
```

### 备注

也可以通过预设置的类型，设置需要监听的事件通道

```python
import botpy

intents = botpy.Intents.none()
intents.public_guild_messages=True
```

### 使用API

如果要使用`api`方法，可以参考如下方式:

```python
import botpy
from botpy.message import Message

class MyClient(botpy.Client):
    async def on_at_message_create(self, message: Message):
        await self.api.post_message(channel_id=message.channel_id, content="content")
```

## 示例机器人

[`examples`](./examples/) 目录下存放示例机器人，具体使用可参考[`Readme.md`](./examples/README.md) 

    examples/
    .
    ├── README.md
    ├── config.example.yaml          # 示例配置文件（需要修改为config.yaml）
    ├── resource/                    # 示例用到的静态资源（如本地图片）
    ├── demo_announce.py             # 机器人公告API使用示例
    ├── demo_api_permission.py       # 机器人授权查询API使用示例
    ├── demo_at_reply.py             # 机器人at被动回复async示例
    ├── demo_at_reply_ark.py         # 机器人at被动回复ark消息示例
    ├── demo_at_reply_embed.py       # 机器人at被动回复embed消息示例
    ├── demo_at_reply_command.py     # 机器人at被动使用Command指令装饰器回复消息示例
    ├── demo_at_reply_file_data.py   # 机器人at被动回复本地图片消息示例
    ├── demo_at_reply_keyboard.py    # 机器人at被动回复md带内嵌键盘的示例
    ├── demo_at_reply_markdown.py    # 机器人at被动回复md消息示例
    ├── demo_at_reply_reference.py   # 机器人at被动回复消息引用示例
    ├── demo_dms_reply.py            # 机器人私信被动回复示例
    ├── demo_get_reaction_users.py   # 机器人获取表情表态成员列表示例
    ├── demo_guild_member_event.py   # 机器人频道成员变化事件示例
    ├── demo_pins_message.py         # 机器人消息置顶示例
    ├── demo_recall.py               # 机器人消息撤回示例
    ├── demo_schedule.py             # 机器人日程相关示例
    ├── demo_group_reply_text.py     # 机器人群内发消息相关示例
    ├── demo_group_reply_file.py     # 机器人群内发富媒体消息相关示例
    ├── demo_group_manage_event.py   # 机器人群管理事件
    ├── demo_c2c_reply_text.py       # 机器人好友内发消息相关示例
    ├── demo_c2c_reply_file.py       # 机器人好友内发富媒体消息相关示例
    ├── demo_c2c_manage_event.py     # 机器人好友管理事件
    ├── demo_audio_or_live_channel_member.py   # 音视频/直播子频道成员进出事件
    ├── demo_open_forum_event.py     # 开放论坛事件对象

# 参与开发

## 环境配置

```bash
pip install -e .                   # 以可编辑模式安装，依赖取自 pyproject.toml
```

打包与发布（PEP 621，`pyproject.toml` 是唯一权威源，已移除 `setup.py`）：

### 构建

```bash
pip install build
python -m build            # 同时产出 wheel 与 sdist，输出到 dist/
python -m build --wheel    # 只产出 wheel
```

### 发布到 PyPI

```bash
pip install twine
python -m build
python -m twine upload dist/*
```

注意：PyPI 上的版本号不可覆盖，同一个 `version` 只能发布一次；若要先验证打包产物，可传到 TestPyPI：

```bash
python -m twine upload --repository testpypi dist/*
```

### 分发给 angélie-bot（私有路径，不走 PyPI）

```bash
python -m build --wheel
# 将 dist/qq_botpy_community-<version>-py3-none-any.whl 拷贝到
# angélie-bot/.plib/，并同步修改 angélie-bot/Dockerfile 中的 wheel 文件名
```

> 版本号写在 `pyproject.toml` 的 `version` 字段（当前 2.0.4）。每次发布前先确认该字段，避免与已部署版本失配。

代码风格：`flake8` 生效配置为 `setup.cfg`，`pylint` 生效配置为 `.pylintrc`。

## 单元测试

代码库提供 API 接口测试用例，位于 `tests` 目录中。如果需要自己运行，把 `tests/.test(demo).yaml` 复制为 `tests/.test.yaml` 并填入你自己的测试参数后即可启动测试（`tests/.test.yaml` 已被 `.gitignore` 忽略，不会提交）：

### 单测执行方法

先确保已安装 `pytest` ：

```bash
pip install pytest
```

然后在项目根目录下执行单测：

```bash
pytest
```


# 加入社区

欢迎扫码加入**QQ 频道开发者社区**。

![开发者社区](https://guild-1251316161.cos.ap-guangzhou.myqcloud.com/miniapp/icons/qq_guild_developer_doc.png)
