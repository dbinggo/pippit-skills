#!/usr/bin/env python3
"""查询社媒投稿分析数据：POST /api/biz/v1/analytics/skill/videos"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from _common import LIST_VIDEOS_PATH, api_post, build_account_list, load_json_args, parse_response


def main():
    parser = argparse.ArgumentParser(
        description="查询 Pippit 社媒投稿视频数据；复杂筛选建议改用 --request-file",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--request-json", default="", help="直接传完整请求 JSON")
    parser.add_argument("--request-file", default="", help="从文件读取完整请求 JSON")
    parser.add_argument("--start-time-sec", type=int, default=0, help="开始时间戳，秒")
    parser.add_argument("--end-time-sec", type=int, default=0, help="结束时间戳，秒")
    parser.add_argument("--platform", choices=["tiktok", "facebook", "facebook-page", "instagram", "ins"], default="", help="目标平台")
    parser.add_argument("--platform-user-id", nargs="+", default=[], help="平台账号 ID，可传多个")
    parser.add_argument("--force-refresh", action="store_true", help="强制刷新分析数据")
    args = parser.parse_args()

    body = load_json_args(args.request_json, args.request_file)
    if not body:
        body = {}
        if args.start_time_sec:
            body["start_time_sec"] = args.start_time_sec
        if args.end_time_sec:
            body["end_time_sec"] = args.end_time_sec
        if args.platform and args.platform_user_id:
            body["account_list"] = build_account_list(args.platform, args.platform_user_id)
        if args.force_refresh:
            body["force_refresh"] = True

    data = parse_response(api_post(LIST_VIDEOS_PATH, body))
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
