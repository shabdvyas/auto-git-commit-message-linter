"""Lint commit messages (Conventional Commits style)."""
import re
from collections import Counter

TYPES={"feat","fix","docs","style","refactor","test","chore","perf","ci","build"}
HEADER=re.compile(r"^(?P<type>[a-z]+)(?:\((?P<scope>[a-z0-9_-]+)\))?(?P<bang>!)?: (?P<subject>.+)$")
BAD_START=("fixed","added","changed","updated","wip","stuff","misc")

def lint(msg):
    lines=msg.strip().splitlines(); header=lines[0] if lines else ""
    issues=[]; score=100
    m=HEADER.match(header)
    if not m:
        issues.append("header not in type(scope): subject form"); score-=40
        subject=header
    else:
        if m.group("type") not in TYPES:
            issues.append(f"unknown type '{m.group('type')}'"); score-=20
        subject=m.group("subject")
        if subject[:1].isupper(): issues.append("subject should start lowercase"); score-=5
        if subject.endswith("."): issues.append("subject should not end with period"); score-=5
    if len(header)>72: issues.append(f"header {len(header)} chars > 72"); score-=15
    if len(subject)<10: issues.append("subject too vague/short"); score-=15
    if subject.lower().startswith(BAD_START): issues.append("use imperative mood (add/fix, not added/fixed)"); score-=10
    if len(lines)>1 and lines[1].strip()!="":
        issues.append("blank line required after header"); score-=10
    for ln in lines[2:]:
        if len(ln)>100: issues.append("body line over 100 chars"); score-=5; break
    return max(0,score),issues

def suggest(msg):
    first=msg.strip().splitlines()[0]
    if HEADER.match(first): return first.rstrip(".")
    low=first.lower().rstrip(".")
    for past,imp in [("fixed","fix"),("added","add"),("changed","change"),("updated","update")]:
        if low.startswith(past): low=imp+low[len(past):]
    kind="fix" if "bug" in low or "fix" in low else "feat" if "add" in low else "chore"
    return f"{kind}: {low}"

def demo_commits():
    return ["feat(auth): add login with OTP verification",
    "Fixed bug.","update stuff",
    "fix(api): handle empty response from payment gateway\n\nReturn 502 with retry hint instead of crashing.\nRefs: #42",
    "FEAT: Added New Dashboard Page For Users And Admins With Charts And Tables And More",
    "docs: explain local setup steps",
    "random commit message here",
    "perf(search): cache frequent queries for 60 seconds"]

def main():
    print("=== Auto Git Commit Message Linter ===")
    commits=demo_commits(); scores=[]; types=Counter()
    for c in commits:
        score,issues=lint(c); scores.append(score)
        m=HEADER.match(c.splitlines()[0])
        types[m.group("type") if m else "invalid"]+=1
        print(f"\n[{score:3}/100] {c.splitlines()[0]}")
        for i in issues: print("   -",i)
        if issues: print("   suggestion:",suggest(c))
    print("\nTypes:",dict(types))
    print("Average score:",round(sum(scores)/len(scores),1))
    print("Passing (>=80):",sum(1 for s in scores if s>=80),"/",len(scores))
def weekly_summary(commits):
    scores=[lint(c)[0] for c in commits]
    grades={"A":0,"B":0,"C":0,"F":0}
    for s in scores:
        grades["A" if s>=90 else "B" if s>=75 else "C" if s>=50 else "F"]+=1
    return grades

def common_issues(commits):
    counts=Counter()
    for c in commits:
        for issue in lint(c)[1]: counts[issue]+=1
    return counts.most_common()

def extra_report():
    commits=demo_commits()
    print("\n--- Extra: weekly quality ---")
    print("Grades:",weekly_summary(commits))
    print("Most common issues:",common_issues(commits))
    print("Tip: add this linter as a commit-msg Git hook.")


def worked_example():
    """One extra worked example plus design takeaways."""
    print("\n--- Worked example ---")
    try:
        result = lint('feat: add export button')
    except Exception as exc:  # demo safety net
        result = f"example unavailable: {exc}"
    print(" result:", result)
    takeaways = [
        "Imperative mood reads as a command",
        "72-char headers display cleanly everywhere",
        "Scope shows which module changed",
    ]
    for i, note in enumerate(takeaways, 1):
        print(f" takeaway {i}: {note}")
    print("Extension idea: swap the seeded demo data for real input")
    print("while keeping the same core functions unchanged.")

if __name__=="__main__":
    main()
    extra_report()
    worked_example()
