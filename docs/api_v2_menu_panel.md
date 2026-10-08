# 自定义菜单与指令面板 API

## 一、菜单：查询 + 修改

------------

```python
class MyClient(botpy.Client):
    async def on_at_message_create(self, message):
        # 1. 查询当前菜单
        menu = await self.api.get_menu()
        print(f"当前有 {len(menu['items'])} 个菜单项")
        for item in menu["items"]:
            print(f"  - {item['name']} ({item['type']})")

        # 2. 修改菜单（全量覆盖！先 get 再改再写回）
        menu["items"].append({
            "name": "新菜单",
            "type": "send_message",
            "send_message": "/hello"
        })
        await self.api.put_menu(menu)
        # 或者直接传一个新菜单（会覆盖原有全部）
        await self.api.put_menu({
            "items": [
                {
                    "name": "帮助",
                    "type": "send_message",
                    "send_message": "/help"
                },
                {
                    "name": "跳转",
                    "type": "link",
                    "link": "https://qq.com"
                },
                {
                    "name": "更多",
                    "type": "menu",
                    "sub_menu_items": [
                        {"name": "关于", "type": "send_message", "send_message": "/about"},
                        {"name": "设置", "type": "send_message", "send_message": "/setting"}
                    ]
                }
            ]
        })
```

> ⚠️ **`put_menu` 是全量覆盖**：你传什么，线上就是什么。要保留原有菜单，务必先 `get_menu()` 拿到再改再回写。

---

##二、指令面板：完整增删改查

-------------

### 1. 创建面板（c2c 全局）

```python
class MyClient(botpy.Client):
    async def on_at_message_create(self, message):
        # 创建一个 c2c 全局面板
        resp = await self.api.post_panel(
            scope="c2c",
            panel_data={
                "items": [
                    {
                        "type": "command",
                        "name": "天气",
                        "desc": "查询天气",
                        "only_admin": False
                    },
                    {
                        "type": "link",
                        "name": "官网",
                        "link": "https://qq.com",
                        "only_admin": False
                    }
                ],
                "remark": "主面板",
                "version": 1
            }
        )
        panel_id = resp["panel_id"]
        print(f"创建成功，panel_id={panel_id}")
```

### 2. 创建面板（group 指定群）

```python
# 创建一个 group 指定群面板
        # group_openid 从事件里拿，比如 message.group_openid
        resp = await self.api.post_panel(
            scope="group",
            target_type="specific",
            group_openids=["group_openid_001", "group_openid_002"],
            panel_data={
                "items": [
                    {
                        "type": "command",
                        "name": "群签到",
                        "desc": "每日签到",
                        "only_admin": False
                    }
                ],
                "remark": "群签到面板",
                "version": 1
            }
        )
```

### 3. 查询面板列表（翻页）

```python
# 分页拉取 c2c 场景所有面板
        cursor = ""
        while True:
            result = await self.api.get_panels(scope="c2c", cursor=cursor, limit=50)
            for record in result["records"]:
                print(f"面板ID: {record['panel_id']}, 备注: {record['panel']['remark']}")
            if result["is_end"]:
                break
            cursor = result["next_cursor"]
```

### 4. 查询面板详情

```python
detail = await self.api.get_panel_detail(panel_id="p_xxx")
        print(f"场景: {detail['scope']}")
        print(f"版本: {detail['version']}")
        for item in detail["panel"]["items"]:
            if item["type"] == "command":
                print(f"  指令: {item['name']} - {item['desc']}")
            elif item["type"] == "link":
                print(f"  链接: {item['name']} -> {item['link']}")
        # 如果是 specific 面板，看关联对象
        if detail["target_type"] == "specific":
            if detail["scope"] == "c2c":
                print(f"关联用户: {detail['user_openids']}")
            elif detail["scope"] == "group":
                print(f"关联群: {detail['group_openids']}")
```

### 5. 修改面板

