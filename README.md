# Obsidian Tag & MOC Auto Generator

自动为 Obsidian 笔记添加标签和创建 MOC（Map of Content）索引文件。

## 功能

1. **智能标签匹配** - 根据文件名和内容自动识别主题标签
2. **批量添加标签** - 给笔记的 frontmatter 添加 `tags: [...]`
3. **创建 MOC 文件** - 为每个标签创建独立的索引文件，方便关系图谱查看

## 脚本说明

### `auto_tag_and_create_mocs.py` (推荐使用)

智能标签匹配脚本，自动为两个 vault 打标签并创建 MOC：

```bash
python3 auto_tag_and_create_mocs.py
```

**支持的标签：**
- AI、AI前沿、编程、课程、学习、竞赛、科研
- 人际关系、情感/恋爱、心理/情绪、历史/思想
- UAV/无人机、实习、生活日常、CS公开课

**输出位置：**
- `vault_path/99_Index/TagMOCs/MOC.md` - 总览
- `vault_path/99_Index/TagMOCs/{标签名}.md` - 各标签索引

### `add_tags_to_notes.py`

从 Tags.md 解析已有的标签映射，添加到笔记 frontmatter。

### `create_tag_mocs.py`

为已有标签创建 MOC 文件。

## 使用流程

1. 把脚本放到任意目录
2. 修改脚本中的路径配置（`GEMINI_PATH`、`CLAUDE_PATH`）
3. 运行脚本
4. 在 Obsidian 中打开 `99_Index/TagMOCs/` 查看

## 标签关键词

可以在脚本中修改 `TAG_KEYWORDS` 字典来自定义匹配规则：

```python
TAG_KEYWORDS = {
    "AI": ["人工智能", "大模型", "LLM", ...],
    "编程": ["Python", "JavaScript", "LeetCode", ...],
    ...
}
```

## 注意事项

- 自动打标签基于关键词匹配，可能不完全准确
- 建议运行后人工检查标签是否合适
- 可以多次运行脚本更新索引

## License

MIT
