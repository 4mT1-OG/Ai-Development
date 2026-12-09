#!/usr/bin/env python3
# Fix duplicate YAML keys in task cards - keep first occurrence of each key
import re
from pathlib import Path

task_dir = Path('/home/amti/AiResearch/TaskNotes/Tasks')

def fix_frontmatter(content):
    """Keep only first frontmatter block, remove duplicate keys within it."""
    lines = content.split('\n')
    
    # Find first and last frontmatter delimiters
    delimiters = [i for i, l in enumerate(lines) if l.strip() == '---']
    
    if len(delimiters) < 2:
        return content  # No proper frontmatter
    
    # Extract first frontmatter block (lines between delimiters[0] and delimiters[1])
    fm_lines = lines[delimiters[0]+1:delimiters[1]]
    
    # Body content is everything after the last delimiter
    body_lines = lines[delimiters[-1]+1:]
    
    # Deduplicate keys in frontmatter - keep first occurrence
    seen_keys = set()
    deduped_fm = []
    for line in fm_lines:
        stripped = line.strip()
        # Check if this line starts a new top-level key (key: value)
        if re.match(r'^[a-zA-Z_][\w-]*:', stripped) and not line.startswith(' ') and not line.startswith('\t'):
            key = stripped.split(':')[0]
            if key in seen_keys:
                continue  # Skip duplicate
            seen_keys.add(key)
        deduped_fm.append(line)
    
    # Reconstruct: --- \n deduped_fm \n --- \n body
    result = ['---'] + deduped_fm + ['---'] + body_lines
    return '\n'.join(result)

fixed = 0
total = 0
for f in sorted(task_dir.glob('*.md')):
    total += 1
    content = f.read_text()
    new_content = fix_frontmatter(content)
    if new_content != content:
        f.write_text(new_content)
        fixed += 1
        print(f"Fixed: {f.name}")
    else:
        print(f"OK: {f.name}")

print(f"\nFixed {fixed} of {total} task cards")
