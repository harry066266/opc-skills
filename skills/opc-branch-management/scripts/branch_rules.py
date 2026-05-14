#!/usr/bin/env python3
"""
Branch naming helper for the opc-branch-management skill.

Usage:
  python3 branch_rules.py --name "<raw>" [--type feature|release|fix|custom]
  python3 branch_rules.py --validate "<branch_name>"
  python3 branch_rules.py --suggest "<partial_name>" [--type feature|release|fix|custom]

Behavior:
  - Preserves letters and case by default.
  - Replaces unsupported characters with '-'.
  - Collapses repeated separators and trims leading/trailing separators.
  - Allows letters, digits, underscores, dots, and hyphens.
  - Enforces reserved prefixes for feature/release/fix types.
  - Prevents custom branches from occupying reserved prefixes directly.
  - Suggests alternative names when there's a conflict.

Output: JSON with original, sanitized, type, final_name, notes, validation info,
        and suggested alternatives if applicable.
"""

from __future__ import annotations

import argparse
import json
import re
import sys

RESERVED_TYPES = ("feature", "release", "fix")
RESERVED_PREFIXES = tuple(f"{name}-" for name in RESERVED_TYPES)
INVALID_CHARS_RE = re.compile(r"[^A-Za-z0-9._-]+")
MULTI_HYPHEN_RE = re.compile(r"-{2,}")
MULTI_DOT_RE = re.compile(r"\.{2,}")
MULTI_UNDERSCORE_RE = re.compile(r"_{2,}")
RESERVED_PREFIX_RE = re.compile(r"^(feature|release|fix)-", re.IGNORECASE)
DATE_PATTERN_RE = re.compile(r"\d{6,8}")  # 6-8 digit date patterns like 20260326


def normalize(raw: str) -> str:
    """Normalize a branch name: sanitize invalid chars, collapse separators."""
    value = raw.strip()
    value = INVALID_CHARS_RE.sub("-", value)
    value = MULTI_HYPHEN_RE.sub("-", value)
    value = MULTI_DOT_RE.sub(".", value)
    value = MULTI_UNDERSCORE_RE.sub("_", value)
    return value.strip("._-")


def is_valid_branch_name(name: str) -> bool:
    """
    Check if a name is a valid git branch name.
    Git branch names cannot:
    - Start with a dot
    - Contain .git/ or contain whitespace
    - Have a path component that is empty
    - End with .lock
    - Contain special chars outside [A-Za-z0-9._/-]
    """
    if not name or name != normalize(name):
        return False
    if name.endswith(".lock"):
        return False
    if name.startswith("."):
        return False
    # Check for git-related dangerous patterns
    dangerous = ("..", ".git", "\0", " ", "~", "^", ":", "\\")
    return not any(d in name for d in dangerous)


def starts_with_reserved(name: str) -> bool:
    """Check if name starts with a reserved prefix (case-insensitive)."""
    lower_name = name.lower()
    return any(lower_name.startswith(prefix) for prefix in RESERVED_PREFIXES)


def strip_reserved_prefix(name: str) -> str:
    """Strip the reserved prefix from a name if present."""
    match = RESERVED_PREFIX_RE.match(name)
    if match:
        prefix = match.group(1)
        rest = name[len(prefix) + 1:]
        return rest.lstrip("._-")
    return name


def ensure_prefix(name: str, branch_type: str, notes: list[str]) -> str:
    """
    Ensure the branch name has the correct prefix for its type.

    For reserved types (feature/release/fix):
      - Strip any existing prefix and re-apply the correct one
      - This allows "fix-xxx" to be re-labeled as "feature-xxx" if type changes

    For custom type:
      - If name starts with reserved prefix, prepend 'work-' to avoid collision
      - This prevents custom branches from accidentally matching branch rules
    """
    if branch_type in RESERVED_TYPES:
        body = strip_reserved_prefix(name)
        prefix = f"{branch_type}-"
        if body and body != name:
            notes.append(f"Reserved prefix normalized to '{prefix}' for requested branch type")
        elif not body:
            # User gave just "feature" or "fix" as name, use just the prefix
            return prefix.rstrip("-")
        return prefix + body if body else prefix.rstrip("-")

    # Custom type
    if starts_with_reserved(name):
        notes.append("Custom branches cannot use reserved prefixes; prepended 'work-'")
        return f"work-{name}"
    return name


def suggest_alternative(name: str, branch_type: str, existing_branches: list[str] = None) -> str | None:
    """
    Suggest an alternative branch name if the proposed name might conflict.
    Returns a suggested name or None if no alternative is needed.
    """
    base_name = ensure_prefix(name, branch_type, [])

    if existing_branches is None:
        existing_branches = []

    # Check if exact name exists
    if base_name not in existing_branches:
        return None

    # Try appending date suffix
    from datetime import datetime
    date_suffix = datetime.now().strftime("%Y%m%d")
    alt_name = f"{base_name}-{date_suffix}"

    if alt_name not in existing_branches:
        return alt_name

    # Try with timestamp
    import time
    time_suffix = int(time.time())
    alt_name = f"{base_name}-{time_suffix}"

    if alt_name not in existing_branches:
        return alt_name

    # Return the original with a note that it exists
    return None


