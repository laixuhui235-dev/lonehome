#!/usr/bin/env python3
"""修复重复中文描述后，重新正确添加（处理 symlink 问题）"""

import os, re

# 中文描述映射
CN_DESC = {
    "audit-reproducibility": "审计论文可复现性，对照代码输出验证数值声明",
    "checkpoint": "保存会话快照，记录进度/决策/待办，用于断点续传",
    "commit": "Git 提交/PR/合并一站式工作流",
    "compile-latex": "XeLaTeX 编译 Beamer 幻灯片（3遍+参考文献）",
    "context-status": "查看上下文用量和会话健康状态",
    "create-lecture": "创建讲座幻灯片",
    "data-analysis": "R 数据探索→清洗→回归→出版级图表",
    "deep-audit": "深度审计",
    "deploy": "Quarto 渲染并发布到 GitHub Pages",
    "devils-advocate": "对抗性审查幻灯片教学设计",
    "extract-tikz": "提取 TikZ 图形 → PDF → SVG",
    "interview-me": "模拟面试练习",
    "learn": "学习辅助工具",
    "lit-review": "文献综述撰写",
    "new-diagram": "创建新图表/示意图",
    "pedagogy-review": "评估幻灯片的教学设计",
    "permission-check": "权限检查",
    "preregister": "研究预注册",
    "proofread": "校对语法/拼写/术语/学术写作质量",
    "qa-quarto": "Quarto 文件质量检查",
    "research-ideation": "研究构思/头脑风暴",
    "respond-to-referees": "回复审稿人意见",
    "review-paper": "论文审稿",
    "review-r": "R 代码审查",
    "seven-pass-review": "七轮深度审稿流程",
    "slide-excellence": "幻灯片卓越性检查",
    "translate-to-quarto": "Beamer LaTeX 转 Quarto",
    "validate-bib": "BibTeX 参考文献验证",
    "verify-claims": "验证引用准确性",
    "visual-audit": "图表质量审计",
    "write-paper": "一站式论文/实验报告写作（调研→写作→编译→校对→审稿）",

    "brainstorming": "创意构思：执行前探索需求/方案/设计",
    "dispatching-parallel-agents": "并行派发独立子任务给多个 agent",
    "executing-plans": "按计划逐步执行，每步检查",
    "finishing-a-development-branch": "分支完成收尾：合并/PR 决策",
    "receiving-code-review": "接收代码审查意见并处理",
    "requesting-code-review": "发起并行代码审查",
    "subagent-driven-development": "派发子 agent 分阶段开发",
    "systematic-debugging": "系统化调试：观察→假设→验证→修复",
    "test-driven-development": "TDD 红-绿-重构循环",
    "using-git-worktrees": "用 git worktree 隔离功能分支",
    "using-superpowers": "Superpowers 入口 skill",
    "verification-before-completion": "完成前检查清单验证",
    "writing-plans": "复杂任务分解为可执行计划",
    "writing-skills": "创建自定义 skill（元技能）",

    "caveman": "极简模式：节省 ~75% token，只保留技术核心",
    "diagnose": "结构化调试",
    "grill-with-docs": "追问式需求澄清，输出术语表",
    "grill-me": "对抗性追问澄清需求",
    "handoff": "会话交接/上下文传递",
    "improve-codebase-architecture": "改进代码库架构",
    "prototype": "快速原型开发",
    "setup-matt-pocock-skills": "安装 mattpocock skill 集合",
    "tdd": "TDD（简单版）",
    "to-issues": "TODO 转为 GitHub Issues",
    "to-prd": "想法转为产品需求文档",
    "triage": "问题分类/优先级排序",
    "write-a-skill": "自然语言创建自定义 skill",
    "zoom-out": "获取全局视角",

    "find-skills": "搜索 20 万+ Skill 的搜索引擎",
    "skill-creator": "自然语言创建 Skill（Anthropic 官方）",
    "super-search": "搜索跨会话记忆/工作记录",
}

