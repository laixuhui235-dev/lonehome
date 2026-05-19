#!/usr/bin/env python3
"""最终修复：完整处理所有格式的 description，清除 block scalar 残留"""

import os, re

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
    "caveman": "极简模式：节省约75% token，只保留技术核心",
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

def get_skill_names(base_dir):
    return {d for d in os.listdir(base_dir) if os.path.isdir(os.path.join(base_dir, d))}

def set_description(filepath, cn_text):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    original = content

    # 找到第一个 frontmatter
    fm_match = re.match(r'^(---\s*\n)(.*?)(\n---)', content, re.DOTALL)
    if not fm_match:
        return False

    prefix, fm, suffix = fm_match.group(1), fm_match.group(2), fm_match.group(3)

    # 找到 description 行及其可能的多行 block
    desc_re = re.compile(r'^description:.*(?:\n  .*)*', re.MULTILINE)
    dm = desc_re.search(fm)

    if dm:
        # 替换整段为单行
        indent = re.match(r'^(\s*)', dm.group()).group(1)
        new_fm = fm[:dm.start()] + f"{indent}description: {cn_text}" + fm[dm.end():]
    else:
        # 没有 description，在 name 后面添加
        new_fm = fm + f"\ndescription: {cn_text}"

    new_content = prefix + new_fm + suffix
    if new_content != original:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        return True
    return False

def main():
    base = "D:/dxClaude"
    agents_dir = os.path.join(base, ".agents", "skills")
    claude_dir = os.path.join(base, ".claude", "skills")

    agents_names = get_skill_names(agents_dir)
    claude_names = get_skill_names(claude_dir)
    only_claude = claude_names - agents_names

    count = 0
    for name in sorted(agents_names):
        cn = CN_DESC.get(name)
        if cn and set_description(os.path.join(agents_dir, name, "SKILL.md"), cn):
            count += 1
    for name in sorted(only_claude):
        cn = CN_DESC.get(name)
        if cn and set_description(os.path.join(claude_dir, name, "SKILL.md"), cn):
            count += 1
    print(f"完成！更新了 {count} 个 skill")

main()
