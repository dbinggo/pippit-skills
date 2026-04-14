---
name: pippit-skill
description: 在 Pippit 平台上完成社媒视频定时发布、任务管理和投稿数据分析。用于用户提到 Pippit、发布视频到 TikTok/Facebook/Instagram、查询或配置 access key、检查平台账号绑定、上传视频、创建/更新/删除/查看发布任务、查看社媒投稿数据时。仅处理视频，不处理图片或其他素材。
---

# Pippit 社媒发布

通过 Pippit 的 Skill OpenAPI 完成视频上传、社媒账号检查、批量发布、任务 CRUD 和投稿数据分析。

Pippit 默认站点是 `https://www.pippit.ai`。这个 skill 只服务于社媒视频发布场景，目标平台是 TikTok、Facebook Page、Instagram。

## 前置要求

先按下面顺序检查 access key：

1. 环境变量 `PIPPIT_ACCESS_KEY`
2. 环境变量 `PippitAccessKey`
3. 本地缓存文件里的 `PippitAccessKey`

推荐长期保存成 `PippitAccessKey`，这样用户开新 Thread 时不需要再次明文给出 AK。

环境变量示例：

```bash
export PIPPIT_ACCESS_KEY="your-access-key"
```

可选：

```bash
export PIPPIT_OPENAPI_BASE="https://www.pippit.ai"
```

如果用户刚提供了 AK，不要只在当前命令里临时使用；应优先把它保存成可复用的本地 `PippitAccessKey`，再继续后续流程。默认使用：

```bash
python3 {baseDir}/scripts/save_access_key.py --access-key "your-access-key"
```

默认会写入 `$CODEX_HOME/pippit-skill/secrets.json`，键名固定为 `PippitAccessKey`。后续新 Thread 优先复用这个本地缓存，不需要用户再次把 AK 明文贴出来。

