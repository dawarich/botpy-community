# -*- coding: utf-8 -*-
import os

import botpy
from botpy import logging
from botpy.ext.cog_yaml import read
from botpy.message import C2CMessage

test_config = read(os.path.join(os.path.dirname(__file__), "config.yaml"))

_log = logging.get_logger()


class MyClient(botpy.Client):
    async def on_ready(self):
        _log.info(f"robot 「{self.robot.name}」 on_ready!")

    async def on_c2c_message_create(self, message: C2CMessage):
        openid = message.author.user_openid

        # 1) 先发一条普通文本消息
        sent = await self.api.post_c2c_message(
            openid=openid, msg_type=0, content="这条消息稍后会被撤回", msg_id=message.id
        )
        # 2) 撤回该消息（发送超过 2 分钟不可撤回）
        await self.api.recall_c2c_message(openid=openid, message_id=sent["id"])

        # 3) 流式发送：分片推送，最后一片 input_state=10 表示生成结束
        stream_msg_id = None
        chunks = ["你好，", "这是", "流式消息"]
        for index, chunk in enumerate(chunks):
            resp = await self.api.stream_c2c_message(
                openid=openid,
                content_raw=chunk,
                content_type="text",
                input_mode="append",
                input_state=10 if index == len(chunks) - 1 else 1,
                index=index,
                stream_msg_id=stream_msg_id,
                msg_id=message.id if index == 0 else None,
            )
            # 首条返回的 id 作为 stream_msg_id 供后续分片携带
            stream_msg_id = resp["id"]


if __name__ == "__main__":
    intents = botpy.Intents(public_messages=True)
    client = MyClient(intents=intents)
    client.run(appid=test_config["appid"], secret=test_config["secret"])
