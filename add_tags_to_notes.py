#!/usr/bin/env python3
"""
给 Obsidian 笔记添加真正的标签
从 Tags.md 解析标签映射，然后添加到对应笔记的 frontmatter
"""
import os
import re
from pathlib import Path

# 路径设置
OBSIDIAN_PATH = Path("/Users/limit/iCloud云盘（归档） - 2/Obsidian/limit/note/Gemini_Conversations")
TAGS_MD_PATH = OBSIDIAN_PATH / "99_Index" / "Tags.md"

def parse_tags_md(tags_md_path):
    """解析 Tags.md，提取 filename -> tags 映射"""
    filename_to_tags = {}

    with open(tags_md_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 移除 frontmatter
    if content.startswith('---'):
        parts = content.split('---', 2)
        if len(parts) >= 3:
            content = parts[2]

    # 按 ## 标签名 分隔
    sections = re.split(r'^##\s+', content, flags=re.MULTILINE)

    for section in sections[1:]:  # 跳过第一个空部分
        lines = section.strip().split('\n')
        tag_name = lines[0].strip()
        print(f"发现标签: {tag_name}")

        # 解析 [[filename|显示名]] 格式的链接
        for line in lines[1:]:
            matches = re.findall(r'\[\[([^\]|]+?)(?:\|[^\]]+?)?\]\]', line)
            for filename in matches:
                if filename not in filename_to_tags:
                    filename_to_tags[filename] = []
                if tag_name not in filename_to_tags[filename]:
                    filename_to_tags[filename].append(tag_name)

    return filename_to_tags


def add_tags_to_frontmatter(filepath, tags):
    """给笔记添加 tags 到 frontmatter"""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # 检查是否有 frontmatter
    if content.startswith('---'):
        parts = content.split('---', 2)
        if len(parts) >= 3:
            frontmatter_str = parts[1]
            body = parts[2]
        else:
            frontmatter_str = ''
            body = content
    else:
        frontmatter_str = ''
        body = content

    # 解析现有的 frontmatter 键值对
    existing_tags = []
    other_lines = []

    if frontmatter_str.strip():
        for line in frontmatter_str.strip().split('\n'):
            if line.strip().startswith('tags:'):
                # 解析现有的 tags
                tags_content = line[5:].strip()
                if tags_content.startswith('[') and tags_content.endswith(']'):
                    # 解析 [tag1, tag2] 格式
                    inner = tags_content[1:-1]
                    existing_tags = re.findall(r'"([^"]*)"', inner)
                    if not existing_tags:
                        existing_tags = [t.strip() for t in inner.split(',') if t.strip()]
            else:
                other_lines.append(line)

    # 合并标签（去重，保留顺序）
    all_tags = []
    for tag in tags:
        if tag not in all_tags:
            all_tags.append(tag)

    # 添加已存在的标签
    for tag in existing_tags:
        if tag not in all_tags:
            all_tags.append(tag)

    # 重建 frontmatter
    if other_lines or all_tags:
        new_frontmatter_lines = other_lines.copy()
        # 添加 tags 行
        if all_tags:
            tags_str = ', '.join(f'"{t}"' for t in all_tags)
            new_frontmatter_lines.append(f'tags: [{tags_str}]')
        new_frontmatter = '---\n' + '\n'.join(new_frontmatter_lines) + '\n---\n'
    else:
        new_frontmatter = ''

    # 写回文件
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(new_frontmatter + body)

    return all_tags


def main():
    print("开始解析 Tags.md...")
    filename_to_tags = parse_tags_md(TAGS_MD_PATH)
    print(f"\n共找到 {len(filename_to_tags)} 个带标签的笔记")

    # 遍历所有文件
    updated_count = 0

    for filepath in OBSIDIAN_PATH.rglob("*.md"):
        # 跳过 99_Index 文件夹
        if '99_Index' in filepath.parts:
            continue

        filename = filepath.name
        # 去掉 .md 后缀来匹配字典
        filename_without_ext = filename[:-3] if filename.endswith('.md') else filename

        # 尝试两种匹配方式
        tags = None
        if filename in filename_to_tags:
            tags = filename_to_tags[filename]
        elif filename_without_ext in filename_to_tags:
            tags = filename_to_tags[filename_without_ext]

        if tags:
            add_tags_to_frontmatter(filepath, tags)
            updated_count += 1
            if updated_count <= 10:
                print(f"  更新: {filename[:50]}... -> {tags}")

    print(f"\n完成！共更新了 {updated_count} 个笔记")


if __name__ == '__main__':
    main()
