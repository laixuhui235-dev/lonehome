#!/usr/bin/env python3
"""为所有 skill 的 SKILL.md 添加中文描述注释"""

import os
import re
import shutil

# 中文描述映射：skill名 -> 中文描述
CN_DESC = {
    # ===== 原始自带 skill（学术/教学方向）=====
    "audit-reproducibility": "审计论文可复现性，对照代码输出验证数值声明",
    "checkpoint": "保存会话快照，记录进度/决策/待办，用于断点续传",
    "commit": "Git 提交/PR/合并一站式工作流",
    "compile-latex": "XeLaTeX 编译 Beamer 幻灯片（3遍+参考文献）",
    "context-status": "查看上下文用量和会话健康状态",
    "create-lecture": "创建讲座幻灯片",
    "data-analysis": "R 语言数据探索→清洗→回归→出版级图表",
    "deep-audit": "深度审计",
    "deploy": "Quarto 渲染并发布到 GitHub Pages",
    "devils-advocate": "对抗性审查幻灯片教学设计",
    "extract-tikz": "提取 TikZ 图形 → PDF → SVG",
    "interview-me": "模拟面试练习",
    "learn": "学习辅助",
    "lit-review": "文献综述撰写",
    "new-diagram": "创建新图表/示意图",
    "pedagogy-review": "教学法审查，评估幻灯片的教学设计",
    "permission-check": "权限检查",
    "preregister": "研究预注册",
    "proofread": "校对语法/拼写/术语/学术写作质量",
    "qa-quarto": "Quarto 文件质量检查",
    "research-ideation": "研究构思/头脑风暴",
    "respond-to-referees": "回复审稿人意见，生成 Revision Roadmap",
    "review-paper": "论文审稿，给出修改建议",
    "review-r": "R 代码审查",
    "seven-pass-review": "七轮深度审稿流程",
    "slide-excellence": "幻灯片卓越性检查",
    "translate-to-quarto": "Beamer LaTeX 转换为 Quarto 格式",
    "validate-bib": "参考文献 BibTeX 验证",
    "verify-claims": "验证论文学术声明和引用准确性",
    "visual-audit": "可视化/图表质量审计",
    "write-paper": "一站式论文/实验报告写作（调研→写作→编译→校对→审稿）",

    # ===== Superpowers 系列 =====
    "brainstorming": "创意构思：执行前先探索需求/方案/设计",
    "dispatching-parallel-agents": "并行派发独立子任务给多个 agent",
    "executing-plans": "按实施计划逐步执行，每步检查",
    "finishing-a-development-branch": "分支完成收尾：合并/PR 决策",
    "receiving-code-review": "接收代码审查意见并处理",
    "requesting-code-review": "发起并行代码审查（安全/性能/正确性/风格/测试）",
    "subagent-driven-development": "派发子 agent 分阶段开发，两轮审查",
    "systematic-debugging": "系统化调试：观察→假设→验证→修复",
    "test-driven-development": "测试驱动开发：红-绿-重构循环",
    "using-git-worktrees": "使用 git worktree 隔离功能分支开发",
    "using-superpowers": "Superpowers 入口，协调全部子 skill",
    "verification-before-completion": "完成前检查清单验证",
    "writing-plans": "将复杂任务分解为 5-10 步可执行计划",
    "writing-skills": "创建自定义 skill（元技能）",

    # ===== mattpocock 系列 =====
    "caveman": "极简模式：节省 ~75% token，只保留技术核心",
    "diagnose": "结构化调试，特别适合含混的错误信息",
    "grill-with-docs": "追问式需求澄清，输出项目术语表 CONTEXT.md",
    "grill-me": "对抗性追问，帮你澄清需求",
    "handoff": "会话交接/上下文传递",
    "improve-codebase-architecture": "改进代码库架构",
    "prototype": "快速原型开发",
    "setup-matt-pocock-skills": "mattpocock skill 集合安装器",
    "tdd": "测试驱动开发（简单版）",
    "to-issues": "将 TODO/想法转为 GitHub Issues",
    "to-prd": "将想法转为产品需求文档",
    "triage": "问题分类/优先级排序",
    "write-a-skill": "用自然语言创建自定义 skill",
    "zoom-out": "从细节中拉远，获取全局视角",

    # ===== 新安装的 =====
    "find-skills": "搜索 20 万+ Claude Code Skill 的搜索引擎",
    "skill-creator": "用自然语言创建自定义 Skill（Anthropic 官方）",
    "super-search": "搜索跨会话记忆/历史工作记录",
}

def parse_yaml_frontmatter(content):
    """解析 YAML frontmatter，返回 (frontmatter_dict, body)"""
    match = re.match(r'^---\s*\n(.*?)\n---\s*\n(.*)', content, re.DOTALL)
    if not match:
        return None, content
    return match.group(1), match.group(2)

