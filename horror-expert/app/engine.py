"""Thin wrapper over CLIPS: no domain knowledge here, only the GUI<->CLIPS protocol."""
from pathlib import Path
import clips

ROOT = Path(__file__).resolve().parent.parent
KB_FILE = ROOT / "knowledge" / "horror.clp"


class Engine:
    def __init__(self, kb_file=KB_FILE):
        self.env = clips.Environment()
        self.env.load(str(kb_file))
        self.reset()

    def reset(self):
        self.env.reset()
        self.env.run()

    def _facts(self, template):
        return [f for f in self.env.facts() if f.template.name == template]

    def current_question(self):
        """Returns {'id','type','options'} (all symbols as str) or None."""
        for f in self._facts("question"):
            return {"id": str(f["id"]), "type": str(f["type"]),
                    "options": [str(o) for o in f["options"]]}
        return None

    def recommendations(self):
        return [str(f["movie"]) for f in self._facts("recommendation")]

    def answer(self, question_id, values):
        for v in values:  # several values = multiple-choice answer
            self.env.assert_string(f"(answer {question_id} {v})")
        self.env.run()
