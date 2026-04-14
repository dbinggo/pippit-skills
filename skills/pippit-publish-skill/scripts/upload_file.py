#!/usr/bin/env python3
"""上传视频到 Pippit：POST /api/biz/v1/skill/upload_file（multipart/form-data）"""

import argparse
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request
import uuid

sys.path.insert(0, os.path.dirname(__file__))
from _common import ACCESS_KEY, PIPPIT_BASE, UPLOAD_FILE_PATH, VIDEO_ASSET_TYPE, ensure_access_key, parse_response


def upload_file(file_path: str) -> dict:
    ensure_access_key()
    if not os.path.isfile(file_path):
        print(f"错误：文件不存在: {file_path}", file=sys.stderr)
        sys.exit(1)

    mime_type, _ = mimetypes.guess_type(file_path)
    if not mime_type or not mime_type.startswith("video/"):
        print(f"错误：只支持视频文件，当前类型为: {mime_type or 'unknown'}", file=sys.stderr)
        sys.exit(1)

    boundary = f"----PippitUpload{uuid.uuid4().hex}"
    filename = os.path.basename(file_path)

    body_parts = []
    body_parts.append(f"--{boundary}\r\n".encode())
    body_parts.append(b'Content-Disposition: form-data; name="asset_type"\r\n\r\n')
    body_parts.append(f"{VIDEO_ASSET_TYPE}\r\n".encode())

    body_parts.append(f"--{boundary}\r\n".encode())
    body_parts.append(
        f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'.encode()
    )
    body_parts.append(f"Content-Type: {mime_type}\r\n\r\n".encode())
    with open(file_path, "rb") as fp:
        body_parts.append(fp.read())
    body_parts.append(b"\r\n")
    body_parts.append(f"--{boundary}--\r\n".encode())

    url = f"{PIPPIT_BASE.rstrip('/')}{UPLOAD_FILE_PATH}"
    req = urllib.request.Request(
        url,
        data=b"".join(body_parts),
        method="POST",
        headers={
            "Authorization": f"Bearer {ACCESS_KEY}",
            "X-Tt-Env": "ppe_feat_ak_oversea",
            "X-Use-Ppe": "1",
            "Content-Type": f"multipart/form-data; boundary={boundary}",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return parse_response(json.loads(resp.read().decode("utf-8")))
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8") if exc.fp else ""
        print(f"API 错误 {exc.code}: {err_body}", file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as exc:
        print(f"网络错误: {exc.reason}", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="上传视频文件到 Pippit 资产库",
        epilog="""
环境变量:
  PIPPIT_ACCESS_KEY 或 PippitAccessKey  可选；若本地已保存 PippitAccessKey 也可直接复用
  PIPPIT_OPENAPI_BASE 或 PIPPIT_BASE_URL  可选，默认 https://www.pippit.ai

示例:
  python3 upload_file.py /path/to/video.mp4
        """,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("file", help="要上传的视频文件路径")
    args = parser.parse_args()

    data = upload_file(args.file)
    asset_id = data.get("asset_id", "")
    if not asset_id:
        print("错误：未返回 asset_id", file=sys.stderr)
        sys.exit(1)
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
