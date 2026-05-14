#!/usr/bin/env python3
# coding: utf-8
"""
GitLab MR 全面操作工具 (GitLab 14.10.5, 默认 http://gitlab.myhexin.com)
支持: 查询、评论、创建、审批、合并、关闭、更新、流水线、提交、标签管理
依赖: requests
"""
import argparse
import os
import urllib.parse
import requests
import json
import re
from typing import List, Dict, Optional

BASE = os.getenv("GITLAB_API_BASE", "http://gitlab.myhexin.com/api/v4")
TOKEN = os.getenv("GITLAB_TOKEN")

def headers():
    if not TOKEN:
        raise SystemExit("GITLAB_TOKEN is required")
    return {"PRIVATE-TOKEN": TOKEN}

def encode_path(path: str) -> str:
    return urllib.parse.quote(path, safe="")

def get_project_id(path: str):
    url = f"{BASE}/projects/{encode_path(path)}"
    r = requests.get(url, headers=headers(), timeout=10)
    r.raise_for_status()
    return r.json()["id"]

def list_mrs(pid: int, state="opened", search=None, per_page=20):
    params = {"state": state, "per_page": per_page}
    if search:
        params["search"] = search
    url = f"{BASE}/projects/{pid}/merge_requests"
    r = requests.get(url, headers=headers(), params=params, timeout=15)
    r.raise_for_status()
    return r.json()

def mr_detail(pid: int, iid: int, include_changes=True):
    r1 = requests.get(f"{BASE}/projects/{pid}/merge_requests/{iid}", headers=headers(), timeout=15)
    r1.raise_for_status()

    changes = []
    if include_changes:
        r2 = requests.get(f"{BASE}/projects/{pid}/merge_requests/{iid}/changes", headers=headers(), timeout=30)
        r2.raise_for_status()
        changes = r2.json().get("changes", [])

    return {"detail": r1.json(), "changes": changes}

def list_notes(pid: int, iid: int, per_page=100):
    """获取所有评论和讨论"""
    url = f"{BASE}/projects/{pid}/merge_requests/{iid}/notes"
    r = requests.get(url, headers=headers(), params={"per_page": per_page}, timeout=10)
    r.raise_for_status()
    return r.json()

def list_discussions(pid: int, iid: int, per_page=100):
    """获取所有讨论（包含行内评论）"""
    url = f"{BASE}/projects/{pid}/merge_requests/{iid}/discussions"
    r = requests.get(url, headers=headers(), params={"per_page": per_page}, timeout=10)
    r.raise_for_status()
    return r.json()

def add_comment(pid: int, iid: int, body: str):
    url = f"{BASE}/projects/{pid}/merge_requests/{iid}/notes"
    r = requests.post(url, headers=headers(), data={"body": body}, timeout=10)
    r.raise_for_status()
    return r.json()

def add_inline_comment(pid: int, iid: int, body: str, new_path: str, head_sha: str,
                       base_sha: str, start_sha: str,
                       new_line: Optional[int] = None,
                       old_path: Optional[str] = None, old_line: Optional[int] = None):
    if new_line is None and old_line is None:
        raise ValueError("必须提供 new_line 或 old_line 中的至少一个")

    url = f"{BASE}/projects/{pid}/merge_requests/{iid}/discussions"

    position = {
        "position_type": "text",
        "base_sha": base_sha,
        "start_sha": start_sha,
        "head_sha": head_sha,
        "old_path": old_path if old_path else new_path,
        "new_path": new_path
    }

    if new_line is not None:
        position["new_line"] = new_line
    if old_line is not None:
        position["old_line"] = old_line

    payload = {"body": body, "position": position}
    r = requests.post(url, headers=headers(), json=payload, timeout=10)
    r.raise_for_status()
    return r.json()

def reply_to_discussion(pid: int, iid: int, discussion_id: str, body: str):
    """回复某个讨论"""
    url = f"{BASE}/projects/{pid}/merge_requests/{iid}/discussions/{discussion_id}/notes"
    r = requests.post(url, headers=headers(), data={"body": body}, timeout=10)
    r.raise_for_status()
    return r.json()

