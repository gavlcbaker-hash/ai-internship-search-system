"""Example input for build_packages_v4.py. Each package is one role: the resume track
(pm, analytics or ops) picks which resume variant to build, and the letter is written
for that posting. Real letters are written per posting and reviewed by hand before use."""
P = [
    dict(
        id="demo-1",
        company="Example Co",
        role="Product Management Intern",
        track="pm",
        greeting="Dear Example Co Product Team,",
        letter=[
            "Your interns own one scoped product problem: define it, size it, and ship a first version with a PM mentor.",
            "I'm an AI and Analytics student. I built an internship research system with Claude Code: agents find and verify postings, a dashboard ranks them, and a builder drafts materials I review.",
            "I founded a youth soccer tournament on Guam and run its budget, sponsors and logistics.",
            "Thank you for your time.",
        ],
        todo=["Example only."],
    ),
]
