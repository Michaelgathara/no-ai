# No AI
---

- Projects done without the help of AI in any way shape or form, just old-fashioned googling, stack overflow and blog reading. 
- This is more so just to keep up with some skills, not to bash on AI as a tool. I still use and love how much more productive I am with AI, but I think it's important to keep up with coding skills so that I can understand the code that AI writes for me. 

## Table of contents

- [Terminal Worlde](#terminal-wordle)


## Terminal Worlde

<div align="center">
  <img src="readme_images/terminal_wordle.png" alt="Terminal Wordle">
</div>

- **Location**: `wordle/`
- **Requires**: Python 3.10+
- **Run**: from the repo root

```bash
python -m wordle.cli
```

- **Common options**:
  - `--length, -l` word length (default 5)
  - `--attempts, -a` max attempts (default 6)
  - `--hard, -H` enable hard mode
  - `--daily` use deterministic daily answer
  - `--seed SEED` deterministic seeded answer
  - `--no-color` disable ANSI colors
  - `--color-blind` alt palette
  - `--answers-file PATH` default `wordle/data/valid-answers.txt`
  - `--words-file PATH` default `wordle/data/valid-words.txt`

- **Examples**:

```bash
python -m wordle.cli --daily
python -m wordle.cli --seed 1234
python -m wordle.cli -l 6 -a 7 -H --color-blind
```

- **Quit**: type `:q`, `:quit`, or `:exit` at the prompt.
- **Word lists**: `wordle/data/valid-answers.txt` (answers) and `wordle/data/valid-words.txt` (allowed guesses).
