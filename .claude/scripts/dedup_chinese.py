#!/usr/bin/env python3
"""清理重复的中文描述"""

import os
import re

def dedup_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    original = content

    # 修复模式1: （中文）（中文） -> （中文）
    content = re.sub(r'（([^）]*)）\s*（\1）', r'（\1）', content)

    # 修复模式2: ——中文  ——中文 -> ——中文
    content = re.sub(r'——([^，。]*?）)\s*——\1', r'——\1', content)
    content = re.sub(r'——([^，。]*?)\s*——\1', r'——\1', content)

    # 修复模式3:  ——中文  ——中文 （block scalar 形式）
    content = re.sub(r'(  ——[^，。\n]*?)\s*\n\s*——[^，。\n]*', r'\1', content)

    if content != original:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        return True
    return False

def dedup_dir(base_path):
    count = 0
    for root, dirs, files in os.walk(base_path):
        for f in files:
            if f == "SKILL.md":
                if dedup_file(os.path.join(root, f)):
                    skill = os.path.basename(root)
                    print(f"  [清理] {skill}")
                    count += 1
    return count

total = 0
dirs = [
    "D:/dxClaude/.claude/skills",
    "D:/dxClaude/.agents/skills",
]
for d in dirs:
    if os.path.exists(d):
        total += dedup_dir(d)
print(f"完成！清理了 {total} 个文件中的重复")
