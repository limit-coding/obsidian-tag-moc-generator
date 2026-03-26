#!/usr/bin/env python3
"""
为每个标签创建独立的 MOC 文件
"""
import re
from pathlib import Path

OBSIDIAN_PATH = Path("/Users/limit/iCloud云盘（归档） - 2/Obsidian/limit/note/Gemini_Conversations")
TAGS_MD_PATH = OBSIDIAN_PATH / "99_Index" / "Tags.md"
TAG_MOC_DIR = OBSIDIAN_PATH / "99_Index" / "TagMOCs"

def parse_tags_md():
    """解析 Tags.md，提取 tag -> filenames 映射"""
    tag_to_files = {}
    current_tag = None

    with open(TAGS_MD_PATH, 'r', encoding='utf-8') as f:
        content = f.read()

    # 移除 frontmatter
    if content.startswith('---'):
        parts = content.split('---', 2)
        if len(parts) >= 3:
            content = parts[2]

    lines = content.split('\n')
    for line in lines:
        # 匹配 ## 标签名
        tag_match = re.match(r'^##\s+(.+)$', line)
        if tag_match:
            current_tag = tag_match.group(1).strip()
            if current_tag not in tag_to_files:
                tag_to_files[current_tag] = []
        elif current_tag and line.strip().startswith('- [['):
            # 匹配 [[filename|display]]
            matches = re.findall(r'\[\[([^\]|]+?)(?:\|[^\]]+?)?\]\]', line)
            for filename in matches:
                tag_to_files[current_tag].append(filename + '.md')

    return tag_to_files


def create_tag_moc_file(tag_name, files, output_dir):
    """为一个标签创建 MOC 文件"""
    safe_tag_name = tag_name.replace('/', '-')  # 处理斜杠
    moc_path = output_dir / f"{safe_tag_name}.md"

    lines = [
        "---",
        "type: MOC",
        f"tags: [{tag_name}]",
        "---",
        "",
        f"# {tag_name}",
        "",
        f"> 该标签下共 {len(files)} 条记录",
        "",
        "---",
        "",
        "## 相关笔记",
        ""
    ]

    for filename in files:
        # 从文件名提取标题
        # 格式: 2025-08-25_427_这是标题.md
        parts = filename.split('_', 2)
        if len(parts) >= 3:
            date = parts[0]
            title = parts[2].replace('.md', '')
        else:
            title = filename.replace('.md', '')

        lines.append(f"- [[{filename}|{title}]]")

    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Backlinks")

    with open(moc_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))

    return moc_path


def main():
    print("解析 Tags.md...")
    tag_to_files = parse_tags_md()

    print(f"共找到 {len(tag_to_files)} 个标签")

    # 创建 TagMOCs 目录
    TAG_MOC_DIR.mkdir(parents=True, exist_ok=True)

    for tag, files in tag_to_files.items():
        moc_path = create_tag_moc_file(tag, files, TAG_MOC_DIR)
        print(f"创建: {moc_path.name} ({len(files)} 条记录)")

    print(f"\n完成！共创建 {len(tag_to_files)} 个标签 MOC 文件")
    print(f"位置: {TAG_MOC_DIR}")


if __name__ == '__main__':
    main()
