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

        # 1) 查询群禁言状态（群级规则 + 禁言中的成员）
        setting = await self.api.get_restrict_chat_setting(group_openid=group_openid)
        _log.info(f"全员禁言模式: {setting['global_rule'].get('mode')}")
        for m in setting["members"]:
            _log.info(f"禁言中: {m['member_openid']} {m['username']} 到期 {m['mute_expire_at']}")

        target_openid = "要操作的成员openid"
        # 2) 设置成员禁言（单次最多 20 个；mute_expire_at 为 RFC3339，最大 30 天）
        await self.api.set_restrict_chat_setting(
            group_openid=group_openid,
            members=[{"op": "add", "member_openid": target_openid, "mute_expire_at": "2026-12-31T23:59:59+08:00"}],
        )

        # 3) 解除禁言（op=del，mute_expire_at 传空串表示立即解除）
        await self.api.set_restrict_chat_setting(
            group_openid=group_openid,
            members=[{"op": "del", "member_openid": target_openid, "mute_expire_at": ""}],
        )

        # 4) 群黑名单：查询
        blacklist = await self.api.get_group_blacklist(group_openid=group_openid)
        _log.info(f"黑名单用户: {blacklist['users']}")

        # 5) 群黑名单：加入/移出（op=add/del，member_openids 单次最多 20 个）
        await self.api.update_group_blacklist(group_openid=group_openid, op="add", member_openids=[target_openid])


if __name__ == "__main__":
    intents = botpy.Intents(public_messages=True)
    client = MyClient(intents=intents)
    client.run(appid=test_config["appid"], secret=test_config["secret"])