def update_description_in_yaml(yaml_text, cn_text):
    """在 YAML frontmatter 中更新 description 字段"""
    lines = yaml_text.split('\n')
    new_lines = []
    in_description = False
    desc_lines = []
    desc_indent = ""
    found_desc = False

    i = 0
    while i < len(lines):
        line = lines[i]

        if not in_description:
            # 检查是否是 description: 开头的行
            desc_match = re.match(r'^(\s*)description:\s*(.*)', line)
            if desc_match:
                found_desc = True
                indent = desc_match.group(1)
                rest = desc_match.group(2)

                if rest == '' or rest.startswith('>') or rest.startswith('|'):
                    # 多行描述开始
                    in_description = True
                    desc_lines = [line]
                    desc_indent = indent + '  '
                    i += 1
                    continue
                elif rest.strip():
                    # 单行描述
                    new_lines.append(f"{indent}description: {rest.strip()}（{cn_text}）")
                    i += 1
                    continue
            else:
                new_lines.append(line)
                i += 1
        else:
            # 在 multi-line description 中
            if line.startswith(desc_indent) or line.strip() == '':
                desc_lines.append(line)
                i += 1
            else:
                # description 结束
                in_description = False
                # 处理多行description
                first_line = desc_lines[0]
                rest_lines = desc_lines[1:]
                # 在 block scalar 末尾添加中文
                if rest_lines and rest_lines[-1].strip():
                    # 有内容，在最后一行追加
                    last_idx = len(rest_lines) - 1
                    if rest_lines[last_idx].strip():
                        rest_lines[last_idx] = rest_lines[last_idx].rstrip() + f"  ——{cn_text}"
                else:
                    # 在末尾添加一行
                    rest_lines.append(f"{desc_indent}——{cn_text}")

                new_lines.append(first_line)
                new_lines.extend(rest_lines)
                new_lines.append(line)
                i += 1

    if in_description:
        # description 一直到最后
        first_line = desc_lines[0]
        rest_lines = desc_lines[1:]
        if rest_lines and rest_lines[-1].strip():
            last_idx = len(rest_lines) - 1
            rest_lines[last_idx] = rest_lines[last_idx].rstrip() + f"  ——{cn_text}"
        else:
            rest_lines.append(f"{desc_indent}——{cn_text}")
        new_lines.append(first_line)
        new_lines.extend(rest_lines)

    if not found_desc:
        # 没有 description 字段，添加到 name 后面
        name_match = re.match(r'^(\s*)name:\s*(\S+)', yaml_text, re.MULTILINE)
        if name_match:
            name_end = name_match.end()
            # 在 name 行后面插入
            rest = yaml_text[name_end:]
            yaml_text = yaml_text[:name_end] + f"\ndescription: {cn_text}" + rest
        else:
            # 加在第一行后面
            first_newline = yaml_text.find('\n')
            yaml_text = yaml_text[:first_newline+1] + f"description: {cn_text}\n" + yaml_text[first_newline+1:]
        return yaml_text

    return '\n'.join(new_lines)

def process_skill(path, skill_name):
    """处理单个 SKILL.md"""
    filepath = os.path.join(path, "SKILL.md")
    if not os.path.exists(filepath):
        print(f"  [跳过] {filepath} 不存在")
        return

    cn = CN_DESC.get(skill_name)
    if not cn:
        print(f"  [跳过] {skill_name} 无中文映射")
        return

    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    yaml_text, body = parse_yaml_frontmatter(content)
    if yaml_text is None:
        print(f"  [跳过] {skill_name} 无 YAML frontmatter")
        return

    new_yaml = update_description_in_yaml(yaml_text, cn)
    if new_yaml == yaml_text:
        print(f"  [无变化] {skill_name}")
        return

    new_content = f"---\n{new_yaml}\n---\n{body}"
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print(f"  [OK] {skill_name}")

def main():
    base_dir = "D:/dxClaude"

    # 处理 .claude/skills/ 中的真实目录
    skills_dir = os.path.join(base_dir, ".claude", "skills")
    print("=== 处理 .claude/skills/ ===")
    for item in sorted(os.listdir(skills_dir)):
        item_path = os.path.join(skills_dir, item)
        if os.path.isdir(item_path) and not os.path.islink(item_path):
            process_skill(item_path, item)

    # 处理 .agents/skills/ 中的 symlink 目标
    agents_dir = os.path.join(base_dir, ".agents", "skills")
    print("\n=== 处理 .agents/skills/ ===")
    for item in sorted(os.listdir(agents_dir)):
        item_path = os.path.join(agents_dir, item)
        if os.path.isdir(item_path):
            process_skill(item_path, item)

    print("\n完成！")

if __name__ == "__main__":
    main()
