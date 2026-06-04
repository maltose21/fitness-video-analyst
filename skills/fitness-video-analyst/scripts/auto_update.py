#!/usr/bin/env python3
"""
Exercise Analyst Auto-Update Script
每周自动搜索最新运动科学论文，更新知识库
"""

import json
import os
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

# Knowledge base base path
KB_BASE = Path(__file__).parent.parent / "agents" / "exercise-analyst" / "knowledge"
PAPERS_DIR = KB_BASE / "papers"
ACTIONS_DIR = KB_BASE / "actions"
UPDATE_LOG = KB_BASE / "update_log.md"

# Search queries for weekly update
SEARCH_QUERIES = [
    "resistance training exercise analysis biomechanics 2025",
    "muscle activation EMG strength training latest research",
    "sport performance evaluation movement assessment framework",
    "injury prevention resistance training form analysis",
    "pull up lat pulldown biomechanics sports science",
    "squat deadlift movement pattern analysis 2025",
    "exercise form assessment sports medicine 2025",
]

def ensure_dirs():
    """Ensure knowledge directories exist"""
    PAPERS_DIR.mkdir(parents=True, exist_ok=True)
    ACTIONS_DIR.mkdir(parents=True, exist_ok=True)
    print(f"[+] Knowledge directories ready: {KB_BASE}")

def get_last_update_date():
    """Get the date of last update from log"""
    if not UPDATE_LOG.exists():
        return None
    content = UPDATE_LOG.read_text()
    match = re.search(r'(\d{4}-\d{2}-\d{2})', content)
    if match:
        return datetime.fromisoformat(match.group(1))
    return None

def search_papers(query):
    """
    Simulate paper search - in production, this would use PubMed API or arXiv
    Returns list of paper metadata dicts
    """
    # Placeholder - real implementation would call PubMed API:
    # from Bio import Entrez
    # Entrez.email = "your@email.com"
    # handle = Entrez.esearch(db="pubmed", term=query, retmax=10, datetype="pdat")
    # results = Entrez.read(handle)
    # ids = results['IdList']
    # ...
    print(f"[*] Searching: {query}")
    return []

def parse_paper(paper_id, content):
    """Parse paper content into structured summary"""
    return {
        "id": paper_id,
        "title": "",
        "authors": "",
        "journal": "",
        "year": datetime.now().year,
        "key_findings": [],
        "tags": [],
    }

def save_paper(paper):
    """Save paper to knowledge base"""
    filename = f"{paper['id']}.md"
    filepath = PAPERS_DIR / filename

    content = f"""# {paper.get('title', 'Untitled')}

## Metadata
- **Paper ID**: {paper['id']}
- **Journal**: {paper.get('journal', 'Unknown')}
- **Year**: {paper.get('year', 'Unknown')}
- **Tags**: {', '.join(paper.get('tags', []))}

## Key Findings
{"".join(f"- {f}\n" for f in paper.get('key_findings', []))}

## Notes
_Parsed at {datetime.now().isoformat()}_
"""
    filepath.write_text(content)
    print(f"[+] Saved paper: {filename}")

def update_log(action, details):
    """Append to update log"""
    log_entry = f"\n## {datetime.now().date().isoformat()} - {action}\n{details}\n"
    if UPDATE_LOG.exists():
        UPDATE_LOG.write_text(UPDATE_LOG.read_text() + log_entry)
    else:
        UPDATE_LOG.write_text(f"# Exercise Analyst Update Log\n{log_entry}")
    print(f"[*] Log updated: {action}")

def update_action_knowledge(action_name, new_findings):
    """Update existing action knowledge or create new entry"""
    filepath = ACTIONS_DIR / f"{action_name}.md"

    if filepath.exists():
        content = filepath.read_text()
        # Append new findings section
        content += f"\n## Updated {datetime.now().date().isoformat()}\n"
        content += "".join(f"- {f}\n" for f in new_findings)
        filepath.write_text(content)
    else:
        # Create new action entry
        content = f"# {action_name}\n\n"
        content += "## Key Findings\n" + "".join(f"- {f}\n" for f in new_findings)
        content += f"\n_Created {datetime.now().isoformat()}_"
        filepath.write_text(content)

    print(f"[+] Updated knowledge: {action_name}")

def run_weekly_update():
    """Main weekly update routine"""
    print(f"[*] Starting weekly update at {datetime.now().isoformat()}")
    ensure_dirs()

    # Check if we updated recently (skip if updated within 6 days)
    last_update = get_last_update_date()
    if last_update:
        days_since = (datetime.now() - last_update).days
        if days_since < 6:
            print(f"[=] Skipping update - last ran {days_since} days ago")
            return

    total_papers = 0
    for query in SEARCH_QUERIES:
        papers = search_papers(query)
        for paper in papers:
            save_paper(paper)
            total_papers += 1

    update_log(
        "Weekly Update",
        f"Searched {len(SEARCH_QUERIES)} queries, found {total_papers} papers"
    )
    print(f"[+] Weekly update complete: {total_papers} papers processed")

def add_action_finding(action, finding, source_paper=None):
    """Add a single finding to an action's knowledge (called after manual analysis)"""
    update_action_knowledge(action, [finding])
    if source_paper:
        update_log(
            "New Finding",
            f"Added to {action}: {finding}\nSource: {source_paper}"
        )

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--force":
        run_weekly_update()
    elif len(sys.argv) > 1 and sys.argv[1] == "--add":
        # add_action_finding.py action "finding text" "paper ref"
        if len(sys.argv) >= 4:
            add_action_finding(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None)
    else:
        run_weekly_update()
