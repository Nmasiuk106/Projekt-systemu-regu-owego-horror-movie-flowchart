# Which Horror Movie should you be watching? — expert system (CLIPS + Python)

**Authors:** _<imię i nazwisko / names here>_

## Versions
- Python 3.12 (tkinter required; on Debian/Ubuntu: `apt install python3-tk`)
- clipspy 1.0.6 (CLIPS 6.4 bindings) — see `requirements.txt`

## Run
    pip install -r requirements.txt
    python main.py
    python tests/test_paths.py     # walks all dialog paths, checks KB <-> texts consistency

## Executable
    pip install pyinstaller
    pyinstaller --onefile --windowed --add-data "knowledge:knowledge" --add-data "resources:resources" main.py
(on Windows use `;` instead of `:` in `--add-data`). Build it on the target OS.

## Structure
- `knowledge/horror.clp` — the whole knowledge base: symbolic question ids, answer values, movie ids, rules.
- `resources/texts.en.json` — display texts only (questions, answer labels, movie titles, UI), keyed by the CLIPS symbols. Another language = another `texts.<lang>.json`.
- `app/engine.py` — GUI<->CLIPS protocol only. `app/gui.py` — Tkinter, no domain data.

## How the requirements are met
- **Modularity:** GUI / inference engine / knowledge base are separate; no domain data in Python; texts in JSON.
- **Few control facts:** only `question` (what to show now; GUI protocol). No phases, no `salience`.
- **Context in dialog:** every `ask-*` rule has already gathered `answer` facts in its conditions.
- **Consistent representation:** answers are symbols (`(answer fear living)`), same form in GUI, CLIPS and JSON.
- **Decisions only in conditions:** rule actions only `assert`/`retract`; no `if`/loops on domain data.
- **Solutions are rules:** each of the 36 movies is concluded by an `rec-*` rule; there are no precomputed movie facts.
- **Natural answers:** radio buttons for single choice, checkboxes for `multi` questions (supported by the protocol; this flowchart only needs single choice). No dropdowns.

