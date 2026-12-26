"""Seeded synthetic data: candidates, jobs and application outcomes.

Run:  python -m matcher.data_gen --seed 42
Uses only the Python standard library. All data is fake.
"""

import argparse
import json
import random
from datetime import datetime, timedelta
from pathlib import Path

# Fixed dates. Never use datetime.now(): it changes on every run.
START = datetime(2026, 1, 1)
END = datetime(2026, 6, 30, 23, 59, 59)

# Real skill name -> the messy ways people write it.
SKILLS = {
    "Python": ["Python", "python", "python ", "PYTHON", "Python3"],
    "Node.js": ["Node.js", "NodeJS", "nodejs", "Node"],
    "JavaScript": ["JavaScript", "javascript", "JS"],
    "React": ["React", "ReactJS", "react.js"],
    "SQL": ["SQL", "sql", " SQL"],
    "PostgreSQL": ["PostgreSQL", "Postgres", "postgres"],
    "Docker": ["Docker", "docker"],
    "Kubernetes": ["Kubernetes", "K8s", "kubernetes"],
    "AWS": ["AWS", "aws", "Amazon Web Services"],
    "Machine Learning": ["Machine Learning", "ML", "machine learning"],
    "FastAPI": ["FastAPI", "fastapi", "Fast API"],
    "Java": ["Java", "java"],
    "C++": ["C++", "cpp"],
    "Git": ["Git", "git", "GIT"],
    "Excel": ["Excel", "MS Excel", "excel "],
}

ROLES = {
    "Backend Developer": ["Python", "Node.js", "SQL", "PostgreSQL", "FastAPI", "Docker", "Git", "Java"],
    "Frontend Developer": ["JavaScript", "React", "Node.js", "Git"],
    "Data Analyst": ["SQL", "Excel", "Python", "PostgreSQL"],
    "ML Engineer": ["Python", "Machine Learning", "Docker", "AWS", "SQL", "Git"],
    "DevOps Engineer": ["Docker", "Kubernetes", "AWS", "Git", "Python"],
    "Software Engineer": ["Java", "C++", "Python", "Git", "SQL"],
}

CITIES = ["Karachi", "Lahore", "Islamabad", "Dubai", "London", "Berlin", "Toronto"]


def _timestamp(rng, low, high):
    """Random time between low and high (both included)."""
    seconds = int((high - low).total_seconds())
    return low + timedelta(seconds=rng.randint(0, seconds))


def _messy(rng, skill):
    return rng.choice(SKILLS[skill])


def generate_candidates(rng, n=300):
    """Return (public rows, hidden true skills per candidate)."""
    rows, truth = [], {}
    for i in range(1, n + 1):
        cid = f"C{i:04d}"
        role = rng.choice(list(ROLES))
        fresh = rng.random() < 0.2
        years = 0 if fresh else rng.randint(1, 15)
        count = rng.randint(0, 2) if fresh else rng.randint(2, len(ROLES[role]))
        skills = rng.sample(ROLES[role], count)
        if not fresh and rng.random() < 0.3:
            extra = rng.choice(list(SKILLS))
            if extra not in skills:
                skills.append(extra)
        raw = [_messy(rng, s) for s in skills]

        if fresh:
            text = f"Fresh graduate looking for a {role} role."
        else:
            text = f"{role} with {years} years of experience."
        if raw:
            text += " Skills: " + ", ".join(raw) + "."

        rows.append({
            "candidate_id": cid,
            "city": rng.choice(CITIES),
            "years_exp": years,
            "raw_skills": raw,
            "resume_text": text,
        })
        truth[cid] = set(skills)
    return rows, truth


def generate_jobs(rng, n=60):
    rows, truth = [], {}
    for i in range(1, n + 1):
        jid = f"J{i:03d}"
        title = rng.choice(list(ROLES))
        picked = rng.sample(ROLES[title], 4)
        required, preferred = picked[:3], picked[3:]
        # First job opens on day one; the rest within the first five months.
        created = START if i == 1 else _timestamp(rng, START, datetime(2026, 5, 31))
        rows.append({
            "job_id": jid,
            "title": title,
            "required_skills": [_messy(rng, s) for s in required],
            "preferred_skills": [_messy(rng, s) for s in preferred],
            "created_at": created.isoformat(),
        })
        truth[jid] = (set(required), set(preferred), created)
    return rows, truth


def generate_outcomes(rng, cand_truth, job_truth, n=1200):
    cand_ids, job_ids = list(cand_truth), list(job_truth)
    seen, rows = set(), []
    while len(rows) < n:
        cid, jid = rng.choice(cand_ids), rng.choice(job_ids)
        if (cid, jid) in seen:  # one application per candidate per job
            continue
        seen.add((cid, jid))

        required, preferred, created = job_truth[jid]
        skills = cand_truth[cid]
        # Better skill match means a higher chance of being shortlisted.
        chance = (0.05
                  + 0.65 * len(skills & required) / len(required)
                  + 0.20 * len(skills & preferred) / len(preferred))
        rows.append({
            "candidate_id": cid,
            "job_id": jid,
            "applied_at": _timestamp(rng, created, END).isoformat(),
            "shortlisted": int(rng.random() < chance),
        })
    rows.sort(key=lambda r: (r["applied_at"], r["candidate_id"], r["job_id"]))
    return rows


def write_jsonl(path, rows):
    # newline="\n" keeps the bytes the same on Windows, Mac and Linux.
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            f.write(json.dumps(row) + "\n")


def generate(seed=42, out_dir="data/synthetic"):
    rng = random.Random(seed)  # private generator, not shared with other code
    candidates, cand_truth = generate_candidates(rng)
    jobs, job_truth = generate_jobs(rng)
    outcomes = generate_outcomes(rng, cand_truth, job_truth)

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    data = {"candidates": candidates, "jobs": jobs, "outcomes": outcomes}
    for name, rows in data.items():
        write_jsonl(out / f"{name}.jsonl", rows)
    return data


def main():
    parser = argparse.ArgumentParser(description="Generate synthetic data")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", default="data/synthetic")
    args = parser.parse_args()
    data = generate(args.seed, args.out)
    for name, rows in data.items():
        print(f"{name}: {len(rows)} rows -> {args.out}/{name}.jsonl")


if __name__ == "__main__":
    main()
