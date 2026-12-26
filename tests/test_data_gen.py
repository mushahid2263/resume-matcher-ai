import os
import subprocess
import sys

from matcher.data_gen import END, START, generate

FILES = ["candidates.jsonl", "jobs.jsonl", "outcomes.jsonl"]


def read_all(folder):
    return [(folder / name).read_bytes() for name in FILES]


def test_same_seed_gives_identical_bytes(tmp_path):
    # Two separate Python processes, like two real runs.
    for run, hash_seed in (("a", "1"), ("b", "2")):
        subprocess.run(
            [sys.executable, "-m", "matcher.data_gen", "--seed", "42",
             "--out", str(tmp_path / run)],
            check=True,
            env={**os.environ, "PYTHONHASHSEED": hash_seed},
        )
    assert read_all(tmp_path / "a") == read_all(tmp_path / "b")


def test_different_seed_gives_different_data(tmp_path):
    generate(42, tmp_path / "a")
    generate(7, tmp_path / "b")
    assert read_all(tmp_path / "a") != read_all(tmp_path / "b")


def test_counts_and_links(tmp_path):
    data = generate(42, tmp_path)
    assert len(data["candidates"]) == 300
    assert len(data["jobs"]) == 60
    assert len(data["outcomes"]) == 1200

    candidates = {c["candidate_id"] for c in data["candidates"]}
    jobs = {j["job_id"]: j for j in data["jobs"]}
    assert len(candidates) == 300 and len(jobs) == 60

    pairs = set()
    for o in data["outcomes"]:
        assert o["candidate_id"] in candidates
        assert o["shortlisted"] in (0, 1)
        assert jobs[o["job_id"]]["created_at"] <= o["applied_at"]
        assert START.isoformat() <= o["applied_at"] <= END.isoformat()
        pairs.add((o["candidate_id"], o["job_id"]))
    assert len(pairs) == 1200


def test_data_is_messy(tmp_path):
    data = generate(42, tmp_path)
    skills = {s for c in data["candidates"] for s in c["raw_skills"]}
    assert {"Python", "python ", "Node.js", "NodeJS"} <= skills
    assert any(c["years_exp"] == 0 for c in data["candidates"])
    assert any(not c["raw_skills"] for c in data["candidates"])