```python
# 先查详情拿 version
        detail = await self.api.get_panel_detail(panel_id="p_xxx")
        # 修改面板元素（全量覆盖 items 和 remark，不影响关联对象）
        update_resp = await self.api.put_panel(
            "p_xxx",
            {
                "items": [
                    {
                        "type": "command",
                        "name": "新指令",
                        "desc": "新增的指令",
                        "only_admin": True
                    }
                ],
                "remark": "更新后的面板",
                "version": detail["version"]
            }
        )
        print(f"修改后版本号: {update_resp['version']}")
```

### 6. 删除面板

```python
await self.api.delete_panel(panel_id="p_xxx")
        print("面板已删除")
```

### 7. 修改面板关联对象

方法名是 `put_panel_target`，参数是 `op`（取值 `"add"` / `"del"`）与 `user_openids` / `group_openids`。

> 注意：`op` 的删除操作取值是 **`"del"`**，不是 `"delete"`；传 `"delete"` 会被平台返回 `40030017 操作类型不合法`。
> `channel` 和 `dm` 场景为全局配置，不支持此操作。

```python
# 给 c2c 面板添加关联用户
await self.api.put_panel_target(
    panel_id="p_xxx",
    op="add",
    user_openids=["user_openid_1", "user_openid_2"],
)

# 删除群面板里的某个群关联
await self.api.put_panel_target(
    panel_id="p_yyy",
    op="del",
    group_openids=["group_openid_1"],
)
```

---

## 三、在 `on_ready` 里批量初始化（常见用法）

---------------------------

```python
class MyClient(botpy.Client):
    async def on_ready(self):
        """机器人启动时，确保菜单和面板存在"""
        # 设置默认菜单
        await self.api.put_menu({
            "items": [
                {"name": "帮助", "type": "send_message", "send_message": "/help"}
            ]
        })

        # 查一下是否已有面板，没有就创建一个
        result = await self.api.get_panels(scope="c2c")
        if not result["records"]:
            await self.api.post_panel(
                scope="c2c",
                panel_data={
                    "items": [
                        {"type": "command", "name": "开始", "desc": "开始使用", "only_admin": False}
                    ],
                    "remark": "默认面板",
                    "version": 1
                }
            )
        print("菜单和面板初始化完成")
```

---

## 四、几个必踩的坑（重点看）

-------------

| 坑                            | 说明                                                             |
| ----------------------------- | ---------------------------------------------------------------- |
| **`put_menu` 全量覆盖**​       | 传什么是什么，原来的菜单会没。要保留就先 `get_menu()` 再改再写回 |
| **`put_panel` 也是全量覆盖**​  | items 和 remark 被整体替换，但**已关联的用户/群不会丢**​          |
| **channel/dm 只能全局**​       | `target_type` 只能传 `"all"`，传 `"specific"` 会报错 40030012    |
| **specific 只支持 c2c/group**​ | 关联用户用 `user_openids`，关联群用 `group_openids`              |
| **openid 不是 QQ 号**​         | 要用事件里给的 `user_openid` / `group_openid`，不是数字 QQ 号    |
| **菜单只生效于 C2C**​          | `put_menu` 设置的菜单只在单聊场景出现，群聊/频道不显示           |
| **所有方法都是 async**​        | 必须在 `async def` 里 `await`，不能在同步函数里直接调            |

---

## 五、错误码处理示例

---------

```python
from botpy.exceptions import BotAPIError  # 假设 SDK 有这个异常类

class MyClient(botpy.Client):
    async def on_at_message_create(self, message):
        try:
            await self.api.put_menu({...})
        except BotAPIError as e:
            if e.code == 40030006:
                print("面板不存在")
            elif e.code == 40030008:
                print("链接必须以 https:// 开头")
            elif e.code == 40030013:
                print("面板数量超限（最多 20 个）")
            else:
                print(f"其他错误: {e.code} - {e.message}")
```

> 💡 如果 SDK 没抛出结构化异常，错误码会从 `self.api.xxx()` 的返回值或 HTTP 异常里拿到，具体看你 SDK 的 `BotHttp` 实现。
