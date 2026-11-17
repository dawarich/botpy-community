# -*- coding: utf-8 -*-
import os

import botpy
from botpy import logging
from botpy.ext.cog_yaml import read
from botpy.group_member import GroupMemberEvent, GroupJoinRequestEvent

test_config = read(os.path.join(os.path.dirname(__file__), "config.yaml"))

_log = logging.get_logger()


class MyClient(botpy.Client):
    async def on_group_member_add(self, event: GroupMemberEvent):
        _log.info("群成员加入：" + str(event))

    async def on_group_member_remove(self, event: GroupMemberEvent):
        _log.info("群成员退出：" + str(event))

    async def on_group_join_request(self, event: GroupJoinRequestEvent):
        _log.info("用户申请加群：" + str(event))


if __name__ == "__main__":
    # 通过 kwargs，设置需要监听的事件通道
    intents = botpy.Intents(group_member_event=True)
    client = MyClient(intents=intents)
    client.run(appid=test_config["appid"], secret=test_config["secret"])
