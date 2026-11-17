# -*- coding: utf-8 -*-
"""官方 API v2 2026 年新增能力示例（2.0.6）。

覆盖：
- 获取用户基本信息 get_user_info
- 图文卡片消息 post_group_message(card=...)
- 群聊 @全体成员 message.AT_ALL
- 素材图片上传 upload_media_image（qqbot-media:// 引用）
"""
import os

import botpy
from botpy import logging
from botpy.ext.cog_yaml import read
from botpy.message import GroupMessage, C2CMessage
from botpy.types import message

test_config = read(os.path.join(os.path.dirname(__file__), "config.yaml"))

_log = logging.get_logger()


class MyClient(botpy.Client):
    async def on_ready(self):
        _log.info(f"robot 「{self.robot.name}」 on_ready!")

    async def on_group_at_message_create(self, message_: GroupMessage):
        openid = message_.group_openid

        # 1. 读取发送者昵称/头像（官方 11-16 新增字段）
        _log.info(f"发送者: {message_.author.member_nickname} / {message_.author.avatar}")
        _log.info(f"群统一标识: {message_.union_group_openid}")

        # 2. 获取用户基本信息（用作者在事件里的 openid）
        user_info = await self.api.get_user_info(user_openid=message_.author.member_openid)
        _log.info(f"用户信息: {user_info['username']}, 允许主动消息={user_info['allow_proactive_msg']}")

        # 3. 发送图文卡片消息（msg_type=8）
        await self.api.post_group_message(
            group_openid=openid,
            msg_id=message_.id,
            msg_type=8,
            card={
                "type": "tuwen",
                "content": {
                    "title": "iPhone 17 Pro 正式发布",
                    "description": "全新 A20 芯片 / 钛金属机身",
                    "url": "https://news.qq.com/example",
                    "pic_url": "https://inews.gtimg.com/example.jpg",
                },
            },
        )

        # 4. 群聊 @全体成员（需机器人为群管理员，每群每天仅 1 次）
        await self.api.post_group_message(
            group_openid=openid,
            content=f"大家注意 {message.AT_ALL}",
        )

        # 5. 上传图片素材并在 Markdown 中引用
        result = await self.api.upload_media_image(
            file="/path/to/your/chart.png",
            content_type="image/png",
        )
        await self.api.post_group_message(
            group_openid=openid,
            msg_type=2,
            markdown={"content": f"![走势图 #600px #400px]({result['url']})"},
        )

    async def on_c2c_message_create(self, message_: C2CMessage):
        # 单聊事件也带上了昵称与头像
        _log.info(f"单聊发送者: {message_.author.username} / {message_.author.avatar}")


if __name__ == "__main__":
    intents = botpy.Intents(public_messages=True)
    client = MyClient(intents=intents)
    client.run(appid=test_config["appid"], secret=test_config["secret"])
