#!/usr/bin/env python3
"""
智能标签匹配脚本
1. 从 Tags.md 提取已有的标签映射规则
2. 自动给笔记打标签
3. 创建 Tag MOC 文件
"""
import re
from pathlib import Path
from collections import defaultdict

# ========== 配置 ==========
GEMINI_PATH = Path("/Users/limit/iCloud云盘（归档） - 2/Obsidian/limit/note/Gemini_Conversations")
CLAUDE_PATH = Path("/Users/limit/iCloud云盘（归档） - 2/Obsidian/limit/note/conversations_obsidian")

# 标签关键词映射（使用更具体的关键词）
# 注意：AI 标签在 Gemini 中几乎所有对话都会匹配，所以只在 Claude 中使用
TAG_KEYWORDS = {
    "AI": ["人工智能", "大模型", "LLM", "GPT5", "Claude", "OpenAI", "ChatGPT", "AI模型", "AI智能体", "AI工具"],
    "AI前沿": ["视频生成", "Veo", "GPT5", "GPT4o", "Gemini2", "最新模型"],
    "编程": ["Python", "JavaScript", "Java", "C语言", "Rust", "LeetCode", "代码", "算法", "数据结构", "函数", "class", "def", "import"],
    "课程": ["信号与系统", "数电", "模电", "电路", "通信原理", "数字信号处理", "电磁场", "CS61A", "CS61B", "CS61C", "MIT", "公开课"],
    "学习": ["学习路线", "教程", "入门", "新手", "资料推荐", "书推荐"],
    "竞赛": ["数学建模", "电赛", "全国大学生", "美赛", "建模", "赛题"],
    "科研": ["科研", "论文", "摘要", "研究方案"],
    "人际关系": ["室友", "人际关系", "同学", "社交"],
    "情感/恋爱": ["恋爱", "表白", "约会", "追", "对象"],
    "心理/情绪": ["心理", "情绪", "压力", "焦虑", "心态"],
    "历史/思想": ["政治", "毛泽东", "林彪", "党史", "政治智慧", "元帅", "思想"],
    "UAV/无人机": ["无人机", "UAV", "低空经济", "巡线"],
    "实习": ["实习", "简历", "奖学金", "面试", "工作"],
    "生活日常": ["生活", "日常"],
    "CS公开课": ["CS61A", "CS61B", "CS61C", "伯克利", "UCB"],
}

# Gemini vault 专用的标签关键词（排除 AI 标签，因为几乎所有对话都有）
GEMINI_TAG_KEYWORDS = {
    # Gemini 的 AI 标签使用非常严格的条件
    "AI前沿": ["视频生成", "Veo", "GPT5", "GPT4o", "Gemini2"],
    "编程": ["Python", "JavaScript", "Java", "C语言", "Rust", "LeetCode", "代码", "算法", "数据结构", "函数", "class", "def", "import"],
    "课程": ["信号与系统", "数电", "模电", "电路", "通信原理", "数字信号处理", "电磁场", "CS61A", "CS61B", "CS61C", "MIT", "公开课"],
    "学习": ["学习路线", "教程", "入门", "新手", "资料推荐", "书推荐"],
    "竞赛": ["数学建模", "电赛", "全国大学生", "美赛", "建模", "赛题"],
    "科研": ["科研", "论文", "摘要", "研究方案"],
    "人际关系": ["室友", "人际关系", "同学", "社交"],
    "情感/恋爱": ["恋爱", "表白", "约会", "追", "对象"],
    "心理/情绪": ["心理", "情绪", "压力", "焦虑", "心态"],
    "历史/思想": ["政治", "毛泽东", "林彪", "党史", "政治智慧", "元帅", "思想"],
    "UAV/无人机": ["无人机", "UAV", "低空经济", "巡线"],
    "实习": ["实习", "简历", "奖学金", "面试", "工作"],
    "生活日常": ["生活", "日常"],
    "CS公开课": ["CS61A", "CS61B", "CS61C", "伯克利", "UCB"],
}

# 从文件名提取关键词
def extract_keywords_from_filename(filename):
    """从文件名提取关键词"""
    # 去掉日期前缀和扩展名
    name = re.sub(r'^\d{4}-\d{2}-\d{2}_\d+_', '', filename)
    name = name.replace('.md', '').replace('-', ' ').replace('_', ' ')
    # 提取英文单词和中文
    words = re.findall(r'[\u4e00-\u9fff]+|[a-zA-Z0-9]+', name.lower())
    return set(words)


def extract_keywords_from_content(content):
    """从内容提取关键词"""
    # 取前1000字符
    text = content[:1000]
    # 提取中文和英文
    words = re.findall(r'[\u4e00-\u9fff]+|[a-zA-Z0-9]+', text.lower())
    return set(words)


