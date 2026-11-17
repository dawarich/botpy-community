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

        # 1) 获取当前全局自定义菜单配置
        menu = await self.api.get_menu()
        _log.info(f"当前菜单配置: {menu}")

        # 2) 全量覆盖式修改全局自定义菜单（仅 C2C 场景生效，频率限制 5 QPM）
        new_menu = {
            "items": [
                {"name": "帮助", "type": "send_message", "send_message": "/help"},
                {"name": "官网", "type": "link", "link": "https://qq.com"},
                {
                    "name": "更多",
                    "type": "menu",
                    "sub_menu_items": [
                        {"name": "设置", "type": "send_message", "send_message": "/settings"},
                    ],
                },
            ]
        }
        await self.api.put_menu(menu=new_menu)
        _log.info("菜单已更新")


if __name__ == "__main__":
    intents = botpy.Intents(public_messages=True)
    client = MyClient(intents=intents)
    client.run(appid=test_config["appid"], secret=test_config["secret"])