def parse_diff_to_lines(changes: Dict) -> List[Dict]:
    result = []
    for change in changes.get("changes", []):
        old_path = change.get("old_path", "")
        new_path = change.get("new_path", "")
        diff_text = change.get("diff", "")

        if not diff_text:
            continue

        lines = diff_text.split('\n')
        old_line_no = None
        new_line_no = None

        for line in lines:
            hunk_match = re.match(r'^@@\s+-(\d+)(?:,\d+)?\s+\+(\d+)(?:,\d+)?\s+@@', line)
            if hunk_match:
                old_line_no = int(hunk_match.group(1))
                new_line_no = int(hunk_match.group(2))
                continue

            if old_line_no is None or new_line_no is None:
                continue

            if line.startswith('---') or line.startswith('+++') or line.startswith('\\'):
                continue

            if line.startswith('+'):
                result.append({
                    "file": new_path, "old_path": old_path, "new_path": new_path,
                    "new_line": new_line_no, "old_line": None,
                    "content": line, "change_type": "added"
                })
                new_line_no += 1
            elif line.startswith('-'):
                result.append({
                    "file": old_path, "old_path": old_path, "new_path": new_path,
                    "new_line": None, "old_line": old_line_no,
                    "content": line, "change_type": "deleted"
                })
                old_line_no += 1
            elif line.startswith(' '):
                result.append({
                    "file": new_path, "old_path": old_path, "new_path": new_path,
                    "new_line": new_line_no, "old_line": old_line_no,
                    "content": line, "change_type": "unchanged"
                })
                old_line_no += 1
                new_line_no += 1

    return result

def batch_add_comments(pid: int, iid: int, comments: List[Dict], mr_data: Dict) -> List[Dict]:
    results = []
    head_sha = mr_data["detail"]["diff_refs"]["head_sha"]
    base_sha = mr_data["detail"]["diff_refs"].get("base_sha")
    start_sha = mr_data["detail"]["diff_refs"].get("start_sha")

    for comment in comments:
        try:
            if comment.get("type") == "inline" and comment.get("file") and comment.get("line"):
                if not base_sha or not start_sha:
                    raise ValueError("行内评论需要 base_sha 和 start_sha")

                result = add_inline_comment(
                    pid, iid, comment["body"], comment["file"],
                    head_sha, base_sha, start_sha,
                    new_line=comment.get("line"),
                    old_path=comment.get("old_file"),
                    old_line=comment.get("old_line")
                )
                results.append({"success": True, "data": result, "comment": comment})
            else:
                result = add_comment(pid, iid, comment["body"])
                results.append({"success": True, "data": result, "comment": comment})
        except Exception as e:
            results.append({"success": False, "error": str(e), "comment": comment})

    return results

def create_mr(pid: int, source_branch: str, target_branch: str, title: str,
              description: Optional[str] = None, reviewer: Optional[str] = None,
              labels: Optional[str] = None, remove_source_branch: bool = True,
              squash: bool = False) -> Dict:
    url = f"{BASE}/projects/{pid}/merge_requests"

    payload = {
        "source_branch": source_branch,
        "target_branch": target_branch,
        "title": title,
        "remove_source_branch": remove_source_branch,
        "squash": squash
    }

    if description:
        payload["description"] = description
    if labels:
        payload["labels"] = labels

    if reviewer:
        reviewer_ids = []
        for r in reviewer.split(","):
            r = r.strip()
            if not r:
                continue
            try:
                user_url = f"{BASE}/users?username={r}"
                resp = requests.get(user_url, headers=headers(), timeout=10)
                if resp.status_code == 200:
                    users = resp.json()
                    if users:
                        reviewer_ids.append(users[0]["id"])
            except Exception:
                pass

        if reviewer_ids:
            payload["reviewer_ids"] = reviewer_ids

    r = requests.post(url, headers=headers(), json=payload, timeout=15)
    r.raise_for_status()
    return r.json()

def approve_mr(pid: int, iid: int) -> Dict:
    """审批 MR"""
    url = f"{BASE}/projects/{pid}/merge_requests/{iid}/approve"
    r = requests.post(url, headers=headers(), timeout=10)
    r.raise_for_status()
    return r.json()

def unapprove_mr(pid: int, iid: int) -> Dict:
    """撤销审批"""
    url = f"{BASE}/projects/{pid}/merge_requests/{iid}/unapprove"
    r = requests.post(url, headers=headers(), timeout=10)
    r.raise_for_status()
    return r.json()