如果以上位置都没有可用 key，第一步先引导用户去 [Pippit](https://www.pippit.ai) 获取 AK，然后再继续后续发布流程。不要伪造 access key，也不要假设本地已有可用 key。

如果用户没有绑定任何社媒平台账号，先引导用户去 [Pippit](https://www.pippit.ai) 完成平台绑定，再继续发布。

## 核心流程

按下面顺序执行，除非用户明确只想做其中一步：

1. 先检查本地是否已有可复用的 `PippitAccessKey`。
2. 如果没有，再引导用户去 [Pippit](https://www.pippit.ai) 获取 AK。
3. 如果用户新提供了 access key，先保存为本地 `PippitAccessKey`，再继续后续流程。
4. 明确发布目标：
   - 发哪个视频文件
   - 发到哪个平台
   - 用哪个绑定账号发布
   - 标题或 caption 是什么
   - 发布时间是什么
   - 预计吸引什么受众
   - 是否有平台特定设置，例如 TikTok 隐私、Instagram 协作者、Facebook reels/video 类型
5. 调用 `list_user_platform_account.py` 获取用户已绑定的平台账号。
6. 如果没有可用账号，停止并引导去站点绑定。
7. 调用 `upload_file.py` 上传本地视频，拿到 `asset_id`。
8. 调用 `batchcreate_schedule_task.py` 创建发布任务。一次请求最多 10 条。
9. 如用户要查看、修改、取消或删除任务，使用对应的 CRUD 脚本。
10. 如用户要看投稿效果，调用 `list_videos.py` 查看分析数据。

## 交互原则

- 只处理视频。用户给图片、文档、音频时，明确说明这个 skill 不支持。
- 默认先复用用户提供的标题、卖点和发布时间，不要擅自重写营销文案。
- 发布只允许定时发布；如果用户只说“现在发”或“立即发”，也要先补一个明确发布时间，再调用脚本。
- 发现本地已有 `PippitAccessKey` 时，直接复用，不要要求用户在新 Thread 再次粘贴 access key。
- 用户新提供 access key 后，默认立即保存；回复里不要重复明文回显整段 access key。
- 如果用户没有给标题或 caption，但明确希望你代拟，可以基于目标受众和卖点补一个简洁版本。
- 涉及真正发出内容前，如果你补写了标题、caption 或平台专属参数，先向用户复述关键发布信息。
- 当用户只说“帮我发到 TikTok/Facebook/Ins”时，优先补齐最小必要信息，不要一口气抛很多开放问题。

最小必要信息：

- 视频文件路径
- 平台
- 平台账号
- 标题或 caption
- 发布时间

常见补充信息：

- 目标受众
- TikTok 隐私、是否允许评论/合拍/拼接
- Instagram 是否发 Reels、是否同步 Feed、是否有协作者
- Facebook Page 发 reels 还是普通 video、是否补 description

## 可用脚本

- `scripts/list_user_platform_account.py`
  读取当前 access key 对应用户已绑定的平台账号。
- `scripts/save_access_key.py --access-key xxx`
  保存本地 `PippitAccessKey`，供后续新 Thread 直接复用。
- `scripts/upload_file.py /path/to/video.mp4`
  上传视频并返回 `asset_id`。
- `scripts/batchcreate_schedule_task.py ...`
  创建定时发布任务，默认硬编码 `publish_type=2`、`task_type=1`、`action_type=2`、`action_from=0`、`file_type=1`，且必须传发布时间。
- `scripts/list_schedule_task.py`
  查询当前任务列表；必须传平台和 `platform_user_id`，默认查询过去 30 天到未来 31 天。仅传时间窗口时接口很可能返回空数组。
- `scripts/update_schedule_task.py`
  更新定时发布任务，默认沿用发布链路固定字段，且必须传发布时间。
- `scripts/delete_schedule_task.py --ids TASK_ID`
  删除任务。
- `scripts/list_videos.py`
  拉取投稿分析数据。

## 使用方法

### 0. 保存 Access Key

```bash
python3 {baseDir}/scripts/save_access_key.py --access-key "your-access-key"
```

### 1. 查询已绑定账号

```bash
python3 {baseDir}/scripts/list_user_platform_account.py
```

### 2. 上传视频

```bash
python3 {baseDir}/scripts/upload_file.py /path/to/video.mp4
```

### 3. 创建发布任务

定时发布到 TikTok：

```bash
python3 {baseDir}/scripts/batchcreate_schedule_task.py \
  --platform tiktok \
  --platform-user-id 123456789 \
  --asset-id asset_xxx \
  --title "New summer drop" \
  --schedule-time "2026-04-15T20:00:00+08:00"
```

定时发布到 Instagram：

```bash
python3 {baseDir}/scripts/batchcreate_schedule_task.py \
  --platform instagram \
  --platform-user-id 987654321 \
  --asset-id asset_xxx \
  --title "Behind the scenes" \
  --schedule-time "2026-04-15T20:00:00+08:00"
```

需要补充平台专属复杂字段时，使用平台 JSON 参数覆盖：

```bash
python3 {baseDir}/scripts/batchcreate_schedule_task.py \
  --platform tiktok \
  --platform-user-id 2760330292740 \
  --asset-id 7628276784362275344 \
  --title "123" \
  --schedule-time "2026-04-13T09:03:00+08:00" \
  --disable-duet \
  --disable-stitch \
  --tiktok-json '{"anchors":[],"is_disclose_video_content":false,"is_promote_own_brand":false,"is_promote_other_brand":false}'
```

### 4. 查看任务

```bash
python3 {baseDir}/scripts/list_schedule_task.py \
  --platform tiktok \
  --platform-user-id 123456789
```

### 5. 更新任务

```bash
python3 {baseDir}/scripts/update_schedule_task.py \
  --id 10001 \
  --platform tiktok \
  --platform-user-id 123456789 \
  --asset-id asset_xxx \
  --title "Updated title" \
  --schedule-time "2026-04-16T09:30:00+08:00"
```

### 6. 删除任务

```bash
python3 {baseDir}/scripts/delete_schedule_task.py --ids 10001 10002
```

### 7. 查看投稿数据

```bash
python3 {baseDir}/scripts/list_videos.py \
  --platform tiktok \
  --platform-user-id 123456789 \
  --start-time-sec 1711929600 \
  --end-time-sec 1714521600
```

## 平台约定

- `tiktok` 对应 `PlatformType=1`
- `facebook` 或 `facebook-page` 对应 `PlatformType=301`
- `instagram` 或 `ins` 对应 `PlatformType=311`
- 上传视频时 `asset_type=1`
- 社媒发布任务 `task_type=1`
- 默认 `action_type=2`
- 默认 `action_from=0`
- 默认 `file_type=1`

Instagram 和 Facebook 只支持视频场景时，默认按 reels/video 相关类型发起；如果用户给了更具体的平台参数，优先使用用户参数。

## 请求体补充

复杂平台参数不要硬猜。需要更完整字段时，先读 [references/api.md](references/api.md) 里每个平台的“入口字段、适用场景、字段说明、最小示例、扩展示例”：

- TikTok 发布参数
- Instagram 发布参数
- Facebook Page 发布参数
- 任务 CRUD 请求体
- 投稿数据分析请求体

## 输出要求

- 查询绑定账号时：清楚列出平台名、`platform_user_id`、昵称、状态、绑定时间。
- 上传完成时：返回 `asset_id`，必要时连同 `download_url`、`cover_url` 一起展示。
- 创建任务时：返回每条请求对应的结果，标明成功失败。
- 查询任务时：优先展示任务 ID、平台、账号、发布时间、状态、标题。
- 如果任务列表返回空，先检查是否传了平台和 `platform_user_id`；当前链路里这是任务查询的必要筛选条件。
- 数据分析时：优先展示视频标题、平台、发布时间、播放量、点赞、评论、分享、互动率。

## 注意事项

- 鉴权方式是 `Authorization: Bearer <PIPPIT_ACCESS_KEY>`。
- 默认域名是 `https://www.pippit.ai`。
- 不要尝试替用户查询或生成 access key。正确流程是先检查本地 `PippitAccessKey`，没有再引导用户去 [Pippit](https://www.pippit.ai) 获取 AK；一旦用户提供，就保存后再使用。
- 社媒 skill 上传接口是 `/api/biz/v1/skill/upload_file`。
- 发布 skill 接口是 `/api/biz/v1/publish/skill/...`。
- 分析 skill 接口是 `/api/biz/v1/analytics/skill/videos`。
- 绑定账号 skill 接口是 `/api/biz/v1/common/skill/list_user_platform_account`。
- 平台复杂字段优先用 `--tiktok-json`、`--instagram-json`、`--facebook-json` 覆盖，不要整包传完整请求。
