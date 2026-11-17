# -*- coding: utf-8 -*-
from enum import Enum
from typing import List, TypedDict

from .gateway import MessagePayload
from .inline import Keyboard


class Attachment(TypedDict):
    url: str


class Thumbnail(TypedDict):
    url: str  # 图片地址


class EmbedField(TypedDict):
    name: str


class Embed(TypedDict, total=False):
    title: str  # 标题
    prompt: str  # 消息弹窗内容
    thumbnail: Thumbnail  # 缩略图
    fields: List[EmbedField]  # 消息创建时间


class ArkObjKv(TypedDict):
    key: str
    value: str


class ArkObj(TypedDict):
    obj_kv: List[ArkObjKv]


class ArkKv(TypedDict, total=False):
    key: str
    value: str
    obj: List[ArkObj]


class Ark(TypedDict):
    template_id: int
    kv: List[ArkKv]


class Reference(TypedDict):
    message_id: str
    ignore_get_message_error: bool


class MessageMarkdownParams(TypedDict):
    key: str
    values: List[str]


class MarkdownPayload(TypedDict, total=False):
    custom_template_id: str
    params: List[MessageMarkdownParams]
    content: str


class KeyboardPayload(TypedDict, total=False):
    id: str
    content: Keyboard | dict


class Media(TypedDict):
    file_uuid: str  # 文件ID
    file_info: str  # 文件信息，用于发消息接口的media字段使用
    ttl: int  # 有效期，标识剩余多少秒到期，到期后 file_info 失效，当等于 0 时，表示可长期使用


class MessageCardContent(TypedDict):
    """图文卡片(card.type='tuwen')的内容承载对象。"""

    title: str  # 标题，1-50 字符
    description: str  # 描述，1-200 字符
    url: str  # 跳转链接，必须为 HTTPS，长度 <= 1024
    pic_url: str  # 图片链接，必须为 HTTPS，长度 <= 1024


class MessageCard(TypedDict):
    """图文卡片消息(msg_type=8)的 card 字段。"""

    type: str  # 卡片类型，当前仅 tuwen（图文卡片）
    content: MessageCardContent


# 群聊 @全体成员的标记，放在文本/markdown 内容里（官方 2026-10-26 新增）。
# 限制：机器人需为该群管理员，且每个群每天仅可发送 1 次。
AT_ALL = "<qqbot-at-everyone />"


class Message(MessagePayload):
    edited_timestamp: str
    mention_everyone: str
    attachments: List[Attachment]
    embeds: List[Embed]
    ark: Ark
    message_reference: Reference
    markdown: MarkdownPayload
    keyboard: KeyboardPayload


class TypesEnum(Enum):
    around = "around"
    before = "before"
    after = "after"
    latest = ""


class MessagesPager(TypedDict):
    type: TypesEnum
    id: str
    limit: str


class DmsPayload(TypedDict):
    guild_id: str  # 注意，这里是私信会话的guild_id， 每个私信会话居然是个单独的guild
    channel_id: str
    creat_time: str


class DMOriginalAuthor(TypedDict):
    id: str
    username: str
    bot: bool


class DeletedMessage(TypedDict):
    guild_id: str
    channel_id: str
    id: str
    author: DMOriginalAuthor


class DeletionOperator(TypedDict):
    id: str


class DeletedMessageInfo(TypedDict):
    message: DeletedMessage
    op_user: DeletionOperator


class FileType(Enum):
    image = 1
    video = 2
    audio = 3
    file = 4


class GroupMessageType(Enum):
    text = 0
    text_image = 1
    markdown = 2
    ark = 3
    embed = 4
    media = 7
    card = 8  # 图文卡片（官方 2026-10-28 新增）


class StreamMessageExtInfo(TypedDict, total=False):
    ref_idx: str  # 引用消息索引，对应消息事件 ext 里的 msg_idx 与 ref_msg_idx


class StreamMessage(TypedDict):
    id: str  # 消息ID；首条为 stream_msg_id，用于后续分片
    timestamp: str  # 消息发送时间，RFC3339 格式
    ext_info: StreamMessageExtInfo  # 扩展信息
    remain_msg_len: int  # 流式消息剩余长度（字符数）


class UploadPart(TypedDict):
    index: int  # 分片序号，从 0 开始
    presigned_url: str  # 预签名上传 URL，客户端通过 HTTP PUT 将分片数据上传到此 URL
    block_size: str  # 该分块的大小（字节）


class UploadConfig(TypedDict, total=False):
    concurrency: int  # 上传并发数，默认 1
    retry_timeout: int  # 重试超时时间（秒），默认 300
    retry_delay: int  # 重试延迟（秒），默认 1


class UploadPrepareResult(TypedDict):
    upload_id: str  # 上传任务 ID，后续分片上传和完成合并时需携带
    block_size: str  # 分块大小（字节），默认 5MB
    parts: List[UploadPart]  # 分片列表，每个分片含预签名上传 URL
    upload_config: UploadConfig  # 上传配置，由后台下发控制客户端上传行为


class MediaImagePrepareResult(TypedDict):
    """POST /v2/media-images/prepare 的响应：申请图片上传任务。"""

    upload_id: str  # 上传任务 ID，4 小时内有效
    presigned_url: str  # 预签名上传 URL，用于 PUT 直传图片二进制
    expires_in: int  # 预签名 URL 有效期（秒）


class MediaImageUploadResult(TypedDict):
    """POST /v2/media-images/complete 的响应：完成图片上传。"""

    image_id: str  # 图片 ID，用于查询与删除
    url: str  # Markdown 引用链接：qqbot-media://image/v1/<token>
    ttl: int  # 滑动有效期窗口（秒），90 天未被引用则失效
    preview_url: str  # 临时预览链接，短时效，勿持久化


class MediaImageInfo(TypedDict):
    """素材图片列表中的单张图片信息。"""

    image_id: str
    url: str  # Markdown 引用链接
    file_name: str
    preview_url: str  # 临时预览链接，短时效
    created_at: int  # 上传时间，Unix 秒
    expires_at: int  # 过期时间，Unix 秒；每次被引用后顺延


class MediaImageListPayload(TypedDict):
    """GET /v2/media-images 的响应。"""

    images: List[MediaImageInfo]
    next_cursor: str  # 下一页游标，为空表示末页
    total: int  # 当前有效图片总数
