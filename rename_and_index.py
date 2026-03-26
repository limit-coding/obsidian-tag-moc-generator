#!/usr/bin/env python3
"""
更新 conversations_obsidian 的 Tags.md 以匹配新文件名
"""
import re
from pathlib import Path

OBSIDIAN_PATH = Path("/Users/limit/iCloud云盘（归档） - 2/Obsidian/limit/note/conversations_obsidian")
TAGS_MD_PATH = OBSIDIAN_PATH / "99_Index" / "Tags.md"


def update_tags_md():
    """更新 Tags.md 中的文件名"""
    with open(TAGS_MD_PATH, 'r', encoding='utf-8') as f:
        content = f.read()

    # 找到所有 [[filename|display]] 格式并更新
    def replace_link(match):
        filename = match.group(1)
        display = match.group(2) if match.group(2) else filename
        # 如果文件名没有 Claude- 前缀，添加它
        if not filename.startswith('Claude'):
            filename = f"Claude-{filename}"
        return f"[[{filename}|{display}]]"

    # 匹配 [[filename|display]] 或 [[filename]]
    new_content = re.sub(r'\[\[([^\]|]+?)(\|[^\]]+?)?\]\]', replace_link, content)

    with open(TAGS_MD_PATH, 'w', encoding='utf-8') as f:
        f.write(new_content)

    print("Tags.md 已更新")


if __name__ == '__main__':
    update_tags_md()
