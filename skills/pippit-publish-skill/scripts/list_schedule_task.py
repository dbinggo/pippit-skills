#!/usr/bin/env python3
"""查询社媒发布任务：POST /api/biz/v1/publish/skill/list_schedule_task"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from _common import LIST_SCHEDULE_TASK_PATH, api_post, default_list_window_ms, normalize_statuses, parse_publish_time, parse_response, platform_code


def main():
    parser = argparse.ArgumentParser(
        description="查询 Pippit 社媒发布任务；必须传 --platform 和 --platform-user-id，默认时间窗口为过去 30 天到未来 31 天",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--start-time", default="", help="开始时间，支持毫秒时间戳或 ISO8601")
    parser.add_argument("--end-time", default="", help="结束时间，支持毫秒时间戳或 ISO8601")
    parser.add_argument("--platform", choices=["tiktok", "facebook", "facebook-page", "instagram", "ins"], default="", help="目标平台")
    parser.add_argument("--platform-user-id", nargs="+", default=[], help="平台账号 ID，可传多个")
    parser.add_argument("--status", nargs="+", default=[], help="任务状态，如 pending done failed")
    args = parser.parse_args()

    if not args.platform or not args.platform_user_id:
        print("错误：查询任务时必须同时提供 --platform 和 --platform-user-id；仅传时间窗口经常会返回空数组", file=sys.stderr)
        sys.exit(1)

    default_start, default_end = default_list_window_ms()
    body = {
        "start_time": parse_publish_time(args.start_time) if args.start_time else default_start,
        "end_time": parse_publish_time(args.end_time) if args.end_time else default_end,
    }
    body["platform_user_ids"] = {str(platform_code(args.platform)): args.platform_user_id}
    if args.status:
        body["status_list"] = normalize_statuses(args.status)

    data = parse_response(api_post(LIST_SCHEDULE_TASK_PATH, body))
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