def match_tags(keywords, content_keywords, tag_map=None):
    """根据关键词匹配标签（使用词边界匹配）"""
    matched = []
    if tag_map is None:
        tag_map = TAG_KEYWORDS
    all_keywords = keywords | content_keywords

    for tag, tag_kw_list in tag_map.items():
        for kw in tag_kw_list:
            # 使用词边界匹配（确保是完整单词）
            kw_lower = kw.lower()
            if any(kw_lower == k for k in all_keywords):
                if tag not in matched:
                    matched.append(tag)
                break
    return matched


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

    # 解析现有的 tags
    existing_tags = []
    other_lines = []

    if frontmatter_str.strip():
        for line in frontmatter_str.strip().split('\n'):
            if line.strip().startswith('tags:'):
                tags_content = line[5:].strip()
                if tags_content.startswith('[') and tags_content.endswith(']'):
                    inner = tags_content[1:-1]
                    existing_tags = re.findall(r'"([^"]*)"', inner)
                    if not existing_tags:
                        existing_tags = [t.strip() for t in inner.split(',') if t.strip()]
            else:
                other_lines.append(line)

    # 合并标签
    all_tags = list(set(existing_tags + tags))

    # 重建 frontmatter
    if other_lines or all_tags:
        new_frontmatter_lines = other_lines.copy()
        if all_tags:
            tags_str = ', '.join(f'"{t}"' for t in all_tags)
            new_frontmatter_lines.append(f'tags: [{tags_str}]')
        new_frontmatter = '---\n' + '\n'.join(new_frontmatter_lines) + '\n---\n'
    else:
        new_frontmatter = ''

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(new_frontmatter + body)

    return all_tags


def process_vault(vault_path, vault_name, prefix="", use_keywords_only=False):
    """处理一个 vault"""
    print(f"\n{'='*50}")
    print(f"处理 vault: {vault_name}")
    print(f"路径: {vault_path}")
    print(f"{'='*50}")

    if not vault_path.exists():
        print(f"路径不存在，跳过")
        return

    # 创建 TagMOCs 目录
    tag_moc_dir = vault_path / "99_Index" / "TagMOCs"
    tag_moc_dir.mkdir(parents=True, exist_ok=True)

    tag_files = defaultdict(list)  # tag -> files
    updated_count = 0

    # 遍历所有 md 文件
    for filepath in vault_path.rglob("*.md"):
        if '99_Index' in filepath.parts:
            continue

        filename = filepath.name
        if filename == 'README.md':
            continue

        # 提取关键词
        keywords = extract_keywords_from_filename(filename)
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            content_keywords = extract_keywords_from_content(content)
        except:
            content_keywords = set()

        # 根据 vault 选择对应的关键词映射
        tag_keywords = GEMINI_TAG_KEYWORDS if use_keywords_only else TAG_KEYWORDS

        # 匹配标签
        matched_tags = match_tags(keywords, content_keywords, tag_keywords)

        if matched_tags:
            # 添加标签到 frontmatter
            add_tags_to_frontmatter(filepath, matched_tags)
            updated_count += 1

            for tag in matched_tags:
                tag_files[tag].append(filename)

    print(f"自动打标签: {updated_count} 个文件")

    # 创建 Tag MOC 文件
    print(f"创建 Tag MOC 文件...")
    for tag, files in sorted(tag_files.items()):
        safe_tag = tag.replace('/', '-')
        moc_filename = f"{prefix}{safe_tag}.md" if prefix else f"{safe_tag}.md"
        moc_path = tag_moc_dir / moc_filename

        lines = [
            "---",
            "type: MOC",
            f"tags: [{tag}]",
            "---",
            "",
            f"# {tag}",
            "",
            f"> 该标签下共 {len(files)} 条记录",
            "",
            "---",
            "",
            "## 相关笔记",
            ""
        ]

        for f in sorted(files):
            title = f.replace('.md', '')
            lines.append(f"- [[{f}|{title}]]")

        lines.append("")
        lines.append("---")
        lines.append("")
        lines.append("## Backlinks")

        with open(moc_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))

        print(f"  创建: {moc_filename} ({len(files)}条)")

    # 创建总 MOC
    create_main_moc(vault_path, tag_files, prefix)

    print(f"\n完成 {vault_name}！")
    print(f"MOC 位置: {tag_moc_dir}")


def create_main_moc(vault_path, tag_files, prefix):
    """创建总 MOC"""
    safe_prefix = prefix.rstrip('-') + '-' if prefix else ''

    moc_path = vault_path / "99_Index" / "TagMOCs" / f"{safe_prefix}MOC.md"

    lines = [
        "---",
        "type: MOC",
        f"tags: [{safe_prefix.strip('-').replace('-', ', ')}]",
        "---",
        "",
        f"# {safe_prefix.replace('-', ' ').strip()} 知识库总览",
        "",
        f"> 共 {sum(len(f) for f in tag_files.values())} 条记录，{len(tag_files)} 个标签",
        "",
        "---",
        "",
        "## 标签索引",
        ""
    ]

    for tag, files in sorted(tag_files.items()):
        safe_tag = tag.replace('/', '-')
        lines.append(f"- [[{safe_prefix}{safe_tag}|{tag}]] ({len(files)} 条)")

    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 使用说明")
    lines.append("")
    lines.append("1. 打开任意笔记查看对话内容")
    lines.append(f"2. 使用 [[{safe_prefix}MOC]] 返回总览")
    lines.append("3. 按 Cmd/Ctrl + G 打开关系图谱")
    lines.append("")
    lines.append("---\n")
    lines.append("> 💡 提示：重新运行脚本可自动更新索引")

    with open(moc_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))

    print(f"  创建: {safe_prefix}MOC.md (总览)")


def main():
    print("=" * 60)
    print("智能标签匹配 & MOC 创建脚本")
    print("=" * 60)

    # 处理 Claude vault
    process_vault(CLAUDE_PATH, "Claude", prefix="Claude-")

    # 处理 Gemini vault - 只使用关键词匹配（不依赖 Tags.md）
    process_vault(GEMINI_PATH, "Gemini", prefix="", use_keywords_only=True)

    print("\n" + "=" * 60)
    print("全部完成！")
    print("=" * 60)
    print("\n在 Obsidian 中打开对应的 99_Index/TagMOCs/ 文件夹查看")


if __name__ == '__main__':
    main()
