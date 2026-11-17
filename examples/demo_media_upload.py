# -*- coding: utf-8 -*-
import os

import botpy
from botpy import logging
from botpy.ext.cog_yaml import read
from botpy.message import GroupMessage

test_config = read(os.path.join(os.path.dirname(__file__), "config.yaml"))

_log = logging.get_logger()


class MyClient(botpy.Client):
    async def on_ready(self):
        _log.info(f"robot 「{self.robot.name}」 on_ready!")

    async def on_group_at_message_create(self, message: GroupMessage):
        # 大文件分片上传：内部自动完成 prepare -> 分片 PUT -> part_finish -> 合并，返回 Media
        media = await self.api.upload_group_media(
            group_openid=message.group_openid,
            file_type=1,  # 1 图片 / 2 视频 / 3 语音 / 4 文件
            file="/path/to/your/large_file.jpg",  # 支持本地路径、bytes 或文件对象
        )
        _log.info(f"上传完成: {media}")

        # 用返回的 Media 发送富媒体消息
        await self.api.post_group_message(
            group_openid=message.group_openid,
            msg_type=7,
            msg_id=message.id,
            media=media,
        )


if __name__ == "__main__":
    intents = botpy.Intents(public_messages=True)
    client = MyClient(intents=intents)
    client.run(appid=test_config["appid"], secret=test_config["secret"])
