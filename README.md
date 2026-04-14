# Pippit Skill

在 Pippit 平台上完成社媒视频定时发布、任务管理和投稿数据分析的 Skill。

这个 README 面向人阅读，用来帮助维护者、协作者和首次接手这个 skill 的同学快速理解它怎么用。真正给 Codex 使用的运行说明在 [SKILL.md](./SKILL.md)。

## 这个 Skill 能做什么

- 读取和复用 `PippitAccessKey`
- 查询用户已经绑定的 TikTok、Facebook Page、Instagram 账号
- 上传本地视频，获取 `asset_id`
- 创建定时发布任务
- 查询、更新、删除发布任务
- 拉取已发布视频的分析数据

这个 skill 只处理视频，不处理图片、音频、文档或其他素材。

## 支持的平台

- TikTok
- Facebook Page
- Instagram

平台别名约定：

- `tiktok` -> `PlatformType=1`
- `facebook` / `facebook-page` -> `PlatformType=301`
- `instagram` / `ins` -> `PlatformType=311`

## 目录结构

```text
pippit-skill/
├── SKILL.md
├── README.md
├── agents/
│   └── openai.yaml
├── references/
│   └── api.md
└── scripts/
    ├── save_access_key.py
    ├── list_user_platform_account.py
    ├── upload_file.py
    ├── batchcreate_schedule_task.py
    ├── list_schedule_task.py
    ├── update_schedule_task.py
    └── delete_schedule_task.py
```

## 前置要求

### 1. 获取 Pippit Access Key

