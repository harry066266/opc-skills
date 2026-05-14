#!/usr/bin/env python3
"""
Grading script for opc-branch-management skill.

Performs static analysis on SKILL.md to verify it contains the
expected elements for each evaluation case.

Usage:
    python3 grade_branch_management.py [--skill-dir <dir>] [--output <file>]

Output: grading.json with pass/fail for each assertion.
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


def load_skill_md(skill_dir: Path) -> tuple[str, str]:
    """Load SKILL.md content from skill directory."""
    skill_md_path = skill_dir / "SKILL.md"
    if not skill_md_path.exists():
        raise FileNotFoundError(f"SKILL.md not found at {skill_md_path}")
    return skill_md_path.read_text(encoding="utf-8")


def load_evals(skill_dir: Path) -> list[dict]:
    """Load evals.json from skill directory."""
    evals_path = skill_dir / "evals" / "evals.json"
    if not evals_path.exists():
        raise FileNotFoundError(f"evals.json not found at {evals_path}")
    with open(evals_path, encoding="utf-8") as f:
        data = json.load(f)
    return data.get("evals", [])


# Check functions - each returns (passed: bool, evidence: str)
CHECK_FUNCTIONS = {
    "output_contains_mcp": lambda content, expected: (
        expected.lower() in content.lower(),
        f"Looking for '{expected}' in skill content"
    ),

    "output_contains_normalized_name": lambda content, expected: (
        expected in content,
        f"Looking for normalized name '{expected}' in skill content"
    ),

    "output_contains_source": lambda content, expected: (
        expected in content,
        f"Looking for source '{expected}' in skill content"
    ),

    "output_contains_checkout_suggestion": lambda content, expected: (
        expected.lower() in content.lower() or "git switch" in content.lower(),
        f"Looking for checkout suggestion containing '{expected}'"
    ),

    "output_contains_tag": lambda content, expected: (
        expected in content,
        f"Looking for tag '{expected}' in skill content"
    ),

    "output_has_structure": lambda content, expected: (
        expected.lower() in content.lower(),
        f"Looking for operation type '{expected}' in skill content"
    ),

    "output_contains_gitlab_url": lambda content, expected: (
        "gitlab" in content.lower() and ("url" in content.lower() or "仓库" in content),
        "Looking for gitlab_url field in skill content"
    ),

    "output_has_branch_info": lambda content, expected: (
        "分支" in content or "branch" in content.lower(),
        "Looking for branch information in skill content"
    ),

    "output_contains_source_and_target": lambda content, expected: (
        "源" in content or "source" in content.lower(),
        f"Looking for source and target mention in skill content"
    ),

    "output_contains_unsupported_error": lambda content, expected: (
        ("不支持" in content or "unsupported" in content.lower())
        and ("主机" in content or "host" in content.lower()),
        "Looking for unsupported host error message"
    ),

    "output_contains_supported_hosts": lambda content, expected: (
        "gitlab.myhexin.com" in content,
        "Looking for list of supported GitLab hosts"
    ),

    "output_contains_fix_type": lambda content, expected: (
        expected in content.lower() or "fix" in content.lower(),
        f"Looking for fix type indication in skill content"
    ),

    "output_asks_for_tag": lambda content, expected: (
        "tag" in content.lower() and ("询问" in content or "ask" in content.lower() or "选择" in content),
        "Looking for tag selection prompt in skill content"
    ),

    "output_contains_dirty_warning": lambda content, expected: (
        "dirty" in content.lower() or ("未提交" in content and "更改" in content),
        "Looking for dirty repo warning in skill content"
    ),

    "output_continues_after_warning": lambda content, expected: (
        "继续" in content or "continue" in content.lower(),
        "Looking for continue operation after warning in skill content"
    ),

    "output_has_inferred_target": lambda content, expected: (
        "推断" in content or "infer" in content.lower() or "目标" in content,
        "Looking for target inference in skill content"
    ),

    # Static analysis checks for SKILL.md documentation coverage
    "content_has_naming_rules": lambda content, expected: (
        ("命名" in content or "normalize" in content.lower())
        and ("规范" in content or "rule" in content.lower()),
        "Looking for branch naming rules documentation"
    ),

    "content_has_tag_documentation": lambda content, expected: (
        "tag" in content.lower() and ("fix" in content.lower() or "来源" in content),
        "Looking for tag-related documentation (fix branch creation)"
    ),

    "content_has_source_branch_documentation": lambda content, expected: (
        "create_from" in content or ("来源" in content and "分支" in content),
        "Looking for source branch documentation"
    ),

    "content_has_prefix_enforcement": lambda content, expected: (
        ("前缀" in content or "prefix" in content.lower())
        and ("feature" in content.lower() or "release" in content.lower() or "fix" in content.lower()),
        "Looking for branch prefix enforcement documentation"
    ),

    "content_has_mcp_inner": lambda content, expected: (
        "code_fork_dev" in content and "inner" in content.lower(),
        "Looking for inner MCP documentation"
    ),

    "content_has_mcp_outer": lambda content, expected: (
        "code_outer_fork_dev" in content and "outer" in content.lower(),
        "Looking for outer MCP documentation"
    ),

    "content_has_context_script": lambda content, expected: (
        "branch_context" in content.lower() or "获取仓库上下文" in content,
        "Looking for context script documentation"
    ),

    "content_has_failure_handling": lambda content, expected: (
        "失败" in content or "error" in content.lower() or "处理" in content,
        "Looking for failure handling documentation"
    ),

    "content_has_jira_extraction": lambda content, expected: (
        ("Jira" in content or "jira" in content.lower())
        and ("ticket" in content.lower() or "提取" in content or "extract" in content.lower()),
        "Looking for Jira ticket extraction logic"
    ),

    "content_has_jira_case_insensitive": lambda content, expected: (
        ("Jira" in content or "jira" in content.lower())
        and ("大写" in content or "uppercase" in content.lower() or "upper" in content.lower()),
        "Looking for Jira case insensitive handling"
    ),

    "content_has_conflict_handling": lambda content, expected: (
        "冲突" in content or "conflict" in content.lower() or "already exists" in content.lower(),
        "Looking for branch name conflict handling"
    ),

    "content_has_date_suffix_fallback": lambda content, expected: (
        ("日期" in content or "date" in content.lower())
        and ("后缀" in content or "suffix" in content.lower() or "YYYYMMDD" in content),
        "Looking for date suffix fallback mechanism"
    ),

    "content_has_ssh_to_http_conversion": lambda content, expected: (
        ("SSH" in content or "ssh" in content.lower())
        and ("HTTP" in content or "http" in content.lower()
        and ("转换" in content or "convert" in content.lower() or "格式" in content)),
        "Looking for SSH to HTTP URL conversion"
    ),

    "output_contains_jira_info": lambda content, expected: (
        "NEWS-" in content or expected in content,
        f"Looking for Jira ticket info '{expected}' in output"
    ),
}


def run_check(check_type: str, content: str, expected: Any) -> tuple[bool, str]:
    """Run a single check function."""
    if check_type not in CHECK_FUNCTIONS:
        return False, f"Unknown check type: {check_type}"
    return CHECK_FUNCTIONS[check_type](content, expected)


def grade_eval_case(eval_case: dict, skill_content: str) -> dict:
    """Grade a single eval case against skill content."""
    eval_id = eval_case.get("id", 0)
    eval_name = eval_case.get("name", "unknown")
    assertions = eval_case.get("assertions", [])

    graded_assertions = []
    all_passed = True

    for assertion in assertions:
        assertion_id = assertion.get("id", "unknown")
        check_type = assertion.get("check", "")
        expected = assertion.get("expected")
        text = assertion.get("text", "")

        passed, evidence = run_check(check_type, skill_content, expected)

        graded_assertions.append({
            "id": assertion_id,
            "text": text,
            "check": check_type,
            "expected": expected,
            "passed": passed,
            "evidence": evidence
        })

        if not passed:
            all_passed = False

    return {
        "id": eval_id,
        "name": eval_name,
        "passed": all_passed,
        "assertions": graded_assertions
    }


def grade_skill(skill_dir: Path) -> dict:
    """Grade all eval cases for the opc-branch-management skill."""
    skill_content = load_skill_md(skill_dir)
    evals = load_evals(skill_dir)

    graded_evals = []
    total_passed = 0
    total_failed = 0

    for eval_case in evals:
        graded = grade_eval_case(eval_case, skill_content)
        graded_evals.append(graded)
        if graded["passed"]:
            total_passed += 1
        else:
            total_failed += 1

    total = len(evals)

    return {
        "skill_name": "opc-branch-management",
        "skill_dir": str(skill_dir),
        "total_evals": total,
        "passed": total_passed,
        "failed": total_failed,
        "pass_rate": total_passed / total if total > 0 else 0.0,
        "evals": graded_evals,
        "summary": {
            "total": total,
            "passed": total_passed,
            "failed": total_failed,
            "pass_rate": total_passed / total if total > 0 else 0.0
        }
    }


def main():
    parser = argparse.ArgumentParser(
        description="Grade opc-branch-management skill against eval cases"
    )
    parser.add_argument(
        "--skill-dir",
        type=Path,
        default=Path(__file__).parent.parent,
        help="Path to opc-branch-management skill directory"
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Output path for grading.json (default: stdout)"
    )
    args = parser.parse_args()

    if not args.skill_dir.exists():
        print(f"Error: Skill directory not found: {args.skill_dir}", file=sys.stderr)
        sys.exit(1)

    try:
        result = grade_skill(args.skill_dir)
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    output = json.dumps(result, ensure_ascii=False, indent=2)

    if args.output:
        args.output.write_text(output, encoding="utf-8")
        print(f"Grading results written to: {args.output}")
    else:
        print(output)

    # Print summary
    summary = result["summary"]
    print(f"\nSummary: {summary['passed']}/{summary['total']} evals passed ({summary['pass_rate']*100:.1f}%)")

    # Print failed evals
    if summary['failed'] > 0:
        print("\nFailed evals:")
        for eval_result in result["evals"]:
            if not eval_result["passed"]:
                print(f"  - {eval_result['name']} (id={eval_result['id']})")
                for assertion in eval_result["assertions"]:
                    if not assertion["passed"]:
                        print(f"      FAILED: {assertion['text']}")

    sys.exit(0 if summary['failed'] == 0 else 1)


if __name__ == "__main__":
    main()
