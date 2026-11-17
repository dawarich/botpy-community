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

        # 1) 拉取入群申请列表
        result = await self.api.get_join_request_list(group_openid=group_openid)
        for req in result["list"]:
            _log.info(f"申请: {req['member_openid']} {req['username']} source={req['apply_source']}")
            # 2) 审批：op=approve 通过 / decline 拒绝
            await self.api.approval_join_request(
                group_openid=group_openid,
                member_openid=req["member_openid"],
                op="approve",
                join_request_id=req["join_request_id"],
            )

        # 3) 创建入群自动审批策略（group_openids 与 group_ids 二选一）
        strategy = await self.api.create_join_approval_strategy(
            group_openids=[group_openid], is_enable="on", remark="示例策略"
        )
        strategy_id = strategy["strategy_id"]
        _log.info(f"已创建策略: {strategy_id}")

        # 4) 维护策略白名单（QQ 号码，字符串形式，单次最多 10000 个）
        await self.api.update_join_approval_strategy_whitelist(
            strategy_id=strategy_id, op="add", whitelist_users=["1234567"]
        )

        # 5) 查询策略列表
        strategies = await self.api.get_join_approval_strategies()
        _log.info(f"策略列表: {strategies}")

        # 6) 修改策略（如关闭）
        await self.api.update_join_approval_strategy(strategy_id=strategy_id, is_enable="off")

        # 7) 执行策略（异步全量扫描，约 10 分钟完成）
        await self.api.execute_join_approval_strategy(strategy_id=strategy_id)

        # 8) 删除策略
        await self.api.delete_join_approval_strategy(strategy_id=strategy_id)


if __name__ == "__main__":
    intents = botpy.Intents(public_messages=True)
    client = MyClient(intents=intents)
    client.run(appid=test_config["appid"], secret=test_config["secret"])
