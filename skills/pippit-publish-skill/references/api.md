# Pippit Skill API 参考

只收录这个 skill 直接依赖的最小接口和字段，便于按需查看。

## 域名与鉴权

- Base URL：`https://www.pippit.ai`
- Header：`Authorization: Bearer <PIPPIT_ACCESS_KEY>`
- 成功响应统一按 `{ "ret": "0", "data": ... }` 处理
- access key 不通过 skill 查询；先检查本地是否已有 `PippitAccessKey`，没有再引导用户去 [Pippit](https://www.pippit.ai) 获取 AK，由用户提供后优先保存再使用。

## 关键接口

### 1. 查询用户已绑定平台账号

- 路径：`POST /api/biz/v1/common/skill/list_user_platform_account`
- 请求体：`{}`
- 返回重点：
  - `platform_name`
  - `platform_user_id`
  - `platform_nick_name`
  - `platform_email`
  - `status`
  - `binding_time`
  - `avatar_url`

### 2. 上传视频

- 路径：`POST /api/biz/v1/skill/upload_file`
- 表单字段：
  - `file`
  - `asset_type=1`
- `asset_type` 枚举：
  - `1 = Video`
  - `2 = Image`
  - `3 = Document`
  - `4 = Audio`
- 返回重点：
  - `asset_id`
  - `download_url`
  - `cover_url`
  - `duration_ms`
  - `mime`

### 3. 批量创建发布任务

- 路径：`POST /api/biz/v1/publish/skill/batchcreate_schedule_task`
- 一次最多 10 条
- 顶层结构：

```json
{
  "requests": [
    {
      "task_type": 1,
      "publish_media_param": {
        "platform_type": 1,
        "publish_type": 1,
        "platform_user_ids": ["123"],
        "file_type": 1,
        "asset_id_list": ["asset_xxx"],
        "schedule_time": 1775547801000,
        "action_type": 2,
        "action_from": 0,
        "publish_tiktok_param": {
          "title": "caption here",
          "urls": [],
          "anchors": [],
          "privacy_level": 1,
          "disable_comment": false,
          "disable_duet": true,
          "disable_stitch": true,
          "asset_id_list": ["asset_xxx"],
          "schedule_time": 1775547801000,
          "is_brand_organic": false,
          "is_branded_content": false
        }
      }
    }
  ]
}
```

### 4. 发布任务 CRUD

- 查询：`POST /api/biz/v1/publish/skill/list_schedule_task`
- 更新：`POST /api/biz/v1/publish/skill/update_schedule_task`
- 删除：`POST /api/biz/v1/publish/skill/delete_schedule_task`

常用字段：

- `task_type=1` 表示社媒发布
- `action_type=2` 默认直接发布
- `action_from=0` 当前脚本固定写死
- `file_type=1` 当前脚本固定写死
- `platform_user_ids`
  - 实际查询时属于必填字段
  - 结构为 `{ "<platform_type>": ["<platform_user_id>"] }`
  - 仅传时间窗口而不传平台账号筛选时，接口可能直接返回空数组
- `status_list`
  - `1 = Pending`
  - `2 = Processing`
  - `3 = Done`
  - `4 = Failed`
  - `5 = Canceled`
  - `6 = Init`
  - `7 = PartialSuccess`
  - `8 = Queueing`

### 5. 投稿分析

- 路径：`POST /api/biz/v1/analytics/skill/videos`
- 顶层结构：

```json
{
  "start_time_sec": 1711929600,
  "end_time_sec": 1714521600,
  "account_list": {
    "platform_type": 1,
    "platform_user_ids": ["123"]
  },
  "force_refresh": false
}
```

## 平台枚举

- `TikTok = 1`
- `FacebookPage = 301`
- `Instagram = 311`

脚本中接受这些别名：

- `tiktok`
- `facebook`
- `facebook-page`
- `ins`
- `instagram`

## 发布类型枚举

- `publish_type`
  - `1 = Now`
  - `2 = Schedule`
- `task_type`
  - `1 = PublishMedia`
- `action_type`
  - `1 = Save`
  - `2 = Publish`

## 平台专属参数

平台额外参数统一放在对应平台 JSON 中：

- TikTok: `--tiktok-json`, 对应 `publish_tiktok_param`
- Instagram: `--instagram-json`, 对应 `publish_instagram_param`
- Facebook Page: `--facebook-json`, 对应 `publish_facebook_param`

顶层 `publish_media_param` 只保留通用字段。平台私有能力不要塞到顶层，避免不同平台之间互相污染。

### TikTok

入口字段：`publish_tiktok_param`

适用场景：

- 发 TikTok 视频
- 控制评论、合拍、拼接、隐私权限
- 标记品牌合作或品牌自有内容
- 需要挂商品锚点时补 `anchors`

字段说明：

| 字段 | 类型 | 说明 | 常见取值/默认 |
| --- | --- | --- | --- |
| `title` | string | 视频标题或 caption | 建议直接传自然语言标题 |
| `privacy_level` | int | 可见性配置 | `1=PublicToEveryOne` `2=MutualFollowFriends` `3=SelfOnly` `4=FollowerOfCreator` |
| `disable_comment` | bool | 是否关闭评论 | 默认按脚本参数或平台 JSON 透传 |
| `disable_duet` | bool | 是否关闭合拍 | 默认按脚本参数或平台 JSON 透传 |
| `disable_stitch` | bool | 是否关闭拼接 | 默认按脚本参数或平台 JSON 透传 |
| `video_cover_timestamp_ms` | int | 封面抽帧时间，单位毫秒 | 例如 `3000` |
| `asset_id_list` | string[] | 平台侧素材列表 | 通常与顶层 `asset_id_list` 保持一致 |
| `schedule_time` | int | 平台侧发布时间，毫秒时间戳 | 通常与顶层 `schedule_time` 保持一致 |
| `urls` | string[] | 通过远程 URL 发稿时使用 | 已有 `asset_id_list` 时通常传空数组 |
| `anchors` | object[] | 平台锚点能力 | 商品锚点见下方示例 |
| `is_branded_content` | bool | 是否标记为品牌合作内容 | 常见为 `false` |
| `is_brand_organic` | bool | 是否标记为品牌自有内容 | 常见为 `false` |
| `is_disclose_video_content` | bool | 业务扩展字段 | 当前链路透传，按平台要求填写 |
| `is_promote_own_brand` | bool | 业务扩展字段 | 当前链路透传，按平台要求填写 |
| `is_promote_other_brand` | bool | 业务扩展字段 | 当前链路透传，按平台要求填写 |
| `media_type` | int | 媒体类型 | `1=Video` `2=Image`，当前 skill 固定视频场景，通常不需要额外传 |

推荐最小 JSON：

```json
{
  "privacy_level": 1,
  "disable_comment": false,
  "disable_duet": true,
  "disable_stitch": true
}
```

带商品锚点的示例：

```json
{
  "privacy_level": 1,
  "disable_comment": false,
  "disable_duet": true,
  "disable_stitch": true,
  "anchors": [
    {
      "type": 1,
      "shop": {
        "product_id": "7212345678901234567",
        "keyword": "summer dress"
      }
    }
  ]
}
```

### Instagram

入口字段：`publish_instagram_param`

适用场景：

- 发 Instagram Reels
- 发 Instagram 普通视频帖
- 配置协作者、人物标签、商品标签

字段说明：

| 字段 | 类型 | 说明 | 常见取值/默认 |
| --- | --- | --- | --- |
| `title` | string | Instagram caption | 最长 2200 字符 |
| `media_type` | int | 发布类型 | `1=Reels` `2=Image` `3=Video`，当前 skill 常用 `1` 或 `3` |
| `audio_name` | string | Reels 音频名称 | 仅 `media_type=1` 时有意义 |
| `thumb_offset_ms` | int | 封面抽帧时间，单位毫秒 | 例如 `1000` |
| `share_to_feed` | bool | Reels 是否同步到 Feed | Reels 场景常见为 `true` |
| `collaborators` | string[] | 协作者用户名列表 | 例如 `["brand_a","creator_b"]` |
| `user_tags` | object[] | 人物标签列表 | 结构见下方示例，`x/y` 为 0-100 |
| `product_tags` | object[] | 商品标签列表 | 结构见下方示例，`x/y` 为 0-100 |

推荐最小 JSON：

```json
{
  "media_type": 1,
  "share_to_feed": true
}
```

带协作者和人物标签的示例：

```json
{
  "media_type": 1,
  "share_to_feed": true,
  "collaborators": ["brand_official"],
  "user_tags": [
    {
      "username": "brand_official",
      "x": 48,
      "y": 35
    }
  ]
}
```

带商品标签的示例：

```json
{
  "media_type": 1,
  "share_to_feed": true,
  "product_tags": [
    {
      "product_id": "gid://shopify/Product/1234567890",
      "x": 42,
      "y": 58
    }
  ]
}
```

### Facebook Page

入口字段：`publish_facebook_param`

适用场景：

- 发 Facebook Page Reels
- 发 Facebook Page 普通视频帖
- 通过 `description` 补正文或 hashtag

字段说明：

| 字段 | 类型 | 说明 | 常见取值/默认 |
| --- | --- | --- | --- |
| `title` | string | 标题 | 普通视频帖和部分 reels 场景可用 |
| `description` | string | 正文或补充说明 | 可放 hashtag、活动文案 |
| `media_type` | int | 发布类型 | `1=Reels` `2=Image` `3=Video`，当前 skill 常用 `1` 或 `3` |

推荐最小 JSON：

```json
{
  "media_type": 1,
  "description": "#newdrop #behindthescenes"
}
```

普通视频帖示例：

```json
{
  "media_type": 3,
  "title": "Product walkthrough",
  "description": "Watch the full demo."
}
```

## 建议用法

- access key 不走脚本查询；先检查本地 `PippitAccessKey`，没有再引导用户去 [Pippit](https://www.pippit.ai) 获取 AK；用户一旦提供，优先保存后再使用。
- 简单单平台发布：直接用脚本参数构造请求。
- TikTok/Instagram/Facebook Page 的复杂字段用 `--tiktok-json`、`--instagram-json`、`--facebook-json` 覆盖。
- 查询任务时，务必传平台和 `platform_user_id`；不要只传时间窗口，否则经常查不到结果。
- 如果字段属于平台私有能力，优先放进对应平台 JSON，不要塞到顶层 `publish_media_param`。
- 更新任务时，如果只改一两个字段但不确定旧值，先 `list_schedule_task.py` 看现有任务，再构造更新请求。