def merge_mr(pid: int, iid: int, squash: bool = False,
              squash_commit_message: Optional[str] = None,
              merge_commit_message: Optional[str] = None) -> Dict:
    """合并 MR"""
    url = f"{BASE}/projects/{pid}/merge_requests/{iid}/merge"

    payload = {"squash": squash}
    if squash_commit_message:
        payload["squash_commit_message"] = squash_commit_message
    if merge_commit_message:
        payload["merge_commit_message"] = merge_commit_message

    r = requests.put(url, headers=headers(), json=payload, timeout=15)
    r.raise_for_status()
    return r.json()

def close_mr(pid: int, iid: int) -> Dict:
    """关闭 MR"""
    url = f"{BASE}/projects/{pid}/merge_requests/{iid}"
    r = requests.put(url, headers=headers(), json={"state_event": "close"}, timeout=10)
    r.raise_for_status()
    return r.json()

def reopen_mr(pid: int, iid: int) -> Dict:
    """重新打开 MR"""
    url = f"{BASE}/projects/{pid}/merge_requests/{iid}"
    r = requests.put(url, headers=headers(), json={"state_event": "reopen"}, timeout=10)
    r.raise_for_status()
    return r.json()

def update_mr(pid: int, iid: int, title: Optional[str] = None,
              description: Optional[str] = None, target_branch: Optional[str] = None,
              reviewer: Optional[str] = None, add_labels: Optional[str] = None,
              remove_labels: Optional[str] = None,
              state_event: Optional[str] = None) -> Dict:
    """更新 MR"""
    url = f"{BASE}/projects/{pid}/merge_requests/{iid}"

    payload = {}
    if title:
        payload["title"] = title
    if description:
        payload["description"] = description
    if target_branch:
        payload["target_branch"] = target_branch
    if state_event:
        payload["state_event"] = state_event

    if reviewer:
        reviewer_ids = []
        for r in reviewer.split(","):
            r = r.strip()
            if not r:
                continue
            try:
                user_url = f"{BASE}/users?username={r}"
                resp = requests.get(user_url, headers=headers(), timeout=10)
                if resp.status_code == 200:
                    users = resp.json()
                    if users:
                        reviewer_ids.append(users[0]["id"])
            except Exception:
                pass
        if reviewer_ids:
            payload["reviewer_ids"] = reviewer_ids

    r = requests.put(url, headers=headers(), json=payload, timeout=10)
    r.raise_for_status()
    result = r.json()

    # 处理标签的添加和移除
    if add_labels or remove_labels:
        current_labels = result.get("labels", [])
        labels_to_add = [l.strip() for l in add_labels.split(",")] if add_labels else []
        labels_to_remove = [l.strip() for l in remove_labels.split(",")] if remove_labels else []

        new_labels = [l for l in current_labels if l not in labels_to_remove]
        new_labels.extend(labels_to_add)
        new_labels = list(set(new_labels))

        # 更新标签
        r2 = requests.put(url, headers=headers(), json={"labels": ",".join(new_labels)}, timeout=10)
        r2.raise_for_status()
        result = r2.json()

    return result

def get_mr_pipelines(pid: int, iid: int) -> List[Dict]:
    """获取 MR 关联的流水线"""
    url = f"{BASE}/projects/{pid}/merge_requests/{iid}/pipelines"
    r = requests.get(url, headers=headers(), timeout=15)
    r.raise_for_status()
    return r.json()

def get_mr_commits(pid: int, iid: int) -> List[Dict]:
    """获取 MR 的提交记录"""
    url = f"{BASE}/projects/{pid}/merge_requests/{iid}/commits"
    r = requests.get(url, headers=headers(), timeout=15)
    r.raise_for_status()
    return r.json()