def validate_branch_type(branch_name: str) -> dict:
    """
    Analyze a branch name and detect its type from naming patterns.
    Returns dict with detected_type, confidence, and reasoning.
    """
    lower_name = branch_name.lower()

    # Check reserved prefixes first
    if lower_name.startswith("feature-"):
        return {
            "detected_type": "feature",
            "confidence": "high",
            "reasoning": "Matches feature- prefix pattern"
        }
    if lower_name.startswith("release-"):
        return {
            "detected_type": "release",
            "confidence": "high",
            "reasoning": "Matches release- prefix pattern"
        }
    if lower_name.startswith("fix-"):
        return {
            "detected_type": "fix",
            "confidence": "high",
            "reasoning": "Matches fix- prefix pattern"
        }

    # Check dev pattern
    if lower_name.startswith("dev-"):
        return {
            "detected_type": "dev",
            "confidence": "medium",
            "reasoning": "Matches dev- prefix pattern (non-reserved but conventional)"
        }

    # Check work pattern
    if lower_name.startswith("work-"):
        return {
            "detected_type": "work",
            "confidence": "medium",
            "reasoning": "Matches work- prefix pattern (custom branch)"
        }

    return {
        "detected_type": "unknown",
        "confidence": "low",
        "reasoning": "No conventional prefix detected; treating as custom branch"
    }


def extract_date_identifier(branch_name: str) -> str | None:
    """
    Extract date or version identifier from branch name.
    E.g., "feature-payment-20260326" -> "20260326"
    """
    match = DATE_PATTERN_RE.search(branch_name)
    return match.group(0) if match else None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Branch naming helper for opc-branch-management skill",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --name "NEWS-1234-user-auth" --type feature
  %(prog)s --name "hotfix-patch" --type fix
  %(prog)s --name "my-work-branch" --type custom
  %(prog)s --validate "feature-NEWS-1234"
  %(prog)s --suggest "payment" --type feature --existing "origin/feature-payment"
        """
    )
    parser.add_argument("--name", help="Raw branch name")
    parser.add_argument(
        "--type",
        choices=["feature", "release", "fix", "custom"],
        default="custom",
        help="Branch type (controls reserved prefix enforcement)"
    )
    parser.add_argument(
        "--validate",
        help="Just validate a branch name without type enforcement"
    )
    parser.add_argument(
        "--suggest",
        help="Suggest an alternative branch name if there's a conflict"
    )
    parser.add_argument(
        "--existing",
        action="append",
        default=[],
        help="Existing branch names to check against (can be specified multiple times)"
    )
    args = parser.parse_args(argv)

    # Suggest mode
    if args.suggest:
        name = args.suggest
        sanitized = normalize(name)
        if not sanitized:
            print(json.dumps({"error": "Empty name after normalization"}))
            return 1
        final_name = ensure_prefix(sanitized, args.type, [])
        alternative = suggest_alternative(final_name, args.type, args.existing)
        output = {
            "input": name,
            "sanitized": sanitized,
            "proposed_name": final_name,
            "type": args.type,
            "alternative_suggested": alternative,
        }
        if alternative:
            output["notes"] = [f"Branch '{final_name}' exists, suggested alternative: {alternative}"]
        print(json.dumps(output, ensure_ascii=False, indent=2))
        return 0

    # Validation mode
    if args.validate:
        name = args.validate
        sanitized = normalize(name)
        is_valid = is_valid_branch_name(sanitized)
        type_info = validate_branch_type(sanitized)
        date_id = extract_date_identifier(sanitized)

        output = {
            "input": name,
            "sanitized": sanitized,
            "is_valid": is_valid,
            "is_empty": not bool(sanitized),
            "type_analysis": type_info,
        }

        if date_id:
            output["date_identifier"] = date_id

        if not is_valid:
            output["error"] = "Invalid git branch name"
            output["valid_chars"] = "Letters: A-Za-z, Digits: 0-9, Special: . _ -"
            output["invalid_patterns"] = [
                "Cannot start with dot",
                "Cannot end with .lock",
                "Cannot contain '..', '.git', whitespace, or null chars"
            ]

        print(json.dumps(output, ensure_ascii=False, indent=2))
        return 0 if is_valid else 1

    # Naming mode
    if not args.name:
        print(json.dumps({"error": "Either --name or --validate or --suggest is required"}))
        return 1

    notes: list[str] = []
    sanitized = normalize(args.name)

    if not sanitized:
        print(json.dumps({
            "original": args.name,
            "error": "Empty branch name after normalization"
        }, ensure_ascii=False))
        return 1

    is_valid = is_valid_branch_name(sanitized)
    if not is_valid:
        print(json.dumps({
            "original": args.name,
            "sanitized": sanitized,
            "is_valid": False,
            "error": "Resulting name is not a valid git branch name"
        }, ensure_ascii=False))
        return 1

    if sanitized != args.name.strip():
        notes.append("Name was sanitized to remove unsupported characters or duplicate separators")

    final_name = ensure_prefix(sanitized, args.type, notes)
    type_info = validate_branch_type(final_name)
    date_id = extract_date_identifier(final_name)

    # Check for conflicts with existing branches
    alternative = None
    if args.existing:
        alternative = suggest_alternative(final_name, args.type, args.existing)
        if alternative:
            notes.append(f"Branch '{final_name}' exists in remote, suggested alternative: {alternative}")

    output = {
        "original": args.name,
        "sanitized": sanitized,
        "type": args.type,
        "final_name": final_name,
        "is_valid": True,
        "notes": notes,
        "type_analysis": type_info,
        "rules": {
            "allowed_chars": "Letters (A-Za-z), Digits (0-9), Period (.), Underscore (_), Hyphen (-)",
            "reserved_prefixes": list(RESERVED_PREFIXES),
            "reserved_types": list(RESERVED_TYPES),
            "custom_forbid_reserved_prefix": True,
        },
    }

    if date_id:
        output["date_identifier"] = date_id

    if alternative:
        output["alternative_suggested"] = alternative

    print(json.dumps(output, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
