# -*- coding: utf-8 -*-

# 异步api

import asyncio
import hashlib
import os
from io import BufferedReader
from typing import Any, List, Union, BinaryIO, Dict, Optional, Callable

import aiohttp

from .flags import Permission
from .http import BotHttp, Route
from .types import (
    guild,
    user,
    channel,
    message,
    audio,
    announce,
    permission,
    schedule,
    emoji,
    pins_message,
    reaction,
    forum, menu as menu_type, panel as panel_type, group as group_type,
)


class BotAPI:
    """
    机器人相关的API接口类

    使用注意:
        - 如果要直接使用api，可以通过client的内部成员变量，通过`self.api.xx`来使用
        - 设置超时时间: Client(timeout=5)
        - API当前返回的所有自定义类型数据为字典数据，通过TypedDict进行类型提示
    """

    def __init__(self, http: BotHttp):
        """
        Args:
          http (BotHttp): 用于发送请求的 http 客户端。
        """
        self._http = http

    # 频道相关接口
    async def get_guild(self, guild_id: str) -> guild.GuildPayload:
        """
        获取频道信息。

        Args:
          guild_id (str): 频道ID（一般从事件中获取相关的ID信息）

        Returns:
          GuildPayload (字典数据)
        """
        route = Route("GET", "/guilds/{guild_id}", guild_id=guild_id)
        return await self._http.request(route)

    # 频道身份组相关接口
    async def get_guild_roles(self, guild_id: str) -> guild.GuildRoles:
        """
        获取频道身份组列表

        Args:
          guild_id (str): 频道ID。

        Returns:
          GuildRolesPayload
        """
        route = Route("GET", "/guilds/{guild_id}/roles", guild_id=guild_id)
        return await self._http.request(route)

    async def create_guild_role(self, guild_id: str, **fields: Any) -> guild.GuildRole:
        """
        创建频道身份组

        Args:
          guild_id (str): 在其中创建角色的频道ID。

        Kwargs（fields）:
          name (str): 名称(非必填)
          color (int): ARGB 的 HEX 十六进制颜色值转换后的十进制数值(非必填)
          hoist (int): 在成员列表中单独展示: 0-否, 1-是(非必填)

        Returns:
          class:GuildRole
        """
        route = Route("POST", "/guilds/{guild_id}/roles", guild_id=guild_id)
        return await self._http.request(route, json=fields)

    async def update_guild_role(self, guild_id: str, role_id: str, **fields: Any) -> guild.GuildRole:
        """
        修改频道身份组

        Args:
          guild_id (str): 在其中创建角色的公会 ID。
          role_id (str): 您要修改的角色的 ID。

        Kwargs（fields）:
          name (str): 名称(非必填)
          color (int): ARGB 的 HEX 十六进制颜色值转换后的十进制数值(非必填)
          hoist (int): 在成员列表中单独展示: 0-否, 1-是(非必填)

        Returns:
          class:GuildRole
        """
        route = Route("PATCH", "/guilds/{guild_id}/roles/{role_id}", guild_id=guild_id, role_id=role_id)
        return await self._http.request(route, json=fields)

    async def delete_guild_role(self, guild_id: str, role_id: str) -> str:
        """
        删除频道身份组

        Args:
          guild_id (str): 频道 ID。
          role_id (str): 身份组 ID。

        Returns:
          成功执行返回`None`。
        """
        route = Route("DELETE", "/guilds/{guild_id}/roles/{role_id}", guild_id=guild_id, role_id=role_id)
        return await self._http.request(route)

    async def create_guild_role_member(
            self,
            guild_id: str,
            role_id: str,
            user_id: str,
            channel_id: str = None,
    ) -> str:
        """
        增加频道身份组成员。

        Args:
          guild_id (str): 频道 ID。
          role_id (str): 身份组 ID。
          user_id (str): 要添加到角色的用户的用户 ID。
          channel_id (str): 您要在其中创建角色的频道的 ID。如果要删除的身份组ID是5-子频道管理员，需要增加channel对象来指定具体是哪个子频道

        Returns:
          成功执行返回`None`。
        """
        payload = {"channel": {"id": channel_id}}

        route = Route(
            "PUT",
            "/guilds/{guild_id}/members/{user_id}/roles/{role_id}",
            guild_id=guild_id,
            user_id=user_id,
            role_id=role_id,
        )
        return await self._http.request(route, json=payload)

    async def delete_guild_role_member(self, guild_id: str, role_id: str, user_id: str, channel_id: str = None) -> str:
        """
        删除频道身份组成员。

        Args:
          guild_id (str): 频道 ID。
          role_id (str): 身份组 ID。
          user_id (str): 用户的标识。
          channel_id (str): 您要从中删除角色的子频道的 ID。
            如果要删除的身份组ID是5-子频道管理员，需要增加channel对象来指定具体是哪个子频道

        Returns:
          成功执行返回`None`。
        """
        payload = {"channel": {"id": channel_id}}

        route = Route(
            "DELETE",
            "/guilds/{guild_id}/members/{user_id}/roles/{role_id}",
            guild_id=guild_id,
            user_id=user_id,
            role_id=role_id,
        )
        return await self._http.request(route, json=payload)

    # 成员相关接口，添加成员到用户组等
    async def get_guild_member(self, guild_id: str, user_id: str) -> user.Member:
        """
        获取频道指定成员。

        Args:
          guild_id (str): 频道 ID。
          user_id (str): 用户 ID（一般从事件消息中获取。

        Returns:
          user.Member
        """
        route = Route(
            "GET",
            "/guilds/{guild_id}/members/{user_id}",
            guild_id=guild_id,
            user_id=user_id,
        )
        return await self._http.request(route)

    async def get_delete_member(
            self,
            guild_id: str,
            user_id: str,
            add_blacklist: bool = False,
            delete_history_msg_days: int = 0,
    ) -> str:
        """
        删除频道成员

        Args:
          guild_id (str): 频道ID
          user_id (str): 用户ID
          add_blacklist (bool): 是否同时添加黑名单
          delete_history_msg_days (int): 用于撤回该成员的消息，可以指定撤回消息的时间范围

        Returns:
          成功执行返回`None`。成功执行返回空字符串
        """
        # 注：消息撤回时间范围仅支持固定的天数：3，7，15，30。 特殊的时间范围：-1: 撤回全部消息。默认值为0不撤回任何消息。
        if delete_history_msg_days not in (3, 7, 15, 30, 0, -1):
            delete_history_msg_days = 0
        payload = {"add_blacklist": add_blacklist, "delete_history_msg_days": delete_history_msg_days}
        route = Route(
            "DELETE",
            "/guilds/{guild_id}/members/{user_id}",
            guild_id=guild_id,
            user_id=user_id,
        )
        return await self._http.request(route, json=payload)

    async def get_guild_members(self, guild_id: str, after: str = "0", limit: int = 1) -> List[user.Member]:
        """
        获取成员列表。

        注意:该接口为私域机器人权限, 需要在管理端申请权限

        Args:
          guild_id (str): 频道 ID。
          after (str): 上一批用户中最后一个用户的ID。如果这是第一个请求，请使用 0。. Defaults to 0
          limit (int): 分页大小，1-400。成员较多的频道尽量使用较大的limit值，以减少请求数。. Defaults to 1

        Returns:
          user.Member 对象的列表。
        """
        params = {"after": after, "limit": limit}

        route = Route(
            "GET",
            "/guilds/{guild_id}/members",
            guild_id=guild_id,
        )
        return await self._http.request(route, params=params)

    async def get_guild_role_members(
            self, guild_id: str, role_id: str, start_index: str = "0", limit: int = 1
    ) -> Dict[str, Union[List[user.Member], str]]:
        """
        获取频道身份组成员列表。

        注意:该接口为私域机器人权限, 需要在管理端申请权限

        Args:
          guild_id (str): 频道 ID。
          role_id (str): 身份组 ID。
          start_index (str): 将上一次回包中next填入， 如果是第一次请求填 0，默认为 0。. Defaults to 0
          limit (int): 分页大小，1-400。成员较多的频道尽量使用较大的limit值，以减少请求数。. Defaults to 1

        Returns:
          Dict[str, Union[List[user.Member], str]]
        """
        params = {"start_index": start_index, "limit": limit}

        route = Route(
            "GET",
            "/guilds/{guild_id}/roles/{role_id}/members",
            guild_id=guild_id,
            role_id=role_id,
        )
        return await self._http.request(route, params=params)

    async def get_voice_members(self, channel_id: str) -> List[user.Member]:
        """
        返回语音频道中的成员列表（暂未开放，内部测试使用）

        注意:
          公域机器人暂不支持申请，仅私域机器人可用，选择私域机器人后默认开通。
          注意: 开通后需要先将机器人从频道移除，然后重新添加，方可生效。

        Args:
          channel_id (str): 要获取其语音成员的频道的 ID。查询的子频道不是语音子频道，返回的status code为400

        Returns:
          user.Member 对象的列表。
        """
        route = Route("GET", "/channels/{channel_id}/voice/members", channel_id=channel_id)
        return await self._http.request(route)

    # 子频道相关接口
    async def get_channel(self, channel_id: str) -> channel.ChannelPayload:
        """
        获取频道信息

        Args:
          channel_id (str): 子频道 ID。

        Returns:
          channel.Channel
        """
        route = Route(
            "GET",
            "/channels/{channel_id}",
            channel_id=channel_id,
        )
        return await self._http.request(route)

    async def get_channels(self, guild_id: str) -> List[channel.ChannelPayload]:
        """
        获取频道下的子频道列表

        Args:
          guild_id (str): 频道 ID。

        Returns:
          List[channel.Channel]
        """
        route = Route(
            "GET",
            "/guilds/{guild_id}/channels",
            guild_id=guild_id,
        )
        return await self._http.request(route)

    async def create_channel(
            self, guild_id: str, name: str, type: channel.ChannelType, sub_type: channel.ChannelSubType, **fields
    ) -> channel.ChannelPayload:
        """
        创建子频道

        Args:
          guild_id (str): 频道 ID。
          name (str): 子频道名。
          type (channel.ChannelType): 子频道类型
          sub_type (channel.ChannelSubType): 子频道子类型

        Kwargs（fields）:
          position (int): 排序，非必填
          parent_id (str): 否,分组 ID
          private_type (int): 子频道私密类型 PrivateType
          private_user_ids (List[str]): 子频道私密类型成员 ID
          speak_permission (int): 子频道发言权限 SpeakPermission
          application_id (str): 应用类型子频道 AppID，仅应用子频道需要该字段

        Returns:
          通道对象。
        """
        payload = {
            "name": name,
            "type": int(type),
            "subtype": int(sub_type),
        }
        valid_keys = (
            "position",
            "parent_id",
            "private_type",
            "private_user_ids",
            "speak_permission",
            "application_id",
        )
        payload.update({k: v for k, v in fields.items() if k in valid_keys and v})
        route = Route("POST", "/guilds/{guild_id}/channels", guild_id=guild_id)
        return await self._http.request(route, json=payload)

    async def update_channel(self, channel_id: str, **fields) -> channel.ChannelPayload:
        """
        更新子频道。

        Args:
          channel_id (str): 要修改的子频道ID。

        Kwargs:
          name	            string	子频道名
          position	        int	    排序
          parent_id	        string	分组 id
          private_type	    int	    子频道私密类型 PrivateType
          speak_permission	int	    子频道发言权限 SpeakPermission

        Returns:Dict:
          channel.Channel
        """
        route = Route("PATCH", "/channels/{channel_id}", channel_id=channel_id)
        return await self._http.request(route, json=fields)

    async def delete_channel(self, channel_id: str) -> channel.ChannelPayload:
        """
        删除子频道

        Args:
          channel_id (str): 要删除的子频道 ID。

        Returns:Dict:
          删除后的channel.Channel
        """
        route = Route("DELETE", "/channels/{channel_id}", channel_id=channel_id)
        return await self._http.request(route)

    # 子频道权限相关接口
    async def get_channel_user_permissions(self, channel_id: str, user_id: str) -> channel.ChannelPermissions:
        """
        获取指定子频道用户的权限。

        Args:
          channel_id (str): 子频道 ID。
          user_id (str): 用户 ID。

        Returns:Dict
          channel.ChannelPermissions
        """
        route = Route(
            "GET", "/channels/{channel_id}/members/{user_id}/permissions", channel_id=channel_id, user_id=user_id
        )
        return await self._http.request(route)

    async def update_channel_user_permissions(
            self, channel_id: str, user_id: str, add: Permission = None, remove: Permission = None
    ) -> str:
        """
        修改指定子频道用户的权限。

        Args:
          channel_id (str): 子频道 ID。
          user_id (str): 您要更改其权限的用户的用户 ID。
          add (Permission): 添加到用户的权限。使用示例：`add = Permission(view_permission=True)`
          remove (Permission): 删除的权限类型，示例：`remove = Permission(view_permission=True,manager_permission=True)`

        Returns:
          成功执行返回`None`。
        """
        payload = {"add": str(add.value) if add else None, "remove": str(remove.value) if remove else None}

        route = Route(
            "PUT", "/channels/{channel_id}/members/{user_id}/permissions", channel_id=channel_id, user_id=user_id
        )
        return await self._http.request(route, json=payload)

    async def get_channel_role_permissions(self, channel_id: str, role_id: str) -> channel.ChannelPermissions:
        """
        获取指定子频道身份组的权限。

        Args:
          channel_id (str): 您要获取权限的子频道的 ID。
          role_id (str): 您要编辑的身份组 ID。

        Returns:Dict
          channel.ChannelPermissions 的字典数据
        """
        route = Route(
            "GET", "/channels/{channel_id}/roles/{role_id}/permissions", channel_id=channel_id, role_id=role_id
        )
        return await self._http.request(route)

    async def update_channel_role_permissions(
            self, channel_id: str, role_id: str, add: Permission = None, remove: Permission = None
    ) -> str:
        """
        修改指定子频道身份组的权限

        Args:
          channel_id (str): 您要更改权限的子频道的 ID。
          role_id (str): 要修改的身份组 ID。
          add (Permission):  添加的权限类型，示例：添加可读权限，`add = Permission(view_permission=True)`
          remove (Permission):  删除的权限类型，示例：删除可读和发言权限, `remove = Permission(view_permission=True,speak_permission=True)`

        Returns:
          成功执行返回`None`。
        """
        payload = {"add": str(add.value) if add else None, "remove": str(remove.value) if remove else None}

        route = Route(
            "PUT", "/channels/{channel_id}/roles/{role_id}/permissions", channel_id=channel_id, role_id=role_id
        )
        return await self._http.request(route, json=payload)

    # 消息
    async def get_message(self, channel_id: str, message_id: str) -> message.MessagePayload:
        """
        获取指定消息。

        Args:
          channel_id (str): 您要从中获取消息的子频道的 ID。
          message_id (str): 要删除的消息的 ID。

        Returns:
          一个消息字典对象。
        """
        route = Route(
            "GET", "/channels/{channel_id}/messages/{message_id}", channel_id=channel_id, message_id=message_id
        )
        return await self._http.request(route)

    async def post_message(
            self,
            channel_id: str,
            content: str = None,
            embed: message.Embed = None,
            ark: message.Ark = None,
            message_reference: message.Reference = None,
            image: str = None,
            file_image: Union[bytes, BinaryIO, str] = None,
            msg_id: str = None,
            event_id: str = None,
            markdown: message.MarkdownPayload = None,
            keyboard: message.Keyboard = None,
    ) -> message.Message:
        """
        发送消息。

        注意:
        - 要求操作人在该子频道具有发送消息的权限。
        - 发送成功之后，会触发一个创建消息的事件。
        - 被动回复消息有效期为 5 分钟
        - 主动推送消息每日每个子频道限 2 条
        - 发送消息接口要求机器人接口需要链接到websocket gateway 上保持在线状态

        Args:
          channel_id (str): 您要将消息发送到的子频道的 ID。
          content (str): 消息的文本内容。
          embed (message.Embed): embed 消息，一种特殊的 ark
          ark (message.Ark): ark 模版消息
          message_reference (message.Reference): 对消息的引用。
          image (str): 要发送的图像的 URL。
          file_image (bytes): 要发送的本地图像的本地路径或数据。
          msg_id (str): 您要回复的消息的 ID。您可以从 AT_CREATE_MESSAGE 事件中获取此 ID。
          event_id (str): 您要回复的消息的事件 ID。
          markdown (message.MarkdownPayload): markdown 消息
          keyboard (message.Keyboard): keyboard 消息

        Returns:
          message.Message: 一个消息字典对象。
        """
        if isinstance(file_image, BufferedReader):
            file_image = file_image.read()
        elif isinstance(file_image, str):
            with open(file_image, "rb") as img:
                file_image = img.read()
        # 显式构造请求体：避免 locals() 把路径参数(channel_id)与文件句柄(img)泄漏进 body，同时过滤未传的可选参数
        payload = {
            k: v
            for k, v in {
                "content": content,
                "embed": embed,
                "ark": ark,
                "message_reference": message_reference,
                "image": image,
                "file_image": file_image,
                "msg_id": msg_id,
                "event_id": event_id,
                "markdown": markdown,
                "keyboard": keyboard,
            }.items()
            if v is not None
        }
        route = Route("POST", "/channels/{channel_id}/messages", channel_id=channel_id)
        return await self._http.request(route, json=payload)

    async def recall_message(self, channel_id: str, message_id: str, hidetip: bool = False) -> str:
        """
        撤回消息。

        注意:
          管理员可以撤回普通成员的消息
          频道主可以撤回所有人的消息

        Args:
          channel_id (str): 您要将消息发送到的频道的 ID。
          message_id (str): 要撤回的消息的 ID。
          hidetip (bool): 是否隐藏撤回提示小灰条。. Defaults to False

        Returns:
          成功执行返回`None`。
        """
        params = {"hidetip": str(hidetip).lower()}

        route = Route(
            "DELETE",
            "/channels/{channel_id}/messages/{message_id}",
            channel_id=channel_id,
            message_id=message_id,
        )
        return await self._http.request(route, params=params)

    async def recall_group_message(self, group_openid: str, message_id: str) -> str:
        """
        撤回群消息。

        用于撤回机器人发送在当前群 group_openid 的消息 message_id，发送超出2分钟的消息不可撤回

        Args:
          group_openid (str): 群聊的 openid
          message_id (str): 要撤回的消息的 ID。

        Returns:
          成功执行返回`None`。
        """
        route = Route(
            "DELETE",
            "/v2/groups/{group_openid}/messages/{message_id}",
            group_openid=group_openid,
            message_id=message_id,
        )
        return await self._http.request(route)

    async def post_keyboard_message(
            self,
            channel_id: str,
            keyboard: message.KeyboardPayload = None,
            markdown: message.MarkdownPayload = None,
    ) -> message.Message:
        """
        `post_keyboard_message` 使用内联键盘发送消息

        Args:
          channel_id (str): 您要将消息发送到的频道的 ID。
          keyboard (message.KeyboardPayload): keyboard 消息的构建参数
          markdown (message.MarkdownPayload): markdown 消息的构建参数。

        Returns:
          一个消息的字典数据对象。
        """
        payload = {"keyboard": keyboard, "markdown": markdown}
        route = Route(
            "POST",
            "/channels/{channel_id}/messages",
            channel_id=channel_id,
        )
        return await self._http.request(route, json=payload)

    async def on_interaction_result(self, interaction_id: str, code: int):
        """
        `on_interaction_result` 消息按钮回调结果

        Args:
          interaction_id (str): 消息按钮回调事件的 ID。
          code (int): 回调结果 0 成功，1 操作失败，2 操作频繁，3 重复操作，4 没有权限，5 仅管理员操作

        Returns:
          无
        """
        payload = {"code": code}
        route = Route(
            "PUT",
            "/interactions/{id}",
            id=interaction_id,
        )
        return await self._http.request(route, json=payload)

    async def patch_guild_message(
            self,
            channel_id: str,
            patch_msg_id: str,
            msg_id: str = None,
            event_id: str = None,
            markdown: message.MarkdownPayload = None,
            keyboard: message.KeyboardPayload = message.KeyboardPayload(content={}),
    ) -> message.Message:
        """
        修改频道markdown消息，需要先申请权限。

        Args:
          channel_id (str): 您要将消息发送到的频道的 ID。
          patch_msg_id (str): 需要修改的消息id。
          msg_id (str): 您要回复的消息的 ID。您可以从 AT_CREATE_MESSAGE 事件中获取此 ID。
          event_id (str): 您要回复的消息的事件 ID。
          markdown (message.MarkdownPayload): markdown 消息的构建参数。
          keyboard (message.KeyboardPayload): keyboard 消息的构建参数

        Returns:
          message.Message: 一个消息字典对象。
        """
        # 显式构造请求体：避免 locals() 把路径参数(channel_id/patch_msg_id)泄漏进 body，同时过滤未传的可选参数
        payload = {
            k: v
            for k, v in {
                "msg_id": msg_id,
                "event_id": event_id,
                "markdown": markdown,
                "keyboard": keyboard,
            }.items()
            if v is not None
        }
        route = Route(
            "PATCH",
            "/channels/{channel_id}/messages/{patch_msg_id}",
            channel_id=channel_id,
            patch_msg_id=patch_msg_id,
        )
        return await self._http.request(route, json=payload)

    # 私信消息
    async def create_dms(self, guild_id: str, user_id: str) -> message.DmsPayload:
        """
        创建私信会话。


        Args:
          guild_id (str): 您要将私信消息的来源频道 ID。
          user_id (str): 你要发送私信的用户 ID

        Returns:
          message.DmsPayload: 一个私信会话的字典对象。
        """
        # 创建私信频道
        payload = {"recipient_id": user_id, "source_guild_id": guild_id}
        route = Route("POST", "/users/@me/dms")
        return await self._http.request(route, json=payload)

    async def post_dms(
            self,
            guild_id: str,
            content: str = None,
            embed: message.Embed = None,
            ark: message.Ark = None,
            message_reference: message.Reference = None,
            image: str = None,
            file_image: Union[bytes, BinaryIO, str] = None,
            msg_id: str = None,
            event_id: str = None,
            markdown: message.MarkdownPayload = None,
            keyboard: message.Keyboard = None,
    ) -> message.Message:
        """
        发送私信。

        注意:
        - 要求操作人在该子频道具有发送消息的权限。
        - 发送成功之后，会触发一个创建消息的事件。
        - 被动回复消息有效期为 5 分钟
        - 主动推送消息每日每个子频道限 2 条
        - 发送消息接口要求机器人接口需要链接到websocket gateway 上保持在线状态

        Args:
          guild_id (str): 您要将私信会话的 ID, 从`create_dms`的返回可以获取。
          content (str): 消息的文本内容。
          embed (message.Embed): embed 消息，一种特殊的 ark
          ark (message.Ark): ark 模版消息
          message_reference (message.Reference): 对消息的引用。
          image (str): 要发送的图像的 URL。
          file_image (bytes): 本地图片
          msg_id (str): 您要回复的消息的 ID。您可以从 AT_CREATE_MESSAGE 事件中获取此 ID。
          event_id (str): 您要回复的消息的事件 ID。
          markdown (message.MarkdownPayload): markdown 消息
          keyboard (message.Keyboard): keyboard 消息

        Returns:
          message.Message: 一个消息字典对象。
        """
        if isinstance(file_image, BufferedReader):
            file_image = file_image.read()
        elif isinstance(file_image, str):
            with open(file_image, "rb") as img:
                file_image = img.read()
        # 显式构造请求体：避免 locals() 把路径参数(guild_id)与文件句柄(img)泄漏进 body，同时过滤未传的可选参数
        payload = {
            k: v
            for k, v in {
                "content": content,
                "embed": embed,
                "ark": ark,
                "message_reference": message_reference,
                "image": image,
                "file_image": file_image,
                "msg_id": msg_id,
                "event_id": event_id,
                "markdown": markdown,
                "keyboard": keyboard,
            }.items()
            if v is not None
        }
        route = Route("POST", "/dms/{guild_id}/messages", guild_id=guild_id)
        return await self._http.request(route, json=payload)

    # 音频接口
    async def update_audio(self, channel_id: str, audio_control: audio.AudioControl) -> str:
        """
        音频控制

        用于控制子频道 channel_id 下的音频。
        音频接口：仅限音频类机器人才能使用，后续会根据机器人类型自动开通接口权限，现如需调用，需联系平台申请权限。

        Args:
          channel_id (str): 要将音频发布到的频道的 ID。
          audio_control (audio.AudioControl): 音频.AudioControl 字典类型数据

        Returns:
          一个字符串
        """

        payload = audio_control
        route = Route("POST", "/channels/{channel_id}/audio", channel_id=channel_id)
        return await self._http.request(route, json=payload)

    async def on_microphone(self, channel_id) -> str:
        """
        机器人在 channel_id 对应的语音子频道上麦。

        注意:
          音频接口：仅限音频类机器人才能使用，后续会根据机器人类型自动开通接口权限，现如需调用，需联系平台申请权限。

        Args:
          channel_id: 子频道 ID。

        Returns:
          成功执行返回`None`。成功执行返回空字符串
        """
        route = Route("PUT", "/channels/{channel_id}/mic", channel_id=channel_id)
        return await self._http.request(route)

    async def off_microphone(self, channel_id) -> str:
        """
        机器人在 channel_id 对应的语音子频道下麦。

        注意:
          音频接口：仅限音频类机器人才能使用，后续会根据机器人类型自动开通接口权限，现如需调用，需联系平台申请权限。

        Args:
          channel_id: 子频道 ID。

        Returns:
          成功执行返回`None`。成功执行返回空字符串
        """
        route = Route("DELETE", "/channels/{channel_id}/mic", channel_id=channel_id)
        return await self._http.request(route)

    # 用户相关接口
    async def me(self) -> user.User:
        """
        它返回当前用户的信息。

        Returns:
          一个用户对象。字典类型数据
        """
        route = Route("GET", "/users/@me")
        return await self._http.request(route)

    async def me_guilds(self, guild_id: str = None, limit: int = 100, desc: bool = False) -> List[guild.GuildPayload]:
        """
        它返回当前用户已加入的 Guild 对象列表。

        Args:
          guild_id (str): 列表的起始频道 ID。
          limit (int): 返回的最大频道数（1-100）。. Defaults to 100
          desc (bool): 如果为 True，则列表将按频道 ID 往前的数据并反序返回。. Defaults to False

        Returns:
          频道列表。
        """
        params = {"limit": limit}
        if desc and guild_id:
            params["before"] = guild_id
        elif guild_id:
            params["after"] = guild_id

        route = Route("GET", "/users/@me/guilds")
        return await self._http.request(route, params=params)

    async def generate_url_link(self, callback_data: str = None) -> dict:
        """
        生成机器人分享链接。

        用于邀请用户添加机器人为好友，支持自定义参数透传。
        注意: 接口频率限制: 50 QPS。

        Args:
          callback_data (str): 回传给机器人后台的数据（最长 32 字符）。

        Returns:
          dict: 形如 ``{"data": {"url": "..."}}``，通过 ``["data"]["url"]`` 获取分享链接。
        """
        payload = {}
        if callback_data is not None:
            payload["callback_data"] = callback_data
        route = Route("POST", "/v2/generate_url_link")
        return await self._http.request(route, json=payload)

    # WebsocketAPI
    async def get_ws_url(self):
        """
        返回机器人的 websocket URL

        Returns:
          url字典数据。通过 `data['url']` 获取
        """
        route = Route("GET", "/gateway/bot")
        return await self._http.request(route)

    # 禁言接口
    async def mute_all(self, guild_id: str, mute_end_timestamp: str = None, mute_seconds: str = None) -> str:
        """
        使频道中的所有成员禁言。

        用于将频道的全体成员（非管理员）禁言。
        需要使用的 token 对应的用户具备管理员权限。如果是机器人，要求被添加为管理员。

        Args:
          guild_id (str): 要禁言的频道 ID。
          mute_end_timestamp (str): 禁言结束的时间。该值是自 1970 年 1 月 1 日 00:00:00 UTC 以来经过的毫秒数。
          mute_seconds (str): 禁言的秒数。两个字段二选一，默认以 mute_end_timestamp 为准

        Returns:
          成功执行返回`None`。
        """
        payload = {
            "mute_end_timestamp": mute_end_timestamp,
            "mute_seconds": mute_seconds,
        }
        route = Route("PATCH", "/guilds/{guild_id}/mute", guild_id=guild_id)
        return await self._http.request(route, json=payload)

    async def cancel_mute_all(self, guild_id: str) -> str:
        """
        取消频道中所有成员的禁言。

        Args:
          guild_id (str): 要取消禁言的频道 ID。

        Returns:
          成功执行返回`None`。
        """
        payload = {
            "mute_end_timestamp": "0",
            "mute_seconds": "0",
        }
        route = Route("PATCH", "/guilds/{guild_id}/mute", guild_id=guild_id)
        return await self._http.request(route, json=payload)

    async def mute_member(
            self, guild_id: str, user_id: str, mute_end_timestamp: str = None, mute_seconds: str = None
    ) -> str:
        """
        使频道中的指定成员禁言。

        用于将频道的指定成员（非管理员）禁言。
        需要使用的 token 对应的用户具备管理员权限。如果是机器人，要求被添加为管理员。

        Args:
          guild_id (str): 要禁言的频道 ID。
          user_id (str): 要禁言的成员 ID
          mute_end_timestamp (str): 禁言结束的时间。该值是自 1970 年 1 月 1 日 00:00:00 UTC 以来经过的毫秒数。
          mute_seconds (str): 禁言的秒数。两个字段二选一，默认以 mute_end_timestamp 为准

        Returns:
          成功执行返回`None`。
        """
        payload = {
            "mute_end_timestamp": mute_end_timestamp,
            "mute_seconds": mute_seconds,
        }
        route = Route("PATCH", "/guilds/{guild_id}/members/{user_id}/mute", guild_id=guild_id, user_id=user_id)
        return await self._http.request(route, json=payload)

    async def mute_multi_member(
            self, guild_id: str, user_ids: List[str], mute_end_timestamp: str = None, mute_seconds: str = None
    ) -> str:
        """
        使频道中的多个成员禁言

        Args:
          guild_id (str): 将用户禁言的频道 ID。
          user_ids (List[str]): 要禁言的用户 ID 列表。
          mute_end_timestamp (str): 禁言结束的时间。该值是自 1970 年 1 月 1 日 00:00:00 UTC 以来经过的毫秒数。
          mute_seconds (str): 将用户禁言的秒数。两个字段二选一，默认以 mute_end_timestamp 为准

        Returns:
          成功执行返回`None`。
        """
        payload = {
            "mute_end_timestamp": mute_end_timestamp,
            "mute_seconds": mute_seconds,
            "user_ids": user_ids,
        }
        route = Route("PATCH", "/guilds/{guild_id}/mute", guild_id=guild_id)
        return await self._http.request(route, json=payload)

    async def cancel_mute_multi_member(self, guild_id: str, user_ids: List[str]) -> str:
        """
        取消多个成员的禁言。

        Args:
          guild_id (str): 您想将用户禁言的频道 ID。
          user_ids (List[str]): 您要禁言的用户 ID 列表。

        Returns:
          成功执行返回`None`。
        """
        payload = {"mute_end_timestamp": "0", "mute_seconds": "0", "user_ids": user_ids}
        route = Route("PATCH", "/guilds/{guild_id}/mute", guild_id=guild_id)
        return await self._http.request(route, json=payload)

    # 公告接口
    async def create_announce(self, guild_id: str, channel_id: str, message_id: str) -> announce.Announce:
        """
        创建消息类型的频道公告。

        注意:
          推荐子频道和消息类型全局公告不能同时存在，会互相顶替设置。
          同频道内推荐子频道最多只能创建 3 条。
          只有子频道权限为全体成员可见才可设置为推荐子频道。

        Args:
          guild_id (str): 创建频道的频道ID。
          channel_id (str): 您要将通知发送到的频道的子频道 ID。
          message_id (str): 公告的消息 ID。

        Returns:
          一个新的 Announce 对象。字典类型数据
        """
        payload = {"channel_id": channel_id, "message_id": message_id}
        route = Route("POST", "/guilds/{guild_id}/announces", guild_id=guild_id)
        return await self._http.request(route, json=payload)

    async def create_recommend_announce(
            self, guild_id: str, announces_type: announce.AnnouncesType,
            recommend_channels: List[announce.RecommendChannel]
    ) -> announce.Announce:
        """
        创建推荐子频道类型的频道公告

        注意:
          推荐子频道和消息类型全局公告不能同时存在，会互相顶替设置。
          同频道内推荐子频道最多只能创建 3 条。
          只有子频道权限为全体成员可见才可设置为推荐子频道。

        Args:
          guild_id (str): 发公告的频道 ID
          announces_type (announce.AnnouncesType): 公告的类型。
          recommend_channels (List[announce.RecommendChannel]): 列表[announce.RecommendChannel]

        Returns:
          一个新的 Announce 对象。字典类型数据
        """
        payload = {"announces_type": int(announces_type), "recommend_channels": recommend_channels}
        route = Route("POST", "/guilds/{guild_id}/announces", guild_id=guild_id)
        return await self._http.request(route, json=payload)

    async def delete_announce(self, guild_id: str, message_id: str = "all") -> str:
        """
        删除消息类型和推荐子频道类型的频道公告。

        注意:
          message_id 有值时，会校验 message_id 合法性，若不校验校验 message_id，请将 message_id 设置为 all

        Args:
          guild_id (str): 您要从中获取公告的频道的 ID。
          message_id (str): 要删除的公告消息的 ID。

        Returns:
          成功执行返回`None`。
        """
        route = Route("DELETE", "/guilds/{guild_id}/announces/{message_id}", guild_id=guild_id, message_id=message_id)
        return await self._http.request(route)

    # 接口权限接口
    async def get_permissions(self, guild_id: str) -> List[permission.APIPermission]:
        """
        返回 bot 可以在具有给定 ID 的频道中使用的权限列表

        Args:
          guild_id (str): 获取权限的频道 ID。

        Returns:
          APIPermission 字典数据对象的列表。
        """
        route = Route("GET", "/guilds/{guild_id}/api_permission", guild_id=guild_id)
        # 多一层级
        data = await self._http.request(route)
        return data["apis"]

    async def post_permission_demand(
            self, guild_id: str, channel_id: str, api_identify: permission.APIPermissionDemandIdentify, desc: str
    ) -> permission.APIPermissionDemand:
        """
        用于创建 API 接口权限授权链接，该链接指向guild_id对应的频道

        Args:
          guild_id (str): 创建权限请求的频道ID。
          channel_id (str): 需要发送权限请求的通道的子频道ID。
          api_identify (permission.APIPermissionDemandIdentify): API 权限需求标识。
          desc (str): 权限请求的描述。

        Returns:
          一个 permission.APIPermissionDemand 字典数据对象。
        """
        payload = {"channel_id": channel_id, "api_identify": api_identify, "desc": desc}
        route = Route("POST", "/guilds/{guild_id}/api_permission/demand", guild_id=guild_id)
        return await self._http.request(route, json=payload)

    # 日程接口
    async def get_schedules(self, channel_id: str, since: str = None) -> List[schedule.Schedule]:
        """
        获取某个日程子频道里中当天的日程列表。

        注意:
          若带了参数 since，则返回结束时间在 since 之后的日程列表；若未带参数 since，则默认返回当天的日程列表。

        Args:
          channel_id (str): 您要从中获取计划的子频道的 ID。
          since (str): 这个时间后的日程列表。如果不指定此参数，则默认值为当天的日程列表。

        Returns:
          列表[schedule.Schedule]
        """
        payload = {"since": since}
        route = Route("GET", "/channels/{channel_id}/schedules", channel_id=channel_id)
        return await self._http.request(route, json=payload)

    async def get_schedule(self, channel_id: str, schedule_id: str) -> schedule.Schedule:
        """
        获取日程子频道指定的的日程的详情

        Args:
          channel_id (str): 您要从中获取计划的频道的 ID。
          schedule_id (str): 要删除的计划的 ID。
        Returns:
          schedule.Schedule 字典数据
        """
        route = Route(
            "GET", "/channels/{channel_id}/schedules/{schedule_id}", channel_id=channel_id, schedule_id=schedule_id
        )
        return await self._http.request(route)

    async def create_schedule(
            self,
            channel_id: str,
            name: str,
            start_timestamp: str,
            end_timestamp: str,
            jump_channel_id: str,
            remind_type: schedule.RemindType,
    ) -> schedule.Schedule:
        """
        用于在日程子频道创建一个日程。

        注意:
          要求操作人具有管理频道的权限，如果是机器人，则需要将机器人设置为管理员。
          创建成功后，返回创建成功的日程对象。
          创建操作频次限制

        频率限制:
          单个管理员每天限10次
          单个频道每天100次

        Args:
          channel_id (str): 创建计划的通道的 ID。
          name (str): 计划的名称。
          start_timestamp (str): 事件的开始时间，格式为 Unix 时间戳。
          end_timestamp (str): 事件的结束时间，格式为 Unix 时间戳。
          jump_channel_id (str): 要跳转到的频道的频道 ID。
          remind_type (str): 0：无提醒，1：5分钟前，2：15分钟前，3：30分钟前，4：1小时前，5：2小时前，6：1天前，7：2天前

        Returns:
          创建好的schedule.Schedule对象
        """
        payload = {
            "schedule": {
                "name": name,
                "start_timestamp": start_timestamp,
                "end_timestamp": end_timestamp,
                "jump_channel_id": jump_channel_id,
                "reminder_id": remind_type,
            }
        }

        route = Route("POST", "/channels/{channel_id}/schedules", channel_id=channel_id)
        return await self._http.request(route, json=payload)

    async def update_schedule(
            self,
            channel_id: str,
            schedule_id: str,
            name: str,
            start_timestamp: str,
            end_timestamp: str,
            jump_channel_id: str,
            remind_type: schedule.RemindType,
    ) -> schedule.Schedule:
        """
        修改日程。

        注意:
          要求操作人具有管理频道的权限，如果是机器人，则需要将机器人设置为管理员。


        Args:
          channel_id (str): 修改日程的子频道的 ID。
          schedule_id (str): 日程ID
          name (str): 日程的名称。
          start_timestamp (str): 事件的开始时间，格式为 Unix 时间戳。
          end_timestamp (str): 事件的结束时间，格式为 Unix 时间戳。
          jump_channel_id (str): 要跳转到的频道的频道 ID。
          remind_type (str): 0：无提醒，1：5分钟前，2：15分钟前，3：30分钟前，4：1小时前，5：2小时前，6：1天前，7：2天前

        Returns:
          更新好的schedule.Schedule对象
        """
        payload = {
            "schedule": {
                "name": name,
                "start_timestamp": start_timestamp,
                "end_timestamp": end_timestamp,
                "jump_channel_id": jump_channel_id,
                "reminder_id": remind_type,
            }
        }

        route = Route(
            "PATCH", "/channels/{channel_id}/schedules/{schedule_id}", channel_id=channel_id, schedule_id=schedule_id
        )
        return await self._http.request(route, json=payload)

    async def delete_schedule(self, channel_id: str, schedule_id: str) -> str:
        """
        删除日程

        注意:
            要求操作人具有管理频道的权限，如果是机器人，则需要将机器人设置为管理员。

        Args:
          channel_id (str): 日程所属子频道的 ID。
          schedule_id (str): 要删除的日程的 ID。

        Returns:
          成功的话回复一个字符串
        """
        route = Route(
            "DELETE", "/channels/{channel_id}/schedules/{schedule_id}", channel_id=channel_id, schedule_id=schedule_id
        )
        return await self._http.request(route)

    # 表情表态接口
    async def put_reaction(self, channel_id: str, message_id: str, emoji_type: emoji.EmojiType, emoji_id: str) -> str:
        """
        对一条消息进行表情表态。

        Args:
          channel_id (str): 消息发送的子频道的 ID。
          message_id (str): 表态的消息 ID。
          emoji_type (int): EmojiType 1: 系统表情 2: emoji表情
          emoji_id (str): 表情符号的 ID。
            参考: https://bot.q.qq.com/wiki/develop/api/openapi/emoji/model.html#emoji-%E5%88%97%E8%A1%A8

        Returns:
          成功返回空字符串。
        """
        route = Route(
            "PUT",
            "/channels/{channel_id}/messages/{message_id}/reactions/{type}/{id}",
            channel_id=channel_id,
            message_id=message_id,
            type=emoji_type,
            id=emoji_id,
        )
        return await self._http.request(route)

    async def delete_reaction(self, channel_id: str, message_id: str, emoji_type: emoji.EmojiType, emoji_id: str):
        """
        删除消息的表情表态。

        Args:
          channel_id (str): 消息发送的子频道的 ID。
          message_id (str): 表态的消息 ID。
          emoji_type (int): EmojiType 1: 系统表情 2: emoji表情
          emoji_id (str): 表情符号的 ID。
            参考: https://bot.q.qq.com/wiki/develop/api/openapi/emoji/model.html#emoji-%E5%88%97%E8%A1%A8

        Returns:
          成功返回空字符串。
        """
        route = Route(
            "DELETE",
            "/channels/{channel_id}/messages/{message_id}/reactions/{type}/{id}",
            channel_id=channel_id,
            message_id=message_id,
            type=emoji_type,
            id=emoji_id,
        )
        return await self._http.request(route)

    async def get_reaction_users(
            self,
            channel_id: str,
            message_id: str,
            emoji_type: emoji.EmojiType,
            emoji_id: str,
            cookie: str = None,
            limit: int = 20,
    ) -> reaction.ReactionUsers:
        """
        获取表情表态用户列表

        Args:
          channel_id (str): 消息所在子频道的 ID。
          message_id (str): 要从中获取表情表态的消息的 ID。
          emoji_type (emoji.EmojiType): 表情符号的类型。1: 系统表情, 2: emoji表情
          emoji_id (str): 表情符号的 ID。
          cookie (str): cookie 上次请求返回的cookie，第一次请求无需填写。
          limit (int): 返回的最大用户数 (1-100)。. Defaults to 20

        Returns:
          对带有特定表情符号的消息做出反应的用户列表。
        """
        route = Route(
            "GET",
            "/channels/{channel_id}/messages/{message_id}/reactions/{type}/{id}",
            channel_id=channel_id,
            message_id=message_id,
            type=emoji_type,
            id=emoji_id,
        )
        params = {"limit": limit, "cookie": cookie} if cookie else {"limit": limit}
        return await self._http.request(route, params=params)

    # 精华消息API
    async def put_pin(self, channel_id: str, message_id: str) -> pins_message.PinsMessage:
        """
        在子频道内添加精华消息。

        注意:
          每个子频道最多20条精华消息
          只有可见的消息才能被设置为精华消息
          返回对象中 message_ids 为当前请求后子频道内所有精华消息数组

        Args:
          channel_id (str): 用于固定消息的子频道 ID。
          message_id (str): 要固定的消息的 ID。

        Returns:
          频道中所有固定消息的列表。
        """
        route = Route(
            "PUT",
            "/channels/{channel_id}/pins/{message_id}",
            channel_id=channel_id,
            message_id=message_id,
        )
        return await self._http.request(route, json={})

    async def delete_pin(self, channel_id: str, message_id: str):
        """
        删除精华消息。

        注意:
          用于删除子频道 channel_id 下指定 message_id 的精华消息。
          删除子频道内全部精华消息，请将 message_id 设置为 all

        Args:
          channel_id (str): 用于固定消息的子频道 ID。
          message_id (str): 要固定的消息的 ID。

        Returns:
          成功返回空字符串。
        """
        route = Route(
            "DELETE",
            "/channels/{channel_id}/pins/{message_id}",
            channel_id=channel_id,
            message_id=message_id,
        )
        return await self._http.request(route)

    async def get_pins(self, channel_id: str) -> pins_message.PinsMessage:
        """
        用于获取子频道内的所有精华消息。

        Args:
          channel_id (str): 需要获取精华消息的子频道 ID

        Returns:
          频道中的精华消息。pins_message.PinsMessage 字典数据
        """
        route = Route(
            "GET",
            "/channels/{channel_id}/pins",
            channel_id=channel_id,
        )
        return await self._http.request(route)

    # 帖子相关接口
    async def get_threads(self, channel_id: str) -> forum.ForumRsp:
        """
        该接口用于获取子频道下的帖子列表。

        Args:
          channel_id (str): 要获取其帖子列表的子频道的 ID。

        Returns:
          返回值是一个 ForumRsp 对象。
        """
        route = Route(
            "GET",
            "/channels/{channel_id}/threads",
            channel_id=channel_id,
        )
        return await self._http.request(route)

    async def get_thread_detail(self, channel_id: str, thread_id: str) -> forum.ThreadInfo:
        """
        该接口用于获取子频道下的帖子详情。

        Args:
          channel_id (str): 子频道的 ID。
          thread_id (str): 要查询的帖子的 ID。

        Returns:
          返回值是一个ThreadInfo 对象。
        """
        route = Route(
            "GET",
            "/channels/{channel_id}/threads/{thread_id}",
            channel_id=channel_id,
            thread_id=thread_id,
        )
        return await self._http.request(route)

    async def post_thread(self, channel_id: str, title: str, content: str, format: forum.Format) -> forum.PostThreadRsp:
        """
        该接口用于发表帖子。

        Args:
          channel_id (str): 子频道 ID。
          title (str): 线程的标题。
          content (str): 帖子的内容。
          format (forum.Format): 内容的格式。

        Returns:
          返回PostThreadRsp 对象。
        """
        route = Route(
            "PUT",
            "/channels/{channel_id}/threads",
            channel_id=channel_id,
        )

        payload = {"title": title, "content": content, "format": format}
        return await self._http.request(route, json=payload)

    async def delete_thread(self, channel_id: str, thread_id: str) -> str:
        """
        `该接口用于删除指定子频道下的某个帖子

        Args:
          channel_id (str): 要从中删除帖子的子频道的 ID。
          thread_id (str): 要删除的帖子的 ID。

        Returns:
          成功返回空字符串。
        """
        route = Route(
            "DELETE", "/channels/{channel_id}/threads/{thread_id}", channel_id=channel_id, thread_id=thread_id
        )
        return await self._http.request(route)

    async def post_group_message(
            self,
            group_openid: str,
            msg_type: int = 0,
            content: str = None,
            embed: message.Embed = None,
            ark: message.Ark = None,
            message_reference: message.Reference = None,
            media: message.Media = None,
            msg_id: str = None,
            msg_seq: int = 1,
            event_id: str = None,
            markdown: message.MarkdownPayload = None,
            keyboard: message.KeyboardPayload = None,
            card: message.MessageCard = None,
    ) -> message.Message:
        """
        发送消息。

        注意:
        - 要求操作人在该群具有发送消息的权限。
        - 发送成功之后，会触发一个创建消息的事件。
        - 被动回复消息有效期为 5 分钟
        - 发送消息接口要求机器人接口需要链接到websocket gateway 上保持在线状态

        Args:
          group_openid (str): 您要将消息发送到的群的 ID。
          msg_type (int): 消息类型：0 文本，2 markdown，7 media 富媒体，8 图文卡片(card)
          content (str): 消息的文本内容。
          embed (message.Embed): embed 消息，一种特殊的 ark
          ark (message.Ark): ark 模版消息
          message_reference (message.Reference): 对消息的引用。
          media (message.Media): 富媒体消息
          msg_id (str): 您要回复的消息的 ID。
          msg_seq (int): 回复消息的序号，与 msg_id 联合使用，默认是1。相同的 msg_id + msg_seq 重复发送会失败。
          event_id (str): 您要回复的消息的事件 ID。
          markdown (message.MarkdownPayload): markdown 消息
          keyboard (message.KeyboardPayload): keyboard 消息
          card (message.MessageCard): 图文卡片消息，msg_type=8 时填写（官方 2026-10-28 新增）

        Returns:
          message.Message: 一个消息字典对象。
        """
        # 显式构造请求体：避免 locals() 把路径参数(group_openid)泄漏进 body，同时过滤未传的可选参数
        payload = {
            k: v
            for k, v in {
                "msg_type": msg_type,
                "content": content,
                "embed": embed,
                "ark": ark,
                "message_reference": message_reference,
                "media": media,
                "msg_id": msg_id,
                "msg_seq": msg_seq,
                "event_id": event_id,
                "markdown": markdown,
                "keyboard": keyboard,
                "card": card,
            }.items()
            if v is not None
        }
        route = Route("POST", "/v2/groups/{group_openid}/messages", group_openid=group_openid)
        return await self._http.request(route, json=payload)

    async def post_c2c_message(
            self,
            openid: str,
            msg_type: int = 0,
            content: str = None,
            embed: message.Embed = None,
            ark: message.Ark = None,
            message_reference: message.Reference = None,
            media: message.Media = None,
            msg_id: str = None,
            msg_seq: int = 1,
            event_id: str = None,
            markdown: message.MarkdownPayload = None,
            keyboard: message.KeyboardPayload = None,
            card: message.MessageCard = None,
    ) -> message.Message:
        """
        发送消息。

        注意:
        - 要求操作人具有发送消息的权限。
        - 发送成功之后，会触发一个创建消息的事件。
        - 被动回复消息有效期为 5 分钟
        - 发送消息接口要求机器人接口需要链接到websocket gateway 上保持在线状态

        Args:
          openid (str): 您要将消息发送到的用户的 ID。
          msg_type (int): 消息类型：0 文本，2 markdown，7 media 富媒体，8 图文卡片(card)
          content (str): 消息的文本内容。
          embed (message.Embed): embed 消息，一种特殊的 ark
          ark (message.Ark): ark 模版消息
          message_reference (message.Reference): 对消息的引用。
          media (message.Media): 富媒体消息
          msg_id (str): 您要回复的消息的 ID。
          msg_seq (int): 回复消息的序号，与 msg_id 联合使用，默认是1。相同的 msg_id + msg_seq 重复发送会失败。
          event_id (str): 您要回复的消息的事件 ID。
          markdown (message.MarkdownPayload): markdown 消息
          keyboard (message.KeyboardPayload): keyboard 消息
          card (message.MessageCard): 图文卡片消息，msg_type=8 时填写（官方 2026-10-28 新增）

        Returns:
          message.Message: 一个消息字典对象。
        """
        # 显式构造请求体：避免 locals() 把路径参数(openid)泄漏进 body，同时过滤未传的可选参数
        payload = {
            k: v
            for k, v in {
                "msg_type": msg_type,
                "content": content,
                "embed": embed,
                "ark": ark,
                "message_reference": message_reference,
                "media": media,
                "msg_id": msg_id,
                "msg_seq": msg_seq,
                "event_id": event_id,
                "markdown": markdown,
                "keyboard": keyboard,
                "card": card,
            }.items()
            if v is not None
        }
        route = Route("POST", "/v2/users/{openid}/messages", openid=openid)
        return await self._http.request(route, json=payload)

    async def recall_c2c_message(self, openid: str, message_id: str) -> str:
        """
        撤回C2C单聊消息。

        用于撤回机器人发送给当前用户 `openid` 的消息 `message_id`。
        注意: 发送超出2分钟的消息不可撤回。

        Args:
          openid (str): 用户的 openid。
          message_id (str): 要撤回的消息的 ID。

        Returns:
          成功执行返回`None`（服务端返回空响应体）。
        """
        route = Route(
            "DELETE",
            "/v2/users/{openid}/messages/{message_id}",
            openid=openid,
            message_id=message_id,
        )
        return await self._http.request(route)

    async def stream_c2c_message(
            self,
            openid: str,
            content_raw: str = None,
            content_type: str = None,
            input_mode: str = None,
            input_state: int = None,
            index: int = None,
            stream_msg_id: str = None,
            msg_id: str = None,
            event_id: str = None,
            msg_seq: int = None,
            is_wakeup: bool = None,
    ) -> message.StreamMessage:
        """
        流式发送C2C单聊消息。

        通过扁平字段分片流式发送单聊消息:
          - 首条分片由服务端生成 `stream_msg_id` 并在响应中返回，后续分片需携带该 id；
          - `input_state`=1 表示生成中，10 表示生成结束；
          - `input_mode`=append（默认）为增量拼接，replace 为全量替换（须以上游已下发前缀开头）。

        注意:
          - `msg_id` 与 `event_id` 二选一，用于被动回复（有效期 5 分钟）。
          - `is_wakeup`=true 时为召回消息，不校验 msg_id/event_id 有效期。
          - 接口频率限制: 50 QPS。

        Args:
          openid (str): 用户的 openid。
          content_raw (str): Markdown 格式的文本内容。
          content_type (str): 内容格式类型，text 文本 / markdown MarkDown。
          input_mode (str): 输入模式，append（默认）/ replace。
          input_state (int): 输入状态，1 生成中 / 10 生成结束。
          index (int): 分片序号，从 0 递增。
          stream_msg_id (str): 流式消息 ID；首条由服务端生成返回，后续分片携带上一次返回的 id。
          msg_id (str): 被动回复消息 ID（与 event_id 二选一）。
          event_id (str): 被动回复事件 ID（与 msg_id 二选一）。
          msg_seq (int): 消息序号，用于去重。
          is_wakeup (bool): 是否为召回消息。

        Returns:
          message.StreamMessage: 流式消息字典对象，`id` 为首条返回的 stream_msg_id。
        """
        # 显式构造请求体，过滤未传的可选参数（保留 index=0 / is_wakeup=False 等有效假值）
        payload = {
            k: v
            for k, v in {
                "input_mode": input_mode,
                "input_state": input_state,
                "index": index,
                "content_type": content_type,
                "content_raw": content_raw,
                "event_id": event_id,
                "msg_id": msg_id,
                "stream_msg_id": stream_msg_id,
                "msg_seq": msg_seq,
                "is_wakeup": is_wakeup,
            }.items()
            if v is not None
        }
        route = Route("POST", "/v2/users/{openid}/stream_messages", openid=openid)
        return await self._http.request(route, json=payload)

    async def post_group_file(
            self,
            group_openid: str,
            file_type: int,
            url: str = None,
            srv_send_msg: bool = False,
            file_data: str = None,
            upload_id: str = None,
    ) -> message.Media:
        """
        上传/发送群聊图片

        Args:
          group_openid (str): 您要将消息发送到的群的 ID
          file_type (int): 媒体类型：1 图片png/jpg，2 视频mp4，3 语音silk，4 文件（暂不开放）
          url (str): 需要发送媒体资源的url
          srv_send_msg (bool): 设置 true 会直接发送消息到目标端，且会占用主动消息频次
          file_data (str): 要发送的本地图像的Base64数据
          upload_id (str): 富媒体分片上传完成后，用于合并分片的上传任务 ID（来自 upload_group_media_prepare）
        """
        # 显式构造请求体：避免 locals() 把路径参数(group_openid)泄漏进 body，同时过滤未传的可选参数
        payload = {
            k: v
            for k, v in {
                "file_type": file_type,
                "url": url,
                "srv_send_msg": srv_send_msg,
                "file_data": file_data,
                "upload_id": upload_id,
            }.items()
            if v is not None
        }
        route = Route("POST", "/v2/groups/{group_openid}/files", group_openid=group_openid)
        return await self._http.request(route, json=payload)

    async def post_c2c_file(
            self,
            openid: str,
            file_type: int,
            url: str = None,
            srv_send_msg: bool = False,
            file_data: str = None,
            upload_id: str = None,
    ) -> message.Media:
        """
        上传/发送c2c图片

        Args:
          openid (str): 您要将消息发送到的用户的 ID
          file_type (int): 媒体类型：1 图片png/jpg，2 视频mp4，3 语音silk，4 文件（暂不开放）
          url (str): 需要发送媒体资源的url
          srv_send_msg (bool): 设置 true 会直接发送消息到目标端，且会占用主动消息频次
          file_data (str): 要发送的本地图像的Base64数据
          upload_id (str): 富媒体分片上传完成后，用于合并分片的上传任务 ID（来自 upload_c2c_media_prepare）
        """
        # 显式构造请求体：避免 locals() 把路径参数(openid)泄漏进 body，同时过滤未传的可选参数
        payload = {
            k: v
            for k, v in {
                "file_type": file_type,
                "url": url,
                "srv_send_msg": srv_send_msg,
                "file_data": file_data,
                "upload_id": upload_id,
            }.items()
            if v is not None
        }
        route = Route("POST", "/v2/users/{openid}/files", openid=openid)
        return await self._http.request(route, json=payload)

    # 富媒体分片上传接口（大文件）
    @staticmethod
    def _read_file_data(file: Union[bytes, BinaryIO, str]) -> bytes:
        """把 bytes / 文件对象 / 本地路径统一读取为 bytes。"""
        if isinstance(file, (bytes, bytearray)):
            return bytes(file)
        if isinstance(file, str):
            with open(file, "rb") as f:
                return f.read()
        # 文件对象（含 BufferedReader）
        return file.read()

    @staticmethod
    async def _put_presigned(
            session: "aiohttp.ClientSession", url: str, chunk: bytes, retry_delay: int = 1, headers: Dict = None
    ) -> Optional[str]:
        """把单个分片通过 HTTP PUT 上传到预签名 URL（对象存储），复用上层会话，带简单重试。

        Returns:
          COS 响应头 ETag（已去除引号），部分对象存储不返回时为 None。
        """
        last_exc: Optional[Exception] = None
        for _ in range(3):
            try:
                async with session.put(url, data=chunk, headers=headers) as resp:
                    if resp.status in (200, 204):
                        etag = resp.headers.get("ETag")
                        return etag.strip('"') if etag else None
                    body = await resp.text()
                    last_exc = RuntimeError(f"预签名上传失败: HTTP {resp.status}, {body}")
            except (aiohttp.ClientError, asyncio.TimeoutError) as exc:
                last_exc = exc
            await asyncio.sleep(retry_delay)
        if last_exc is not None:
            raise last_exc
        raise RuntimeError("预签名上传失败")

    async def _upload_prepared_parts(
            self,
            prepare: message.UploadPrepareResult,
            data: bytes,
            part_finish: Callable[[str, int, str, str], Any],
    ) -> None:
        """按 upload_prepare 返回的分片信息，逐片上传并通知服务端。

        整个上传只创建一个 aiohttp 会话并在所有分片间复用，避免每个分片重复建连（TCP/TLS 握手）。
        """
        parts = prepare.get("parts") or []
        if not parts:
            raise ValueError("upload_prepare 未返回分片信息(parts)，无法进行分片上传")
        config = prepare.get("upload_config") or {}
        retry_timeout = int(config.get("retry_timeout") or 300)
        retry_delay = int(config.get("retry_delay") or 1)
        timeout = aiohttp.ClientTimeout(total=retry_timeout)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            offset = 0
            for part in parts:
                block_size = int(part.get("block_size") or 0) or (len(data) - offset)
                chunk = data[offset:offset + block_size]
                offset += len(chunk)
                await self._put_presigned(session, part["presigned_url"], chunk, retry_delay)
                await part_finish(
                    prepare["upload_id"], part["index"], str(len(chunk)), hashlib.md5(chunk).hexdigest()
                )

    async def upload_group_media_prepare(
            self,
            group_openid: str,
            file_type: int,
            file_size: str,
            file_name: str,
            md5: str,
            sha1: str,
            md5_10m: str,
    ) -> message.UploadPrepareResult:
        """
        群聊富媒体预上传（分片上传第一步）。

        服务端返回 upload_id、分块大小 block_size 与每个分片的预签名上传 URL。
        客户端随后按 block_size 分片，通过 HTTP PUT 上传到各分片 presigned_url，
        并对每个分片调用 upload_group_media_part_finish 通知服务端。

        注意:
          - file_type: 1 图片(软限20MB) / 2 视频(软限30MB) / 3 语音(软限20MB) / 4 文件(软限200MB)。
          - md5_10m 为文件前 10002432 字节（约 10MB）的 MD5。
          - 接口频率限制: 10 QPS。

        Args:
          group_openid (str): 群的 openid。
          file_type (int): 业务类型 1/2/3/4。
          file_size (str): 文件大小（字节）。
          file_name (str): 文件名。
          md5 (str): 整个文件的 MD5。
          sha1 (str): 整个文件的 SHA1。
          md5_10m (str): 文件前 10002432 字节的 MD5。

        Returns:
          message.UploadPrepareResult: 含 upload_id/block_size/parts/upload_config。
        """
        payload = {
            "file_type": file_type,
            "file_size": file_size,
            "file_name": file_name,
            "md5": md5,
            "sha1": sha1,
            "md5_10m": md5_10m,
        }
        route = Route("POST", "/v2/groups/{group_openid}/upload_prepare", group_openid=group_openid)
        return await self._http.request(route, json=payload)

    async def upload_group_media_part_finish(
            self,
            group_openid: str,
            upload_id: str,
            part_index: int,
            block_size: str,
            md5: str,
    ) -> dict:
        """
        群聊分片上传完成。

        通知服务端某个分片已上传完成。全部分片完成后，需再用 upload_id 调用富媒体发送接口完成合并。

        注意: 接口频率限制: 10 QPS。

        Args:
          group_openid (str): 群的 openid。
          upload_id (str): 上传任务 ID，来自预上传响应。
          part_index (int): 分片序号，对应 UploadPart.index。
          block_size (str): 该分块的实际大小（字节）。
          md5 (str): 该分片的 MD5。

        Returns:
          成功执行返回空字典 {}。
        """
        payload = {
            "upload_id": upload_id,
            "part_index": part_index,
            "block_size": block_size,
            "md5": md5,
        }
        route = Route("POST", "/v2/groups/{group_openid}/upload_part_finish", group_openid=group_openid)
        return await self._http.request(route, json=payload)

    async def upload_c2c_media_prepare(
            self,
            openid: str,
            file_type: int,
            file_size: str,
            file_name: str,
            md5: str,
            sha1: str,
            md5_10m: str,
    ) -> message.UploadPrepareResult:
        """
        C2C富媒体预上传（分片上传第一步）。字段与 upload_group_media_prepare 一致。

        注意:
          - md5_10m 为文件前 10002432 字节（约 10MB）的 MD5。
          - 接口频率限制: 10 QPS。

        Args:
          openid (str): 用户的 openid。
          file_type (int): 业务类型 1/2/3/4。
          file_size (str): 文件大小（字节）。
          file_name (str): 文件名。
          md5 (str): 整个文件的 MD5。
          sha1 (str): 整个文件的 SHA1。
          md5_10m (str): 文件前 10002432 字节的 MD5。

        Returns:
          message.UploadPrepareResult: 含 upload_id/block_size/parts/upload_config。
        """
        payload = {
            "file_type": file_type,
            "file_size": file_size,
            "file_name": file_name,
            "md5": md5,
            "sha1": sha1,
            "md5_10m": md5_10m,
        }
        route = Route("POST", "/v2/users/{openid}/upload_prepare", openid=openid)
        return await self._http.request(route, json=payload)

    async def upload_c2c_media_part_finish(
            self,
            openid: str,
            upload_id: str,
            part_index: int,
            block_size: str,
            md5: str,
    ) -> dict:
        """
        C2C分片上传完成。字段与 upload_group_media_part_finish 一致。

        注意: 接口频率限制: 10 QPS。

        Args:
          openid (str): 用户的 openid。
          upload_id (str): 上传任务 ID，来自预上传响应。
          part_index (int): 分片序号，对应 UploadPart.index。
          block_size (str): 该分块的实际大小（字节）。
          md5 (str): 该分片的 MD5。

        Returns:
          成功执行返回空字典 {}。
        """
        payload = {
            "upload_id": upload_id,
            "part_index": part_index,
            "block_size": block_size,
            "md5": md5,
        }
        route = Route("POST", "/v2/users/{openid}/upload_part_finish", openid=openid)
        return await self._http.request(route, json=payload)

    async def upload_group_media(
            self,
            group_openid: str,
            file_type: int,
            file: Union[bytes, BinaryIO, str],
            file_name: str = None,
            srv_send_msg: bool = False,
    ) -> message.Media:
        """
        群聊大文件分片上传（高层辅助方法）。

        内部编排: 计算校验值 -> upload_group_media_prepare -> 按 block_size 分片并 PUT 到预签名 URL
        -> 逐分片 upload_group_media_part_finish -> 调用富媒体发送接口完成合并，返回 Media。

        Args:
          group_openid (str): 群的 openid。
          file_type (int): 业务类型 1/2/3/4。
          file (bytes|BinaryIO|str): 文件数据，可为 bytes、文件对象或本地路径。
          file_name (str): 文件名；传入路径时默认取路径文件名。
          srv_send_msg (bool): 合并后是否直接发送消息到目标端。

        Returns:
          message.Media: 含 file_uuid/file_info/ttl。
        """
        data = self._read_file_data(file)
        if file_name is None:
            file_name = os.path.basename(file) if isinstance(file, str) else "file"
        prepare = await self.upload_group_media_prepare(
            group_openid=group_openid,
            file_type=file_type,
            file_size=str(len(data)),
            file_name=file_name,
            md5=hashlib.md5(data).hexdigest(),
            sha1=hashlib.sha1(data).hexdigest(),
            md5_10m=hashlib.md5(data[:10002432]).hexdigest(),
        )

        async def _finish(upload_id: str, part_index: int, block_size: str, md5: str):
            return await self.upload_group_media_part_finish(
                group_openid=group_openid,
                upload_id=upload_id,
                part_index=part_index,
                block_size=block_size,
                md5=md5,
            )

        await self._upload_prepared_parts(prepare, data, _finish)
        return await self.post_group_file(
            group_openid=group_openid,
            file_type=file_type,
            upload_id=prepare["upload_id"],
            srv_send_msg=srv_send_msg,
        )

    async def upload_c2c_media(
            self,
            openid: str,
            file_type: int,
            file: Union[bytes, BinaryIO, str],
            file_name: str = None,
            srv_send_msg: bool = False,
    ) -> message.Media:
        """
        C2C大文件分片上传（高层辅助方法）。编排逻辑与 upload_group_media 一致。

        Args:
          openid (str): 用户的 openid。
          file_type (int): 业务类型 1/2/3/4。
          file (bytes|BinaryIO|str): 文件数据，可为 bytes、文件对象或本地路径。
          file_name (str): 文件名；传入路径时默认取路径文件名。
          srv_send_msg (bool): 合并后是否直接发送消息到目标端。

        Returns:
          message.Media: 含 file_uuid/file_info/ttl。
        """
        data = self._read_file_data(file)
        if file_name is None:
            file_name = os.path.basename(file) if isinstance(file, str) else "file"
        prepare = await self.upload_c2c_media_prepare(
            openid=openid,
            file_type=file_type,
            file_size=str(len(data)),
            file_name=file_name,
            md5=hashlib.md5(data).hexdigest(),
            sha1=hashlib.sha1(data).hexdigest(),
            md5_10m=hashlib.md5(data[:10002432]).hexdigest(),
        )

        async def _finish(upload_id: str, part_index: int, block_size: str, md5: str):
            return await self.upload_c2c_media_part_finish(
                openid=openid,
                upload_id=upload_id,
                part_index=part_index,
                block_size=block_size,
                md5=md5,
            )

        await self._upload_prepared_parts(prepare, data, _finish)
        return await self.post_c2c_file(
            openid=openid,
            file_type=file_type,
            upload_id=prepare["upload_id"],
            srv_send_msg=srv_send_msg,
        )

    async def prepare_media_image(
            self,
            file_name: str,
            file_size: int,
            content_type: str,
            md5: str,
            sha1: str,
    ) -> message.MediaImagePrepareResult:
        """
        申请图片素材上传任务（官方 2026-10-21 新增，素材管理第一步）。

        返回一个 4 小时内有效的 upload_id 和预签名上传 URL；拿到后用 HTTP PUT 将图片二进制
        直传到 presigned_url（Content-Type 必须与此处一致），再调用 complete_media_image 完成登记。

        Args:
          file_name (str): 文件名（含扩展名），如 kline.png；扩展名需与 content_type 一致。
          file_size (int): 文件大小（字节），不超过 10MB。
          content_type (str): 图片 MIME：image/png / image/jpeg / image/gif / image/webp。
          md5 (str): 文件内容 MD5，32 位十六进制。
          sha1 (str): 文件内容 SHA1，40 位十六进制。

        Returns:
          message.MediaImagePrepareResult: upload_id / presigned_url / expires_in。
        """
        payload = {
            "file_name": file_name,
            "file_size": file_size,
            "content_type": content_type,
            "md5": md5,
            "sha1": sha1,
        }
        route = Route("POST", "/v2/media-images/prepare")
        return await self._http.request(route, json=payload)

    async def complete_media_image(self, upload_id: str, md5: str) -> message.MediaImageUploadResult:
        """
        完成图片素材上传（素材管理第三步）。

        Args:
          upload_id (str): prepare_media_image 返回的上传任务 ID。
          md5 (str): 上传完成后 COS 返回的 ETag（即文件 MD5），服务端会与对象实际值比对。

        Returns:
          message.MediaImageUploadResult: image_id / url（qqbot-media:// 引用）/ ttl / preview_url。
        """
        payload = {"upload_id": upload_id, "md5": md5}
        route = Route("POST", "/v2/media-images/complete")
        return await self._http.request(route, json=payload)

    async def get_media_images(self, cursor: str = None) -> message.MediaImageListPayload:
        """
        查询当前机器人有效的素材图片列表。

        Args:
          cursor (str): 分页游标，首页不传；翻页传上一页的 next_cursor，为空表示末页。

        Returns:
          message.MediaImageListPayload: images / next_cursor / total。
        """
        params = {}
        if cursor is not None:
            params["cursor"] = cursor
        route = Route("GET", "/v2/media-images")
        return await self._http.request(route, params=params)

    async def delete_media_image(self, image_id: str) -> dict:
        """
        删除指定素材图片，释放数量配额；删除后引用链接立即失效（已发送消息不受影响）。

        Args:
          image_id (str): 要删除的图片 ID（来自 complete_media_image 或 get_media_images）。

        Returns:
          成功时返回空 JSON 对象 {}。
        """
        route = Route("DELETE", "/v2/media-images/{image_id}/delete", image_id=image_id)
        return await self._http.request(route)

    async def upload_media_image(
            self,
            file: Union[bytes, BinaryIO, str],
            file_name: str = None,
            content_type: str = "image/png",
    ) -> message.MediaImageUploadResult:
        """
        一键上传图片素材（高层辅助）：读取文件 -> 计算 MD5/SHA1 -> prepare -> PUT 直传 -> complete。

        返回的 ``url`` 即为 ``qqbot-media://image/v1/<token>`` 引用，可直接写进 Markdown：
          ``![说明 #宽px #高px](qqbot-media://image/v1/<token>)``

        限制：单图不超过 10MB，支持 png/jpeg/gif/webp，文件名扩展名需与 content_type 一致。

        Args:
          file (bytes|BinaryIO|str): 图片数据，可为 bytes、文件对象或本地路径。
          file_name (str): 文件名；传入路径时默认取路径文件名，否则默认 image.png。
          content_type (str): 图片 MIME，默认 image/png。

        Returns:
          message.MediaImageUploadResult: 含 url（qqbot-media:// 引用）/ image_id / ttl / preview_url。
        """
        data = self._read_file_data(file)
        if file_name is None:
            file_name = os.path.basename(file) if isinstance(file, str) else "image.png"
        md5 = hashlib.md5(data).hexdigest()
        sha1 = hashlib.sha1(data).hexdigest()
        prepare = await self.prepare_media_image(
            file_name=file_name,
            file_size=len(data),
            content_type=content_type,
            md5=md5,
            sha1=sha1,
        )
        # COS 直传要求 Content-Type 与 prepare 完全一致
        timeout = aiohttp.ClientTimeout(total=300)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            etag = await self._put_presigned(
                session, prepare["presigned_url"], data, headers={"Content-Type": content_type}
            )
        # complete 的 md5 应传 COS 返回的 ETag（单段上传时等于文件 MD5）；
        # 对象存储未返回 ETag 时回退到本地 MD5。
        return await self.complete_media_image(upload_id=prepare["upload_id"], md5=etag or md5)

    async def get_user_info(self, user_openid: str) -> user.UserInfoPayload:
        """
        获取指定用户的基本信息（官方 2026-11-16 新增）。

        注意:
          - 接口频率限制: 10 QPS。
          - 无好友关系时平台返回错误码 40184001。

        Args:
          user_openid (str): 用户的 openid（来自事件的 author.user_openid / author.member_openid）。

        Returns:
          user.UserInfoPayload: 含 username / avatar / union_openid / allow_proactive_msg。
        """
        route = Route("GET", "/v2/users/{user_openid}/info", user_openid=user_openid)
        return await self._http.request(route)

    async def get_group_info(self, group_openid: str) -> group_type.GroupInfoPayload:
        """
        获取群聊信息。

        注意:
          - 该接口用于获取指定群聊的基本信息，包括群名称、群简介、群标签、群成员数等。

        Args:
          group_openid (str): 群 openid。

        Returns:
          group_type.GroupInfoPayload: 一个包含群聊信息的字典数据。
        """
        route = Route("GET", "/v2/groups/{group_openid}/info", group_openid=group_openid)
        return await self._http.request(route)

    async def get_bot_state(self, group_openid: str) -> group_type.BotStatePayload:
        """
        获取机器人在指定群内的状态。

        注意:
          - 该接口用于获取机器人在群内的成员信息与消息设置。
          - 接口频率限制: 30 QPM。
          - 非白名单机器人调用可能返回错误码 11253（无权限）。

        Args:
          group_openid (str): 群 openid。

        Returns:
          group_type.BotStatePayload: 一个包含机器人群内状态的字典数据。
        """
        route = Route("GET", "/v2/groups/{group_openid}/bot_state", group_openid=group_openid)
        return await self._http.request(route)

    async def get_group_members(
            self, group_openid: str, cursor: str = None
    ) -> group_type.GroupMemberListPayload:
        """
        获取群成员列表。

        注意:
          - 该能力正在内邀接入中，仅白名单机器人可用（错误码 11253）。
          - 每次最多返回 30 条，支持分页；翻页时将上一次响应的 next_cursor 传入 cursor。
          - 接口频率限制: 60 QPM。

        Args:
          group_openid (str): 群 openid。
          cursor (str): 分页游标，首次请求可不传或传空串；后续传上一次响应的 next_cursor。

        Returns:
          group_type.GroupMemberListPayload: 含 members 与 next_cursor。
        """
        params = {}
        if cursor is not None:
            params["cursor"] = cursor
        route = Route("GET", "/v2/groups/{group_openid}/members", group_openid=group_openid)
        return await self._http.request(route, params=params)

    async def get_group_member(self, group_openid: str, member_openid: str) -> group_type.GroupMemberPayload:
        """
        获取群成员信息。

        注意:
          - 该能力正在内邀接入中，仅白名单机器人可用（错误码 11253）。
          - 接口频率限制: 30 QPM。

        Args:
          group_openid (str): 群 openid。
          member_openid (str): 成员 openid。

        Returns:
          group_type.GroupMemberPayload: 群成员信息。
        """
        route = Route(
            "GET",
            "/v2/groups/{group_openid}/members/{member_openid}",
            group_openid=group_openid,
            member_openid=member_openid,
        )
        return await self._http.request(route)

    async def batch_remove_group_members(
            self,
            group_openid: str,
            member_openids: List[str],
            add_to_member_blacklist: bool = False,
    ) -> group_type.BatchRemoveMembersPayload:
        """
        批量移除群成员。

        注意:
          - 该能力正在内邀接入中，仅白名单机器人可用（错误码 11253）。
          - member_openids 单次最多 20 个。
          - 接口频率限制: 30 QPM。

        Args:
          group_openid (str): 群 openid。
          member_openids (List[str]): 需要移除的成员 member_openid 列表，单次最多 20 个。
          add_to_member_blacklist (bool): 是否同时加入群黑名单。. Defaults to False

        Returns:
          group_type.BatchRemoveMembersPayload: 含 remove_members_result 与 add_to_member_blacklist_fail_openids。
        """
        payload = {
            "member_openids": member_openids,
            "add_to_member_blacklist": add_to_member_blacklist,
        }
        route = Route("POST", "/v2/groups/{group_openid}/batch_remove_members", group_openid=group_openid)
        return await self._http.request(route, json=payload)

    async def get_join_request_list(
            self, group_openid: str, cursor: str = None, limit: int = 20
    ) -> group_type.JoinRequestListPayload:
        """
        获取入群申请列表。

        注意:
          - 需要机器人拥有群管理员身份。
          - 接口频率限制: 30 QPM。

        Args:
          group_openid (str): 群 openid。
          cursor (str): 分页游标，首次请求可不传或传空串。. Defaults to None
          limit (int): 单页数量，默认 20，最大 50。. Defaults to 20

        Returns:
          group_type.JoinRequestListPayload: 含 list 与 next_cursor。
        """
        params = {}
        if cursor is not None:
            params["cursor"] = cursor
        if limit is not None:
            params["limit"] = limit
        route = Route("GET", "/v2/groups/{group_openid}/join_request_list", group_openid=group_openid)
        return await self._http.request(route, params=params)

    async def approval_join_request(
            self,
            group_openid: str,
            member_openid: str,
            op: str,
            join_request_id: str = None,
            reject_reason: str = None,
            add_to_member_blacklist: bool = False,
    ) -> dict:
        """
        审批入群申请。

        注意:
          - 需要机器人拥有群管理员身份。
          - 接口频率限制: 60 QPM。

        Args:
          group_openid (str): 群 openid。
          member_openid (str): 申请人 openid。
          op (str): 审批动作，approve 通过 / decline 拒绝。
          join_request_id (str): 申请 ID。. Defaults to None
          reject_reason (str): 拒绝理由，仅 op=decline 时可填。. Defaults to None
          add_to_member_blacklist (bool): 是否同时加入群黑名单，仅 op=decline 时可填。. Defaults to False

        Returns:
          成功执行返回空字典 {}。
        """
        payload = {"op": op}
        if join_request_id is not None:
            payload["join_request_id"] = join_request_id
        if reject_reason is not None:
            payload["reject_reason"] = reject_reason
        if add_to_member_blacklist:
            payload["add_to_member_blacklist"] = add_to_member_blacklist
        route = Route(
            "POST",
            "/v2/groups/{group_openid}/approval_join_request/{member_openid}",
            group_openid=group_openid,
            member_openid=member_openid,
        )
        return await self._http.request(route, json=payload)

    async def create_join_approval_strategy(
            self,
            group_openids: List[str] = None,
            group_ids: List[Union[int, str]] = None,
            is_enable: str = "on",
            expire_at: str = None,
            remark: str = None,
    ) -> group_type.JoinApprovalStrategyCreatePayload:
        """
        创建入群自动审批策略。

        注意:
          - group_openids 与 group_ids 二选一（互斥），必填其一。
          - 一个机器人最多创建 20 个策略；需机器人拥有群管理员身份才生效。
          - 接口频率限制: 60 QPM。

        Args:
          group_openids (List[str]): 关联的群 openid 列表，最多 100 个；与 group_ids 互斥。. Defaults to None
          group_ids (List[int|str]): 关联的 QQ 群号列表，最多 100 个；与 group_openids 互斥。. Defaults to None
          is_enable (str): 是否启用策略，on 启用 / off 关闭。. Defaults to "on"
          expire_at (str): 过期时间（RFC3339），不传默认一年后过期。. Defaults to None
          remark (str): 策略备注，最多 255 个汉字。. Defaults to None

        Returns:
          group_type.JoinApprovalStrategyCreatePayload: 含 strategy_id/is_enable/expire_at。
        """
        payload: Dict[str, Any] = {"is_enable": is_enable}
        if group_openids is not None:
            payload["group_openids"] = group_openids
        if group_ids is not None:
            payload["group_ids"] = group_ids
        if expire_at is not None:
            payload["expire_at"] = expire_at
        if remark is not None:
            payload["remark"] = remark
        route = Route("POST", "/v2/groups/join_approval_strategy")
        return await self._http.request(route, json=payload)

    async def get_join_approval_strategies(
            self, cursor: str = None, limit: int = 20
    ) -> group_type.JoinApprovalStrategyListPayload:
        """
        查询入群自动审批策略列表。

        注意: 接口频率限制: 60 QPM。

        Args:
          cursor (str): 分页游标，首次请求可不传或传空串。. Defaults to None
          limit (int): 单页数量，默认 20，最大 50。. Defaults to 20

        Returns:
          group_type.JoinApprovalStrategyListPayload: 含 strategies 与 next_cursor。
        """
        params = {}
        if cursor is not None:
            params["cursor"] = cursor
        if limit is not None:
            params["limit"] = limit
        route = Route("GET", "/v2/groups/join_approval_strategy")
        return await self._http.request(route, params=params)

    async def update_join_approval_strategy(
            self,
            strategy_id: str,
            is_enable: str = None,
            expire_at: str = None,
            remark: str = None,
            group_action_op: str = None,
            group_action_openids: List[str] = None,
            group_action_ids: List[Union[int, str]] = None,
    ) -> group_type.JoinApprovalStrategyUpdatePayload:
        """
        修改入群自动审批策略。

        注意:
          - group_action_op 为 add/del 时，群标识形式须与创建时一致。
          - 接口频率限制: 60 QPM。

        Args:
          strategy_id (str): 策略 ID。
          is_enable (str): 是否启用策略，on / off。. Defaults to None
          expire_at (str): 过期时间（RFC3339）。. Defaults to None
          remark (str): 策略备注，最多 255 个汉字。. Defaults to None
          group_action_op (str): 关联群增删操作，add 新增 / del 删除。. Defaults to None
          group_action_openids (List[str]): 待操作的群 openid 列表；与 group_action_ids 互斥。. Defaults to None
          group_action_ids (List[int|str]): 待操作的 QQ 群号列表；与 group_action_openids 互斥。. Defaults to None

        Returns:
          group_type.JoinApprovalStrategyUpdatePayload: 含 is_enable/expire_at。
        """
        payload: Dict[str, Any] = {}
        if is_enable is not None:
            payload["is_enable"] = is_enable
        if expire_at is not None:
            payload["expire_at"] = expire_at
        if remark is not None:
            payload["remark"] = remark
        if group_action_op is not None:
            group_action: Dict[str, Any] = {"op": group_action_op}
            if group_action_openids is not None:
                group_action["group_openids"] = group_action_openids
            if group_action_ids is not None:
                group_action["group_ids"] = group_action_ids
            payload["group_action"] = group_action
        route = Route("PATCH", "/v2/groups/join_approval_strategy/{strategy_id}", strategy_id=strategy_id)
        return await self._http.request(route, json=payload)

    async def execute_join_approval_strategy(self, strategy_id: str) -> dict:
        """
        执行入群自动审批策略。

        对策略关联的全部群发起全量扫描，命中白名单号码的入群申请将自动审批通过。
        注意: 异步执行，约 10 分钟完成；接口频率限制: 60 QPM。

        Args:
          strategy_id (str): 策略 ID。

        Returns:
          成功执行返回空字典 {}。
        """
        route = Route("POST", "/v2/groups/join_approval_strategy/{strategy_id}/execute", strategy_id=strategy_id)
        return await self._http.request(route, json={})

    async def update_join_approval_strategy_whitelist(
            self,
            strategy_id: str,
            op: str,
            whitelist_users: List[str],
    ) -> group_type.WhitelistUsersPayload:
        """
        修改入群自动审批策略的白名单号码。

        注意:
          - whitelist_users 为 QQ 号码列表，须使用字符串类型，单次最多 10000 个。
          - 策略白名单号码总上限 10W。
          - 接口频率限制: 60 QPM。

        Args:
          strategy_id (str): 策略 ID。
          op (str): 操作类型，add 新增号码 / del 删除号码。
          whitelist_users (List[str]): QQ 号码列表（字符串），单次最多 10000 个。

        Returns:
          group_type.WhitelistUsersPayload: 含 strategy_id/whitelist_user_count/updated_at。
        """
        payload = {"op": op, "whitelist_users": whitelist_users}
        route = Route(
            "POST",
            "/v2/groups/join_approval_strategy/{strategy_id}/whitelist_users",
            strategy_id=strategy_id,
        )
        return await self._http.request(route, json=payload)

    async def delete_join_approval_strategy(self, strategy_id: str) -> dict:
        """
        删除入群自动审批策略。

        注意: 接口频率限制: 60 QPM。

        Args:
          strategy_id (str): 策略 ID。

        Returns:
          成功执行返回空字典 {}。
        """
        route = Route("DELETE", "/v2/groups/join_approval_strategy/{strategy_id}", strategy_id=strategy_id)
        return await self._http.request(route, json={})

    async def get_group_blacklist(
            self, group_openid: str, cursor: str = None, limit: int = 20
    ) -> group_type.GroupBlacklistPayload:
        """
        获取群黑名单列表。

        注意:
          - 该能力正在内邀接入中，仅白名单机器人可用（错误码 11253）。
          - 接口频率限制: 30 QPM。

        Args:
          group_openid (str): 群 openid。
          cursor (str): 分页游标，首次请求可不传或传空串。. Defaults to None
          limit (int): 单页数量，默认 20，最大 100。. Defaults to 20

        Returns:
          group_type.GroupBlacklistPayload: 含 users 与 next_cursor。
        """
        params = {}
        if cursor is not None:
            params["cursor"] = cursor
        if limit is not None:
            params["limit"] = limit
        route = Route("GET", "/v2/groups/{group_openid}/member_blacklist", group_openid=group_openid)
        return await self._http.request(route, params=params)

    async def update_group_blacklist(
            self,
            group_openid: str,
            op: str,
            member_openids: List[str],
    ) -> group_type.MemberBlacklistOpPayload:
        """
        添加/移出群黑名单。

        注意:
          - 该能力正在内邀接入中，仅白名单机器人可用（错误码 11253）。
          - 加入黑名单时目标成员不能仍在群中。
          - member_openids 单次最多 20 个。
          - 接口频率限制: 60 QPM。

        Args:
          group_openid (str): 群 openid。
          op (str): 操作类型，add 加入黑名单 / del 移出黑名单。
          member_openids (List[str]): 目标成员 openid 列表，单次最多 20 个。

        Returns:
          group_type.MemberBlacklistOpPayload: 含 fail_openids（操作失败的 openid）。
        """
        payload = {"op": op, "member_openids": member_openids}
        route = Route("POST", "/v2/groups/{group_openid}/member_blacklist", group_openid=group_openid)
        return await self._http.request(route, json=payload)

    async def get_restrict_chat_setting(self, group_openid: str) -> group_type.RestrictChatSettingPayload:
        """
        查询群禁言状态。

        返回群级禁言规则(global_rule)与当前处于禁言中的成员列表(members)。
        注意:
          - 需要机器人拥有群管理员身份。
          - 接口频率限制: 30 QPM。

        Args:
          group_openid (str): 群 openid。

        Returns:
          group_type.RestrictChatSettingPayload: 含 global_rule 与 members。
        """
        route = Route("GET", "/v2/groups/{group_openid}/restrict_chat_setting", group_openid=group_openid)
        return await self._http.request(route)

    async def set_restrict_chat_setting(
            self,
            group_openid: str,
            members: List[group_type.SetMemberMuteState],
    ) -> dict:
        """
        设置群成员禁言。

        注意:
          - 需要机器人拥有群管理员身份；最大禁言时长为 30 天。
          - members 单次设置不能超过 20 个。
          - 每个成员项结构: {"op": "add|update|del", "member_openid": "...", "mute_expire_at": "RFC3339"}；
            op=add/update 时只能操作普通成员，op=del 时 mute_expire_at 可传空串表示立即解除。
          - 接口频率限制: 60 QPM。

        Args:
          group_openid (str): 群 openid。
          members (List[group_type.SetMemberMuteState]): 用户禁言列表，单次最多 20 个。

        Returns:
          成功执行返回空字典 {}。
        """
        payload = {"members": members}
        route = Route("POST", "/v2/groups/{group_openid}/restrict_chat_setting", group_openid=group_openid)
        return await self._http.request(route, json=payload)

    async def get_menu(self) -> menu_type.MenuPayload:
        """
        获取全局自定义菜单配置。

        注意:
          - 该接口用于获取机器人当前已配置的全局自定义菜单。
          - 返回的菜单结构包含一级菜单项（MenuItem）和二级子菜单项（SubMenuItem）。
          - 子菜单项可以是普通跳转/回调动作，也可以是开关类型（Switch）。

        Returns:
          menu_type.MenuPayload: 一个包含菜单配置的字典数据。
        """
        route = Route("GET", "/v2/menu")
        return await self._http.request(route)

    async def put_menu(self, menu: menu_type.MenuPayload) -> dict:
        """
        修改全局自定义菜单。

        注意:
          - 自定义菜单仅支持 C2C（单聊）场景，设置后对所有用户生效，不支持按用户维度区分。
          - 传入的 menu 会覆盖原有的完整菜单配置（全量替换，非增量）。
          - 接口频率限制: 5 QPM。
          - items 最多 10 个；type=menu 的子菜单 sub_menu_items 最多 5 个，且不支持再嵌套。

        Args:
          menu (menu.MenuPayload): 完整的菜单配置。结构示例：
            {
              "items": [
                {
                  "name": "菜单A",
                  "type": "menu",
                  "sub_menu_items": [
                    {"name": "子项1", "type": "send_message", "send_message": "你好"},
                    {"name": "子项2", "type": "link", "link": "https://qq.com"}
                  ]
                },
                {
                  "name": "开关B",
                  "type": "switch",
                  "switch": {"switch_id": "switch_1"}
                }
              ]
            }

        Returns:
          成功执行返回空字典 {}。
        """
        route = Route("PUT", "/v2/menu")
        return await self._http.request(route, json={"menu": menu})

    async def get_panels(
            self,
            scope: str,
            cursor: str = "",
            limit: int = 20,
    ) -> panel_type.PanelListPayload:  # ← 单数 panel + PanelListPayload
        """
        查询指令面板列表（分页）。

        注意:
          - 必须传入 scope 参数进行场景筛选。
          - scope 可选值: c2c / group / channel / dm。
          - 接口频率限制: 30 QPM。
          - 按设置时间倒序排列。

        Args:
          scope (str): 生效场景。
          cursor (str): 分页游标，首次传空串。. Defaults to ""
          limit (int): 每页条数，最大 50。. Defaults to 20

        Returns:
          panel.PanelListPayload: 分页结果。
        """
        params = {"scope": scope, "cursor": cursor, "limit": limit}
        route = Route("GET", "/v2/panels")
        return await self._http.request(route, params=params)

    async def post_panel(
            self,
            scope: str,
            panel: panel_type.PanelPayload,
            target_type: str = "all",
            user_openids: List[str] = None,
            group_openids: List[str] = None,
    ) -> panel_type.PanelCreateResponsePayload:
        """
        创建指令面板。

        注意:
          - 支持 c2c（单聊）、group（群聊）、channel（文字子频道）、dm（频道私信）四种场景。
          - channel 和 dm 场景仅支持全局配置（target_type 只能为 all）。
          - 一个机器人最多创建 20 个指令面板。
          - 接口频率限制: 10 QPM。

        Args:
          scope (str): 生效场景，可选值: c2c / group / channel / dm。
          panel (panel.PanelPayload): 面板配置内容。items 最多 20 个，每个 item 的 name 最多 14 字符、desc 最多 30 字符。
          target_type (str): 作用范围，可选值: all / specific。仅 c2c 和 group 支持 specific。. Defaults to "all"
          user_openids (List[str]): 用户 openid 列表，仅 c2c + target_type=specific 时有效，最多 20 个。. Defaults to None
          group_openids (List[str]): 群 openid 列表，仅 group + target_type=specific 时有效，最多 20 个。. Defaults to None

        Returns:
          panel.PanelCreateResponsePayload: 包含新创建的 panel_id。

        Raises:
          40030008: URL 格式错误（link 必须以 https:// 开头）
          40030009: 指令面板操作进行中，请稍后重试（并发冲突）
          40030011: 生效场景不合法（scope 仅支持 c2c/group/channel/dm）
          40030012: 生效范围不合法（channel/dm 仅支持 all）
          40030013: 超出数量限制（最多 20 个面板）
          40030015: 面板元素类型不合法（type 仅支持 command/link）
          40030021: 全局面板不支持添加指定关联对象（target_type=all 不支持 specific 操作）
        """
        payload = {
            "scope": scope,
            "target_type": target_type,
            "panel": panel,
        }
        if user_openids is not None:
            payload["user_openids"] = user_openids
        if group_openids is not None:
            payload["group_openids"] = group_openids

        route = Route("POST", "/v2/panels")
        return await self._http.request(route, json=payload)

    async def get_panel_detail(self, panel_id: str) -> panel_type.PanelDetailResponsePayload:
        """
        查询指定指令面板的完整配置详情。

        注意:
          - 返回面板内容、生效场景、生效范围，以及关联的用户或群 openid 列表。
          - 接口频率限制: 30 QPM。

        Args:
          panel_id (str): 面板 ID。

        Returns:
          panel_type.PanelDetailResponsePayload: 面板详情。

        Raises:
          40030006: 指令面板不存在（确认 panel_id 是否正确）
        """
        route = Route("GET", "/v2/panels/{panel_id}", panel_id=panel_id)
        return await self._http.request(route)

    async def put_panel(
            self,
            panel_id: str,
            panel_data: panel_type.PanelPayload,
    ) -> panel_type.PanelUpdateResponsePayload:
        """
        修改指定指令面板的配置内容。

        注意:
          - 传入的 panel 会覆盖原有的面板元素列表和备注，不影响已关联的用户/群列表。
          - 接口频率限制: 10 QPM。

        Args:
          panel_id (str): 面板 ID。
          panel_data (panel_type.PanelPayload): 面板配置内容。items 最多 20 个；
            PanelItem 字段:
              name (str): 元素名称，最多 14 个字符，约 7 个中文汉字；
              desc (str): 元素描述，最多 30 个字符，约 15 个中文汉字；
              type (str): 元素类型，可选值: command（指令）| link（链接跳转）；
              only_admin (bool): 是否仅管理员可操作；
              link (str): 跳转链接 URL，仅 type=link 时有效，必须以 https:// 开头。
            remark (str): 面板备注，最多 255 个字符，不对用户展示；
            version (int): 当前版本号。

        Returns:
          panel_type.PanelUpdateResponsePayload: 包含本次修改后的面板版本号。

        Raises:
          40030006: 指令面板不存在（确认 panel_id 是否正确）
          40030008: URL 格式错误（link 必须以 https:// 开头）
          40030009: 指令面板操作进行中，请稍后重试（存在并发操作冲突）
          40030013: 超出数量限制（请减少请求数量）
          40030015: 面板元素类型不合法（type 仅支持 command/link）
          40030016: 必填字段缺失
          40030018: 当前场景不支持此操作
          40030020: 内容存在安全风险，请修改后重试
          40030021: 全局面板不支持添加指定关联对象
        """
        route = Route("PUT", "/v2/panels/{panel_id}", panel_id=panel_id)
        return await self._http.request(route, json={"panel": panel_data})

    async def delete_panel(self, panel_id: str) -> dict:
        """
        删除指定的指令面板。

        注意:
          - 删除后该面板不再对任何用户或群生效。
          - 接口频率限制: 10 QPM。

        Args:
          panel_id (str): 面板 ID。

        Returns:
          dict: 成功执行返回空字典 {}。

        Raises:
          40030006: 指令面板不存在（确认 panel_id 是否正确）
        """
        route = Route("DELETE", "/v2/panels/{panel_id}", panel_id=panel_id)
        return await self._http.request(route)

    async def put_panel_target(
            self,
            panel_id: str,
            op: str,
            user_openids: Optional[List[str]] = None,
            group_openids: Optional[List[str]] = None,
    ) -> dict:
        """
        修改指定指令面板的关联对象（添加或删除关联的用户/群）。

        注意:
          - c2c 场景操作用户 openid，group 场景操作群 openid。
          - channel 和 dm 场景为全局配置，不支持此操作。
          - 接口频率限制: 10 QPM。

        Args:
          panel_id (str): 面板 ID。
          op (str): 操作类型，"add" 为添加关联，"del" 为删除关联。
          user_openids (Optional[List[str]]): C2C 场景，要添加/删除的用户 openid 列表。
          group_openids (Optional[List[str]]): 群场景，要添加/删除的群 openid 列表。

        Returns:
          dict: 成功执行返回空字典 {}。

        Raises:
          40030006: 指令面板不存在
          40030009: 指令面板操作进行中，请稍后重试
          40030012: 生效范围不合法
          40030013: 超出数量限制（最多 1000 个）
        """
        payload = {"op": op}
        if user_openids:
            payload["user_openids"] = user_openids
        if group_openids:
            payload["group_openids"] = group_openids
        route = Route("PUT", "/v2/panels/{panel_id}/target", panel_id=panel_id)
        return await self._http.request(route, json=payload)