def main():
    parser = argparse.ArgumentParser(description="GitLab MR 全面操作工具")

    # 基础参数
    parser.add_argument("--path", required=True, help="项目路径")
    parser.add_argument("--state", default="opened", help="列表状态 opened/closed/merged")
    parser.add_argument("--search", default="", help="搜索关键词")
    parser.add_argument("--limit", type=int, default=20, help="列表条数")
    parser.add_argument("--mr", type=int, help="MR IID")

    # 创建 MR
    parser.add_argument("--create-mr", action="store_true", help="创建新 MR")
    parser.add_argument("--source-branch", help="源分支名")
    parser.add_argument("--target-branch", help="目标分支名")
    parser.add_argument("--title", help="MR 标题")
    parser.add_argument("--description", help="MR 描述")
    parser.add_argument("--reviewer", help="审核人用户名（逗号分隔）")
    parser.add_argument("--labels", help="标签（逗号分隔）")
    parser.add_argument("--remove-source-branch", action="store_true", default=True)
    parser.add_argument("--no-remove-source-branch", action="store_true")
    parser.add_argument("--squash", action="store_true", help="squash commits")

    # 审批/合并/关闭
    parser.add_argument("--approve", action="store_true", help="审批 MR")
    parser.add_argument("--unapprove", action="store_true", help="撤销审批")
    parser.add_argument("--merge", action="store_true", help="合并 MR")
    parser.add_argument("--close", action="store_true", help="关闭 MR")
    parser.add_argument("--reopen", action="store_true", help="重新打开 MR")
    parser.add_argument("--squash-commit-message", help="squash 提交信息")
    parser.add_argument("--merge-commit-message", help="合并提交信息")

    # 更新 MR
    parser.add_argument("--update-mr", action="store_true", help="更新 MR")
    parser.add_argument("--add-label", help="添加标签（逗号分隔）")
    parser.add_argument("--remove-label", help="移除标签（逗号分隔）")

    # 评论
    parser.add_argument("--comment", help="评论内容")
    parser.add_argument("--inline", action="store_true", help="行内评论")
    parser.add_argument("--file", help="行内评论文件路径")
    parser.add_argument("--line", type=int, help="行号")
    parser.add_argument("--old-file", help="旧文件路径")
    parser.add_argument("--old-line", type=int, help="旧文件行号")
    parser.add_argument("--parse-diff", action="store_true", help="解析 diff")
    parser.add_argument("--batch-comments", help="批量评论 JSON 文件")

    # 回复评论
    parser.add_argument("--reply-discussion", help="回复的 discussion ID")
    parser.add_argument("--notes", action="store_true", help="获取所有评论和讨论")
    parser.add_argument("--discussions", action="store_true", help="获取所有讨论")

    # 流水线/提交
    parser.add_argument("--pipelines", action="store_true", help="查看流水线")
    parser.add_argument("--commits", action="store_true", help="查看提交")

    args = parser.parse_args()
    pid = get_project_id(args.path)

    # 创建 MR
    if args.create_mr:
        if not (args.source_branch and args.target_branch and args.title):
            raise SystemExit("创建 MR 需要 --source-branch、--target-branch 和 --title")
        remove_source = not args.no_remove_source_branch
        mr = create_mr(pid, args.source_branch, args.target_branch, args.title,
                       description=args.description, reviewer=args.reviewer,
                       labels=args.labels, remove_source_branch=remove_source,
                       squash=args.squash)
        print(json.dumps({"mr": mr}, ensure_ascii=False, indent=2))
        return

    # MR 操作（需要 --mr）
    if args.mr:
        # 审批
        if args.approve:
            mr = approve_mr(pid, args.mr)
            print(json.dumps({"approved": True, "mr": mr}, ensure_ascii=False, indent=2))
            return

        if args.unapprove:
            mr = unapprove_mr(pid, args.mr)
            print(json.dumps({"unapproved": True, "mr": mr}, ensure_ascii=False, indent=2))
            return

        # 合并
        if args.merge:
            mr = merge_mr(pid, args.mr, squash=args.squash,
                          squash_commit_message=args.squash_commit_message,
                          merge_commit_message=args.merge_commit_message)
            print(json.dumps({"merged": True, "mr": mr}, ensure_ascii=False, indent=2))
            return

        # 关闭
        if args.close:
            mr = close_mr(pid, args.mr)
            print(json.dumps({"closed": True, "mr": mr}, ensure_ascii=False, indent=2))
            return

        # 重新打开
        if args.reopen:
            mr = reopen_mr(pid, args.mr)
            print(json.dumps({"reopened": True, "mr": mr}, ensure_ascii=False, indent=2))
            return

        # 更新 MR
        if args.update_mr:
            mr = update_mr(pid, args.mr, title=args.title,
                           description=args.description,
                           target_branch=args.target_branch,
                           reviewer=args.reviewer,
                           add_labels=args.add_label,
                           remove_labels=args.remove_label)
            print(json.dumps({"updated": True, "mr": mr}, ensure_ascii=False, indent=2))
            return

        # 流水线
        if args.pipelines:
            pipelines = get_mr_pipelines(pid, args.mr)
            mr_data = mr_detail(pid, args.mr, include_changes=False)
            print(json.dumps({
                "mr": {"title": mr_data["detail"].get("title"),
                       "web_url": mr_data["detail"].get("web_url")},
                "pipelines": pipelines
            }, ensure_ascii=False, indent=2))
            return

        # 提交
        if args.commits:
            commits = get_mr_commits(pid, args.mr)
            mr_data = mr_detail(pid, args.mr, include_changes=False)
            print(json.dumps({
                "mr": {"title": mr_data["detail"].get("title"),
                       "web_url": mr_data["detail"].get("web_url")},
                "commits": commits
            }, ensure_ascii=False, indent=2))
            return

        # 获取评论
        if args.notes:
            notes = list_notes(pid, args.mr)
            mr_data = mr_detail(pid, args.mr, include_changes=False)
            print(json.dumps({
                "mr": {"title": mr_data["detail"].get("title"),
                       "web_url": mr_data["detail"].get("web_url")},
                "notes": notes
            }, ensure_ascii=False, indent=2))
            return

        # 获取讨论
        if args.discussions:
            discussions = list_discussions(pid, args.mr)
            mr_data = mr_detail(pid, args.mr, include_changes=False)
            print(json.dumps({
                "mr": {"title": mr_data["detail"].get("title"),
                       "web_url": mr_data["detail"].get("web_url")},
                "discussions": discussions
            }, ensure_ascii=False, indent=2))
            return

        # 回复评论
        if args.reply_discussion:
            if not args.comment:
                raise SystemExit("回复评论需要 --comment")
            note = reply_to_discussion(pid, args.mr, args.reply_discussion, args.comment)
            print(json.dumps({"replied": True, "note": note}, ensure_ascii=False, indent=2))
            return

        # 基础查询模式
        is_write_op = bool(args.batch_comments or args.comment)
        include_changes = args.parse_diff or not is_write_op

        data = mr_detail(pid, args.mr, include_changes=include_changes)

        notes = []
        if not is_write_op:
            notes = list_notes(pid, args.mr)

        added = None
        parsed_diff = None
        batch_results = None

        if args.parse_diff:
            parsed_diff = parse_diff_to_lines({"changes": data["changes"]})

        if args.batch_comments:
            with open(args.batch_comments, 'r', encoding='utf-8') as f:
                comments = json.load(f)
            batch_results = batch_add_comments(pid, args.mr, comments, data)

        elif args.comment:
            if args.inline:
                if not (args.file and args.line):
                    raise SystemExit("行内评论需要 --file 与 --line")
                head_sha = data["detail"]["diff_refs"]["head_sha"]
                base_sha = data["detail"]["diff_refs"].get("base_sha")
                start_sha = data["detail"]["diff_refs"].get("start_sha")

                if not base_sha or not start_sha:
                    raise SystemExit("行内评论需要 base_sha 和 start_sha")

                added = add_inline_comment(
                    pid, args.mr, args.comment, args.file,
                    head_sha, base_sha, start_sha,
                    new_line=args.line,
                    old_path=args.old_file,
                    old_line=args.old_line
                )
            else:
                added = add_comment(pid, args.mr, args.comment)

        result = {"project_id": pid, "mr_iid": args.mr}

        if batch_results is not None:
            result["batch_results"] = batch_results
            result["summary"] = f"Processed {len(batch_results)} comments"

        if added is not None:
            result["comment_added"] = added

        if parsed_diff is not None:
            result["parsed_diff"] = parsed_diff

        if not is_write_op:
            result["mr"] = data
            result["notes"] = notes
        else:
            result["mr_summary"] = {
                "title": data["detail"].get("title"),
                "web_url": data["detail"].get("web_url"),
                "state": data["detail"].get("state")
            }

        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        # 列出 MR
        mrs = list_mrs(pid, args.state, args.search, args.limit)
        print(json.dumps({"project_id": pid, "list": mrs}, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
