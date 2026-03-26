#!/usr/bin/env python3
"""
为 conversations_obsidian 重命名文件并创建 Tag MOC 文件
"""
import re
import shutil
from pathlib import Path
from datetime import datetime

OBSIDIAN_PATH = Path("/Users/limit/iCloud云盘（归档） - 2/Obsidian/limit/note/conversations_obsidian")
TAGS_MD_PATH = OBSIDIAN_PATH / "99_Index" / "Tags.md"

def parse_tags_md():
    """解析 Tags.md"""
    tag_to_files = {}
    current_tag = None

    with open(TAGS_MD_PATH, 'r', encoding='utf-8') as f:
        content = f.read()

    if content.startswith('---'):
        parts = content.split('---', 2)
        if len(parts) >= 3:
            content = parts[2]

    lines = content.split('\n')
    for line in lines:
        tag_match = re.match(r'^##\s+(.+)$', line)
        if tag_match:
            current_tag = tag_match.group(1).strip()
            if current_tag not in tag_to_files:
                tag_to_files[current_tag] = []
        elif current_tag and line.strip().startswith('- [['):
            matches = re.findall(r'\[\[([^\]|]+?)(?:\|[^\]]+?)?\]\]', line)
            for filename in matches:
                tag_to_files[current_tag].append(filename)

    return tag_to_files


def rename_file(old_path, new_name):
    """重命名文件"""
    new_path = old_path.parent / (new_name + ".md")
    if new_path.exists():
        print(f"  警告: {new_path.name} 已存在，跳过")
        return old_path.name
    shutil.move(str(old_path), str(new_path))
    return new_name + ".md"


def create_tag_moc_file(tag_name, files, output_dir):
    """创建 Tag MOC 文件"""
    safe_tag_name = tag_name.replace('/', '-')
    moc_path = output_dir / f"Claude-{safe_tag_name}.md"

    lines = [
        "---",
        "type: MOC",
        f"tags: [Claude, {tag_name}]",
        "---",
        "",
        f"# Claude - {tag_name}",
        "",
        f"> 该标签下共 {len(files)} 条记录",
        "",
        "---",
        "",
        "## 相关笔记",
        ""
    ]

    for filename in files:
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
    for tag, files in tag_to_files.items():
        print(f"  {tag}: {len(files)} 条")

    # 创建 TagMOCs 目录
    TAG_MOC_DIR = OBSIDIAN_PATH / "99_Index" / "TagMOCs"
    TAG_MOC_DIR.mkdir(parents=True, exist_ok=True)

    print("\n重命名文件...")
    renamed = {}

    for filepath in OBSIDIAN_PATH.rglob("*.md"):
        if '99_Index' in filepath.parts:
            continue
        if filepath.name == 'README.md':
            continue

        filename = filepath.name
        filename_without_ext = filename[:-3] if filename.endswith('.md') else filename

        # 检查是否需要重命名（没有 Claude 前缀的）
        if not filename_without_ext.startswith('Claude'):
            # 根据 Tags.md 找到对应的标签
            tags = []
            if filename in tag_to_files:
                tags = tag_to_files[filename]
            elif filename_without_ext in tag_to_files:
                tags = tag_to_files[filename_without_ext]

            if tags:
                # 添加 Claude- 前缀
                new_name = f"Claude-{filename_without_ext}"
                old_name = rename_file(filepath, new_name)
                renamed[old_name] = new_name + ".md"
                print(f"  {old_name} -> {new_name}.md")
            else:
                # 没有标签的也加前缀
                new_name = f"Claude-{filename_without_ext}"
                old_name = rename_file(filepath, new_name)
                renamed[old_name] = new_name + ".md"
                print(f"  {old_name} -> {new_name}.md")

    print("\n创建 Tag MOC 文件...")
    for tag, files in tag_to_files.items():
        # 更新文件名为新的 Claude- 前缀
        updated_files = []
        for f in files:
            if not f.startswith('Claude'):
                updated_files.append(f"Claude-{f}")
            else:
                updated_files.append(f)
        moc_path = create_tag_moc_file(tag, updated_files, TAG_MOC_DIR)
        print(f"  创建: {moc_path.name}")

    # 创建总 MOC
    create_main_moc(tag_to_files, TAG_MOC_DIR)

    print(f"\n完成！")
    print(f"MOC 文件位置: {TAG_MOC_DIR}")


def create_main_moc(tag_to_files, output_dir):
    """创建主 MOC 文件"""
    moc_path = output_dir / "Claude-MOC.md"

    lines = [
        "---",
        "type: MOC",
        "tags: [Claude]",
        "---",
        "",
        "# Claude 对话索引",
        "",
        "> conversations_obsidian 知识库总览",
        "",
        "---",
        "",
        "## 标签索引",
        ""
    ]

    for tag, files in sorted(tag_to_files.items()):
        safe_tag = tag.replace('/', '-')
        lines.append(f"- [[Claude-{safe_tag}|{tag}]] ({len(files)} 条)")

    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 所有笔记")

    # 获取所有 md 文件
    obsidian_path = Path("/Users/limit/iCloud云盘（归档） - 2/Obsidian/limit/note/conversations_obsidian")
    for filepath in sorted(obsidian_path.rglob("*.md")):
        if '99_Index' in filepath.parts or filepath.name == 'README.md':
            continue
        title = filepath.name.replace('.md', '')
        lines.append(f"- [[{filepath.name}|{title}]]")

    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 使用说明")
    lines.append("")
    lines.append("1. 打开任意笔记查看对话内容")
    lines.append("2. 使用 [[Claude-MOC]] 返回总览")
    lines.append("3. 按 Cmd/Ctrl + G 打开关系图谱")
    lines.append("")
    lines.append("---\n")
    lines.append("> 💡 提示：后续导入新记录后，可运行此脚本自动更新索引")

    with open(moc_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))

    print(f"  创建: {moc_path.name} (总览)")


if __name__ == '__main__':
    main()
