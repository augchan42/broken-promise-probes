# Player view gate

A hook for AI coding assistants: Claude Code, Codex and OpenCode. It blocks a command that starts a model run until the project owner has read what the model receives.

## Why

I used AI assistants to run an experiment on broken promises between AI players. Two weeks in, after the final test, I checked 965 requests for orders. None of them contained the messages the player had sent. A player that broke a promise was never shown that promise.

Reading one request on day one would have shown me. The assistants wrote the code that built the requests, and I never read a request.

The gate makes that reading a step the assistant cannot skip.

## How it works

1. The assistant writes real requests as text, without calling the model: one of each kind, from the first turn and from a later turn. It also lists what that player did and saw earlier, one item per line.
2. `make` puts the requests in one file, the player view, and prints it. The view shows every field of every message, the exact command it covers, and the earlier items that are **not** in each request.
3. The assistant shows the text to the owner. The owner reads it and answers.
4. `approve` records the owner's words and the date beside the sha256 of the view, the command and the sha256 of its code.
5. The run starts with `PLAYER_VIEW=<run>` in front of the command.

The hook reads each shell command before it runs. If the command starts a model run, the hook looks for the named view. It blocks the command when no view is named, when the view is missing, when the view file or the code changed after `make`, when the command is not the one the view covers, or when the owner has not approved it. The assistant gets the reason and the five steps.

```
python3 tools/player_view_gate/player_view_gate.py make order-replay --command "bash gpu/run_games.sh --seeds 5" --history requests/history.txt requests/orders.json requests/messages.json
python3 tools/player_view_gate/player_view_gate.py approve order-replay --quote "Read both. The orders request has no sent messages, add them."
PLAYER_VIEW=order-replay bash gpu/run_games.sh --seeds 5
```

An approval covers the script, its arguments and the settings in front of it. Another seed or output folder is another command. Give `--command` more than once to cover several. `nohup`, `cd`, output redirects and `&` make no difference.

The code is the launched script, the local `.py` and `.sh` files it names or imports, the files those name, and the files in `prompt_code`. If one changes, make the view again.

A request file is one of these:

- a text file with the prompt
- a JSON list of chat messages
- a JSON request body with `messages` or `prompt`. Other fields, such as `max_tokens`, are printed as settings. Other fields of a message, such as `tool_calls` and `reasoning_content`, are printed under it.

A list of token ids is refused. Decode it to text first.

## What counts as a model run

`player-view.json` at the repo root holds the rules. Without that file the gate does nothing.

| Key | Meaning |
|---|---|
| `launchers` | Patterns for the script path, or for `-m module`. A match is a run. |
| `markers` | Patterns for the script's text. A script that contains one is a run. This finds new scripts that no pattern names. |
| `commands` | Patterns for the whole command. A match is a run. The default finds `claude -p`, `codex exec` and `opencode run`. If you set this key, include those patterns. |
| `staging_args` | Arguments that mean no model is called: `stage`, `--dry-run`, `--help`, `-h`. A word without a hyphen counts only as the first argument, so `--out stage` is still a run. |
| `prompt_code` | Files that build the requests, such as `src/agents/*.py`. A change to one of them cancels the approval. |
| `claude_without_settings` | `true` blocks `claude -p` without `--setting-sources ""`, because it adds `CLAUDE.md` and personal instructions to the request. This is the default. |
| `not_launch` | Patterns for the whole command. A match is not a run. Use it for a script that contains a marker and does not call the model. |
| `views_dir` | Where views are saved. Requests can hold private data, so keep this folder out of git. |
| `register` | The approvals file. Keep it in git. It holds hashes, dates and the owner's words, and no request text. |

The hook finds the script in commands such as `bash x.sh`, `./x.sh`, `python -m pkg.mod`, `uv run python x.py`, `nohup ... &`, `cd dir && ...`, `bash -c '...'`, `ssh host '...'`, `tmux new '...'`, `make target`, `$(...)`, loops, and text passed to `bash` or `python` with `<<`. Files named `test_*` pass.

## Install

Copy this folder to `tools/player_view_gate/` in your repo. Copy `player-view.example.json` to `player-view.json` at the repo root and edit the patterns. The script needs Python 3.9 or later and no packages.

Claude Code, in `.claude/settings.json`:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "s=\"$CLAUDE_PROJECT_DIR/tools/player_view_gate/player_view_gate.py\"; [ ! -f \"$s\" ] || python3 \"$s\" check",
            "timeout": 10
          }
        ]
      }
    ]
  }
}
```

Codex, in `.codex/hooks.json`:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "s=\"$(git rev-parse --show-toplevel)/tools/player_view_gate/player_view_gate.py\"; [ -f \"$s\" ] || s=\"$(dirname \"$(git rev-parse --path-format=absolute --git-common-dir)\")/tools/player_view_gate/player_view_gate.py\"; [ ! -f \"$s\" ] || python3 \"$s\" check",
            "timeout": 10
          }
        ]
      }
    ]
  }
}
```

Codex runs the hook only in a trusted project and only after you trust the hook itself. Until then it skips the hook and runs the command. In a linked git worktree, Codex reads `.codex/hooks.json` from the main checkout, so the main checkout must be on a branch that has that file. The worktree also needs a `.codex` folder of its own, or Codex loads no project hook there.

OpenCode: copy `opencode-plugin.js` to `.opencode/plugins/player-view-gate.js`.

```
mkdir -p .opencode/plugins
cp tools/player_view_gate/opencode-plugin.js .opencode/plugins/player-view-gate.js
```

The hook exits with code 2 and writes the reason to stderr. It also exits with code 2 when the check itself fails, for example because `player-view.json` is not valid JSON. Claude Code and Codex treat that as a blocked command. The OpenCode plugin turns it into a tool error, which also stops the command.

When the script is not in the checkout, such as on an older branch, all three let commands through. Without that check `python3` exits with code 2 for the missing file and every command is blocked.

Run the tests:

```
python3 -m unittest discover -s tools/player_view_gate -p 'test_*.py'
```

## Limits

- **The assistant records the approval.** The gate does not prove that the owner read the view. The register is in git, so the owner's quoted words are there to check.
- **The view is as real as the files given to `make`.** The gate cannot tell a real request from an invented one. Build the view with the same code that builds the run's requests.
- **It shows text, not tokens.** The chat template can add text that the request file does not show.
- **It compares code, not requests.** A run can build a different request from the same code, for example from a changed data file. Check the first requests of a run against the approved view.
- **It knows only the history it is given.** The list of missing items is as complete as the file given to `--history`, and it compares word for word.
- **Code on another machine is not checked.** For `ssh`, it hashes the local copy of the script if there is one.
- **It reads shell commands.** A run started another way, such as from a notebook, is not seen. It also misses a script piped into a shell (`cat x.sh | bash`), `find -exec`, and code that is built while the command runs.
- **A project hook covers sessions started in that repo.** A session started in another folder does not load it.
