#!/usr/bin/env python3
"""保存 Pippit access key 到本地安全缓存，供后续线程复用。"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from _common import ACCESS_KEY_STORAGE_KEY, DEFAULT_ACCESS_KEY_FILE, save_access_key


def main():
    parser = argparse.ArgumentParser(
        description="保存 Pippit access key 到本地缓存文件，默认键名为 PippitAccessKey",
        epilog="""
优先级:
  1. --access-key
  2. 环境变量 PIPPIT_ACCESS_KEY
  3. 环境变量 PippitAccessKey

示例:
  python3 save_access_key.py --access-key 'ak_xxx'
  PIPPIT_ACCESS_KEY='ak_xxx' python3 save_access_key.py
        """,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--access-key", default="", help="要保存的 access key")
    parser.add_argument(
        "--path",
        default=DEFAULT_ACCESS_KEY_FILE,
        help="本地缓存文件路径，默认写入 $CODEX_HOME/pippit-skill/secrets.json",
    )
    args = parser.parse_args()

    access_key = (
        args.access_key.strip()
        or os.environ.get("PIPPIT_ACCESS_KEY", "").strip()
        or os.environ.get(ACCESS_KEY_STORAGE_KEY, "").strip()
    )
    if not access_key:
        print("错误：请通过 --access-key 或环境变量提供 access key", file=sys.stderr)
        sys.exit(1)

    path = save_access_key(access_key, args.path)
    print(
        json.dumps(
            {
                "saved": True,
                "key_name": ACCESS_KEY_STORAGE_KEY,
                "path": path,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
