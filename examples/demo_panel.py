# -*- coding: utf-8 -*-
import os

import botpy
from botpy import logging
from botpy.ext.cog_yaml import read

test_config = read(os.path.join(os.path.dirname(__file__), "config.yaml"))

_log = logging.get_logger()


class MyClient(botpy.Client):
    async def on_ready(self):
        _log.info(f"robot 「{self.robot.name}」 on_ready!")

        # 1) 创建一个 C2C 指令面板（scope: c2c/group/channel/dm）
        panel = {
            "items": [
                {"name": "签到", "desc": "每日签到领奖励", "type": "command", "only_admin": False},
                {"name": "官网", "desc": "前往官方网站", "type": "link", "only_admin": False, "link": "https://qq.com"},
            ],
            "remark": "示例面板",
            "version": 1,
        }
        created = await self.api.post_panel(scope="c2c", panel=panel)
        panel_id = created["panel_id"]
        _log.info(f"已创建面板: {panel_id}")

        # 2) 查询面板列表（分页）
        panels = await self.api.get_panels(scope="c2c")
        _log.info(f"面板列表: {panels}")

        # 3) 查询面板详情
        detail = await self.api.get_panel_detail(panel_id=panel_id)
        _log.info(f"面板详情: {detail}")

        # 4) 修改面板内容（覆盖 items 与 remark）
        detail["panel"]["remark"] = "示例面板-已更新"
        updated = await self.api.put_panel(panel_id=panel_id, panel_data=detail["panel"])
        _log.info(f"面板已更新，返回: {updated}")

        # 5) 删除面板
        await self.api.delete_panel(panel_id=panel_id)
        _log.info("面板已删除")


if __name__ == "__main__":
    intents = botpy.Intents(public_messages=True)
    client = MyClient(intents=intents)
    client.run(appid=test_config["appid"], secret=test_config["secret"])
