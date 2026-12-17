"""Walks every dialog path and checks the KB and the text resources agree."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.engine import Engine

texts = json.loads((ROOT / "resources" / "texts.en.json").read_text(encoding="utf-8"))
eng = Engine()
leaves, seen_q = [], {}

def walk(path):
    eng.reset()
    for q, v in path:
        eng.answer(q, [v])
    q = eng.current_question()
    if q is None:
        leaves.append((path, eng.recommendations()))
        return
    seen_q[q["id"]] = q["options"]
    for o in q["options"]:
        walk(path + [(q["id"], o)])

walk([])
movies = [m for _, r in leaves for m in r]
assert all(len(r) == 1 for _, r in leaves), "every path must end with exactly one movie"
assert len(set(movies)) == len(movies) == 36, (len(set(movies)), len(movies))
for qid, opts in seen_q.items():
    assert qid in texts["questions"], f"no text for question {qid}"
    for o in opts:
        assert o in texts["questions"][qid]["options"], f"no label for {qid}/{o}"
for m in movies:
    assert m in texts["movies"], f"no title for {m}"
print(f"OK: {len(seen_q)} questions, {len(leaves)} paths, {len(set(movies))} distinct movies")
