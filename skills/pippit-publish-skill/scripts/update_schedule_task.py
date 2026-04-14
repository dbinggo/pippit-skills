#!/usr/bin/env python3
"""更新社媒发布任务：POST /api/biz/v1/publish/skill/update_schedule_task"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from _common import (
    ACTION_TYPE_PUBLISH,
    DEFAULT_ACTION_FROM,
    DEFAULT_FILE_TYPE,
    PUBLISH_TYPE_SCHEDULE,
    TASK_TYPE_PUBLISH_MEDIA,
    UPDATE_SCHEDULE_TASK_PATH,
    api_post,
    build_platform_params,
    parse_response,
    platform_code,
    require_schedule_time_ms,
)


def build_request_from_args(args) -> dict:
    schedule_time = require_schedule_time_ms(args.schedule_time)
    publish_media_param = {
        "platform_type": platform_code(args.platform),
        "publish_type": PUBLISH_TYPE_SCHEDULE,
        "platform_user_ids": args.platform_user_id,
        "file_type": DEFAULT_FILE_TYPE,
        "schedule_time": schedule_time,
        "action_type": ACTION_TYPE_PUBLISH,
        "action_from": DEFAULT_ACTION_FROM,
    }
    if args.asset_id:
        publish_media_param["asset_id_list"] = args.asset_id
    if args.url:
        publish_media_param["urls"] = args.url
    publish_media_param.update(build_platform_params(args, args.asset_id, schedule_time))

    return {
        "task_type": TASK_TYPE_PUBLISH_MEDIA,
        "update_media_param": {
            "id": int(args.id),
            "publish_media_param": publish_media_param,
        },
    }


def main():
    parser = argparse.ArgumentParser(
        description="更新 Pippit 社媒定时发布任务；固定写死 publish_type=2 task_type=1 action_type=2 action_from=0 file_type=1，且必须传 --schedule-time",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--id", required=True, help="任务 ID")
    parser.add_argument("--platform", choices=["tiktok", "facebook", "facebook-page", "instagram", "ins"], required=True, help="目标平台")
    parser.add_argument("--platform-user-id", nargs="+", default=[], help="平台账号 ID，可传多个")
    parser.add_argument("--asset-id", nargs="+", default=[], help="视频 asset_id，可传多个")
    parser.add_argument("--url", nargs="+", default=[], help="URL 发布参数")
    parser.add_argument("--title", default="", help="标题或 caption")
    parser.add_argument("--description", default="", help="Facebook Page description")
    parser.add_argument("--schedule-time", required=True, help="发布时间，必填；支持毫秒时间戳或 ISO8601")

    parser.add_argument("--disable-comment", action="store_true")
    parser.add_argument("--disable-duet", action="store_true")
    parser.add_argument("--disable-stitch", action="store_true")
    parser.add_argument("--privacy-level", choices=["public", "mutual", "self", "followers"], default="public")
    parser.add_argument("--disclose-video-content", action="store_true")
    parser.add_argument("--promote-own-brand", action="store_true")
    parser.add_argument("--promote-other-brand", action="store_true")
    parser.add_argument("--is-branded-content", action="store_true")
    parser.add_argument("--is-brand-organic", action="store_true")
    parser.add_argument("--tiktok-json", default="", help="TikTok 扩展 JSON，对 anchors 等复杂字段做覆盖")

    parser.add_argument("--instagram-media-type", choices=["reels", "video"], default="reels")
    parser.add_argument("--audio-name", default="")
    parser.add_argument("--collaborators", nargs="+", default=[])
    parser.add_argument("--share-to-feed", action="store_true")
    parser.add_argument("--instagram-json", default="", help="Instagram 扩展 JSON，用于 user_tags/product_tags 等复杂字段")

    parser.add_argument("--facebook-media-type", choices=["reels", "video"], default="reels")
    parser.add_argument("--facebook-json", default="", help="Facebook Page 扩展 JSON，用于复杂字段覆盖")
    parser.add_argument("--cover-timestamp-ms", type=int, default=None)
    args = parser.parse_args()

    if not args.platform_user_id:
        print("错误：至少需要一个 --platform-user-id", file=sys.stderr)
        sys.exit(1)
    if not args.asset_id and not args.url:
        print("错误：至少提供一个 --asset-id 或 --url", file=sys.stderr)
        sys.exit(1)
    body = build_request_from_args(args)
    data = parse_response(api_post(UPDATE_SCHEDULE_TASK_PATH, body))
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
