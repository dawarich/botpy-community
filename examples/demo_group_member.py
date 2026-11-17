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
        group_openid = message.group_openid

        # 1) 拉取群成员列表（游标分页，每次最多 30 条；该能力为白名单内邀）
        result = await self.api.get_group_members(group_openid=group_openid)
        members = result["members"]
        _log.info(f"群成员数(本页): {len(members)}, next_cursor={result['next_cursor']}")
        for m in members:
            _log.info(f"  {m['member_openid']} {m['username']} role={m['member_role']}")

        # 2) 获取单个成员详情
        if members:
            detail = await self.api.get_group_member(
                group_openid=group_openid, member_openid=members[0]["member_openid"]
            )
            _log.info(f"成员详情: {detail}")

        # 3) 批量移除成员（单次最多 20 个；可按需打开）
        # res = await self.api.batch_remove_group_members(
        #     group_openid=group_openid,
        #     member_openids=["要移除的成员openid"],
        #     add_to_member_blacklist=False,
        # )
        # _log.info(f"批量移除结果: {res}")


if __name__ == "__main__":
    intents = botpy.Intents(public_messages=True)
    client = MyClient(intents=intents)
    client.run(appid=test_config["appid"], secret=test_config["secret"])