默认站点是 [Pippit](https://www.pippit.ai)。

这个 skill 会按下面顺序查找 access key：

1. 环境变量 `PIPPIT_ACCESS_KEY`
2. 环境变量 `PippitAccessKey`
3. 本地缓存文件中的 `PippitAccessKey`

如果用户刚提供了新的 access key，推荐立刻保存到本地缓存，而不是只在当前命令里临时使用。

```bash
python3 scripts/save_access_key.py --access-key "your-access-key"
```

默认会写入：

```bash
$CODEX_HOME/pippit-skill/secrets.json
```

### 2. 绑定平台账号

真正发布前，用户必须先在 Pippit 后台绑定好目标社媒账号。没有绑定账号时，后续上传和发布都不应该继续执行。

## 推荐工作流

### 步骤 1：保存或检查 Access Key

```bash
python3 scripts/save_access_key.py --access-key "your-access-key"
```

### 步骤 2：查询已绑定账号

```bash
python3 scripts/list_user_platform_account.py
```

建议优先确认这几个字段：

- 平台名
- `platform_user_id`
- 昵称
- 状态
- 绑定时间

### 步骤 3：上传视频

```bash
python3 scripts/upload_file.py /path/to/video.mp4
```

成功后应重点记录：

- `asset_id`
- `download_url`
- `cover_url`

### 步骤 4：创建定时发布任务

TikTok 示例：

```bash
python3 scripts/batchcreate_schedule_task.py \
  --platform tiktok \
  --platform-user-id 123456789 \
  --asset-id asset_xxx \
  --title "New summer drop" \
  --schedule-time "2026-04-15T20:00:00+08:00"
```

Instagram 示例：

```bash
python3 scripts/batchcreate_schedule_task.py \
  --platform instagram \
  --platform-user-id 987654321 \
  --asset-id asset_xxx \
  --title "Behind the scenes" \
  --schedule-time "2026-04-15T20:00:00+08:00"
```

TikTok 扩展参数示例：

```bash
python3 scripts/batchcreate_schedule_task.py \
  --platform tiktok \
  --platform-user-id 2760330292740 \
  --asset-id 7628276784362275344 \
  --title "123" \
  --schedule-time "2026-04-13T09:03:00+08:00" \
  --disable-duet \
  --disable-stitch \
  --tiktok-json '{"anchors":[],"is_disclose_video_content":false,"is_promote_own_brand":false,"is_promote_other_brand":false}'
```

### 步骤 5：查看任务

```bash
python3 scripts/list_schedule_task.py \
  --platform tiktok \
  --platform-user-id 123456789
```

建议优先展示：

- 任务 ID
- 平台
- 账号
- 发布时间
- 状态
- 标题

### 步骤 6：更新任务

```bash
python3 scripts/update_schedule_task.py \
  --id 10001 \
  --platform tiktok \
  --platform-user-id 123456789 \
  --asset-id asset_xxx \
  --title "Updated title" \
  --schedule-time "2026-04-16T09:30:00+08:00"
```

### 步骤 7：删除任务

```bash
python3 scripts/delete_schedule_task.py --ids 10001 10002
```

### 步骤 8：查看投稿分析数据

```bash
python3 scripts/list_videos.py \
  --platform tiktok \
  --platform-user-id 123456789 \
  --start-time-sec 1711929600 \
  --end-time-sec 1714521600
```

建议优先关注：

- 视频标题
- 平台
- 发布时间
- 播放量
- 点赞
- 评论
- 分享
- 互动率

## 最小必要信息

当用户要创建发布任务时，至少需要这些信息：

- 视频文件路径
- 目标平台
- 平台账号
- 标题或 caption
- 发布时间

常见补充项：

- 目标受众
- TikTok 隐私、评论、合拍、拼接设置
- Instagram 是否发 Reels、是否同步 Feed、是否有协作者
- Facebook Page 是发 reels 还是普通 video

## 脚本说明

### `scripts/save_access_key.py`

保存本地 `PippitAccessKey`，供后续 thread 复用。

### `scripts/list_user_platform_account.py`

查询当前 access key 对应账号下已绑定的平台信息。

### `scripts/upload_file.py`

上传本地视频并返回 `asset_id`。

### `scripts/batchcreate_schedule_task.py`

创建定时发布任务。一次请求最多支持 10 条，且必须显式传入发布时间。

脚本内部默认固定这些字段：

- `publish_type=2`
- `task_type=1`
- `action_type=2`
- `action_from=0`
- `file_type=1`

### `scripts/list_schedule_task.py`

查询发布任务。必须传平台和 `platform_user_id`，否则很容易查不到结果。

### `scripts/update_schedule_task.py`

更新定时发布任务，默认沿用发布链路里的固定字段，同样必须传发布时间。

### `scripts/delete_schedule_task.py`

按任务 ID 删除任务。

### `scripts/list_videos.py`

查询投稿分析数据。

## 交互和使用约束

- 只处理视频，不处理图片、文档、音频。
- 发布链路只允许定时发布，不支持“立即发布但不指定时间”。
- 已经存在本地 `PippitAccessKey` 时，应优先复用，不要重复要求用户贴 key。
- 用户新提供 access key 后，应优先保存，不要在回复中明文回显完整 key。
- 如果用户没有给标题或 caption，但明确希望代拟，可以补一个简洁版本。
- 如果补写了标题、caption 或平台专属参数，真正发出前应先复述关键发布信息。

## 常见问题

### 查不到任务

先检查是否同时传了：

- `--platform`
- `--platform-user-id`

当前接口链路下，只给时间窗口时很可能返回空数组。

### 用户说“现在就发”

这个 skill 仍然应该补一个明确发布时间，再调用创建任务脚本。不要把“立即发”直接映射成无时间参数的请求。

### 平台需要复杂字段

不要硬猜完整请求体。优先使用：

- `--tiktok-json`
- `--instagram-json`
- `--facebook-json`

更完整的字段说明见 [references/api.md](./references/api.md)。

## 开发备注

- 鉴权格式：`Authorization: Bearer <PIPPIT_ACCESS_KEY>`
- 默认域名：`https://www.pippit.ai`
- 上传接口：`/api/biz/v1/skill/upload_file`
- 发布接口：`/api/biz/v1/publish/skill/...`
- 分析接口：`/api/biz/v1/analytics/skill/videos`
- 绑定账号接口：`/api/biz/v1/common/skill/list_user_platform_account`

## 建议分工

- [SKILL.md](./SKILL.md)：给 Codex 的执行说明
- [README.md](./README.md)：给人看的快速说明
- [references/api.md](./references/api.md)：平台请求体和复杂参数参考