def remove_all_chinese_annotations(text):
    """移除所有已添加的中文注释"""
    # 移除 （中文）
    text = re.sub(r'（[^）]*?）', '', text)
    # 移除  ——中文
    text = re.sub(r'  ——[^\n]*', '', text)
    # 清理多余空格
    text = re.sub(r' +\.', '.', text)
    text = re.sub(r' +', ' ', text)
    return text

def add_chinese_to_singleline(line, cn):
    """给单行描述追加中文"""
    if '（' in line or '——' in line:
        line = remove_all_chinese_annotations(line)
    line = line.rstrip()
    line += f"（{cn}）"
    return line

def add_chinese_to_block(lines, cn):
    """给多行 block scalar 描述追加中文（在最后一行加）"""
    # 先移除已有的中文
    new_lines = []
    for l in lines:
        l = remove_all_chinese_annotations(l)
        new_lines.append(l)
    # 在最后一行追加
    last = new_lines[-1].rstrip()
    new_lines[-1] = f"{last}  ——{cn}"
    return new_lines

def process_one(path, cn):
    """处理一个 SKILL.md"""
    fp = os.path.join(path, "SKILL.md")
    if not os.path.exists(fp):
        return

    with open(fp, 'r', encoding='utf-8') as f:
        content = f.read()

    original = content

    # 只处理第一个 YAML frontmatter
    fm_match = re.match(r'^---\s*\n(.*?)\n---', content, re.DOTALL)
    if not fm_match:
        return False

    fm_text = fm_match.group(1)
    # 只处理第一处 description（在 frontmatter 内）
    new_fm = _process_fm_description(fm_text, cn)
    if new_fm == fm_text:
        return False

    content = content[:fm_match.start(1)] + new_fm + content[fm_match.end(1):]
    with open(fp, 'w', encoding='utf-8') as f:
        f.write(content)
    return True


def _process_fm_description(fm_text, cn):
    """处理 frontmatter 内的 description 字段"""
    lines = fm_text.split('\n')
    new_lines = []
    i = 0
    found_desc = False

    while i < len(lines):
        line = lines[i]
        m = re.match(r'^(\s*)description:\s*(.*)', line)
        if m and not found_desc:
            found_desc = True
            indent = m.group(1)
            rest = m.group(2).strip()

            if rest == '' or rest == '>' or rest == '|':
                new_lines.append(line)
                i += 1
                block_lines = []
                while i < len(lines):
                    if lines[i].startswith('  ') or lines[i].strip() == '':
                        block_lines.append(lines[i])
                        i += 1
                    else:
                        break
                if block_lines:
                    block_lines = add_chinese_to_block(block_lines, cn)
                    new_lines.extend(block_lines)
                else:
                    new_lines.append(f"  ——{cn}")
            else:
                new_lines.append(add_chinese_to_singleline(line, cn))
                i += 1
        else:
            new_lines.append(line)
            i += 1

    return '\n'.join(new_lines)

# 确定唯一的处理路径（避免 symlink 重复）
all_targets = set()
claude_skills = "D:/dxClaude/.claude/skills"
agents_skills = "D:/dxClaude/.agents/skills"

# .claude/skills/ 中真实目录（非 symlink）
for item in os.listdir(claude_skills):
    item_path = os.path.join(claude_skills, item)
    if os.path.isdir(item_path) and not os.path.islink(item_path):
        all_targets.add(item_path)

# .agents/skills/ 中所有
for item in os.listdir(agents_skills):
    item_path = os.path.join(agents_skills, item)
    if os.path.isdir(item_path):
        all_targets.add(item_path)

count = 0
for p in sorted(all_targets):
    name = os.path.basename(p)
    cn = CN_DESC.get(name)
    if cn and process_one(p, cn):
        print(f"  [OK] {name}")
        count += 1

print(f"\n完成！处理了 {count} 个 skill")
