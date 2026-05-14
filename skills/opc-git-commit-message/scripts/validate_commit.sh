#!/bin/bash
# Git Commit Message Validator
# Validates commit messages against company standard: <task_id> <type> <subject>
# Usage: ./validate_commit.sh "<commit_message>"

set -e

COMMIT_MSG="$1"

if [ -z "$COMMIT_MSG" ]; then
    echo "❌ No commit message provided"
    exit 1
fi

# Pattern: <task_id> <type> <subject>
# task_id: ALLCAPS-数字 (如 NEWS-12345, BUG-888)
# type: feat|fix|perf|refactor|revert|style|docs|test|ci|build|chore|skip
# subject: 任意字符，30字符以内

PATTERN="^[A-Z][A-Z0-9]+-[0-9]+ (feat|fix|perf|refactor|revert|style|docs|test|ci|build|chore|skip) .{1,30}$"

if [[ ! "$COMMIT_MSG" =~ $PATTERN ]]; then
    echo "❌ Invalid format"
    echo "Expected: <task_id> <type> <subject>"
    echo "Example: NEWS-12345 feat Add user login"
    echo ""
    echo "Rules:"
    echo "  - task_id: Must be real Jira ticket (e.g., NEWS-12345), cannot be NA or placeholder"
    echo "  - type: Must be one of: feat, fix, perf, refactor, revert, style, docs, test, ci, build, chore, skip"
    echo "  - subject: Within 30 characters, imperative mood, no trailing punctuation"
    exit 1
fi

# Extract and validate subject length
TASK_ID=$(echo "$COMMIT_MSG" | cut -d' ' -f1)
TYPE=$(echo "$COMMIT_MSG" | cut -d' ' -f2)
SUBJECT=$(echo "$COMMIT_MSG" | cut -d' ' -f3-)

# Check for prohibited placeholders
if [[ "$TASK_ID" =~ ^(NA|NONE|TEMP|TASK)$ ]]; then
    echo "❌ Invalid task ID: $TASK_ID"
    echo "Must use real Jira ticket, not placeholder"
    exit 1
fi

# Check subject length
if [ ${#SUBJECT} -gt 30 ]; then
    echo "❌ Subject exceeds 30 characters (${#SUBJECT})"
    exit 1
fi

# Check for trailing punctuation
if [[ "$SUBJECT" =~ [.,!?:]$ ]]; then
    echo "❌ Subject should not end with punctuation"
    exit 1
fi

# Check for past tense (common mistake)
if [[ "$SUBJECT" =~ ^(Added|Fixed|Changed|Updated) ]]; then
    echo "⚠️  Warning: Subject uses past tense, consider imperative mood"
    echo "   e.g., 'Add' instead of 'Added'"
fi

echo "✅ Commit message is valid"
echo "   Task ID: $TASK_ID"
echo "   Type: $TYPE"
echo "   Subject: $SUBJECT"
exit 0
