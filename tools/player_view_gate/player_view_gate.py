#!/usr/bin/env python3
"""Player view gate: a model run does not start until the owner has read what the model receives.

  make <run> --command "..." <request file>...   write and print the player view for a run
  approve <run> --quote "..."    record the owner's answer after they have read the view
  check                          hook mode: read a tool call on stdin, exit 2 to block it

Settings are in player-view.json at the repo root. Without that file the gate does nothing.
See README.md beside this file.
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import shlex
import sys
from pathlib import Path

CONFIG = "player-view.json"
DEFAULTS = {
    "views_dir": ".player-views",
    "register": "player-view-approvals.json",
    "launchers": [],
    "markers": [],
    "commands": [r"^claude( .*)? (-p|--print)( |$)", r"^codex( .*)? exec( |$)", r"^opencode( .*)? run( |$)"],
    "staging_args": ["stage", "--dry-run", "--help", "-h"],
    "not_launch": [],
    "prompt_code": [],
    "claude_without_settings": True,
}
ABOUT = ("Which runs the owner has approved after reading what the model receives. `make` adds a run with the "
         "sha256 of its view, the commands it covers and the sha256 of their code. `approve` adds the owner's words "
         "and the date. A run starts only when all of these still match and the entry has an approval.")
RUN_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
NAMED = re.compile(r"\bPLAYER_VIEW=[\"']?([A-Za-z0-9._-]+)")
ASSIGN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
DURATION = re.compile(r"^\d+[smhd]?$")
SHELL = re.compile(r"^(ba|z|da|k)?sh$")
PYTHON = re.compile(r"^python[\d.]*$")
SHELL_INLINE = re.compile(r"^-[A-Za-z]*c$")
WRAPPERS = {"nohup", "time", "exec", "command", "env", "caffeinate", "nice", "stdbuf", "sudo", "setsid",
            "timeout", "uv", "run", "export", "do", "then", "else", "if", "elif", "while", "until", "{", "!"}
WRAPPER_VALUES = {"--with", "--with-requirements", "--project", "--directory", "--extra", "--group", "--env-file", "--python", "-u"}
CARRIERS = {"tmux", "screen", "eval", "xargs", "watch", "parallel"}
SSH_VALUE_FLAGS = set("bcDEeFIiJLlmOopQRSWw")
PUNCTUATION = ";|&()"
REDIRECT = re.compile(r"^\d*(>>?|<<?<?)(.*)$")
HEREDOC = re.compile(r"<<-?\s*[\"']?([A-Za-z_]\w*)[\"']?")
RUNS_ITS_INPUT = re.compile(r"(^|[\s/;|&(])((ba|z|da|k)?sh|ssh|python[\d.]*)(\s|$)")
INNER = re.compile(r"\$\((.*)\)|`([^`]*)`", re.DOTALL)
MENTIONED = re.compile(r"[\w./-]+\.(?:py|sh)\b")
MODULE = re.compile(r"(?:^\s*(?:from|import)|-m)\s+([A-Za-z_][\w.]*)(?:\s+import\s+\(?([\w, ]+))?", re.MULTILINE)


def find_root(start=None):
    start = Path(start or __file__).resolve()
    for folder in [start, *start.parents]:
        if (folder / CONFIG).is_file():
            return folder
    return None


def load_config(root):
    return {**DEFAULTS, **json.loads((root / CONFIG).read_text())}


def views_dir(root, cfg):
    folder = Path(os.path.expanduser(cfg["views_dir"]))
    return folder if folder.is_absolute() else root / folder


def read_register(root, cfg):
    path = root / cfg["register"]
    return json.loads(path.read_text()) if path.is_file() else {"about": ABOUT, "runs": {}}


def write_register(root, cfg, register):
    path = root / cfg["register"]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(register, indent=2, sort_keys=True, ensure_ascii=False) + "\n")


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ---------------------------------------------------------------- the view

def content_text(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(part["text"] if isinstance(part, dict) and set(part) <= {"type", "text"} and "text" in part
                         else part if isinstance(part, str) else json.dumps(part, ensure_ascii=False)
                         for part in content)
    return json.dumps(content, ensure_ascii=False)


def render(source):
    """One request file as the text the model receives."""
    raw = source.read_text()
    if source.suffix.lower() != ".json":
        return raw.rstrip("\n")
    data = json.loads(raw)
    lines = []
    key = next((k for k, kind in (("messages", list), ("prompt", str))
                if isinstance(data, dict) and isinstance(data.get(k), kind)), None)
    if key:
        settings = {k: v for k, v in data.items() if k != key}
        if settings:
            lines.append("[settings] " + json.dumps(settings, ensure_ascii=False, sort_keys=True))
        data = data[key]
    if isinstance(data, str):
        return "\n".join(lines + [data.rstrip("\n")])
    if isinstance(data, list) and data and all(isinstance(m, dict) and "role" in m for m in data):
        for message in data:
            text = content_text(message.get("content", ""))
            lines += [f"--- {message['role']} ({len(text):,} characters) ---", text.rstrip("\n")]
            lines += [f"[{key}] {content_text(value)}" for key, value in message.items()
                      if key not in ("role", "content")]
        return "\n".join(lines)
    if isinstance(data, list) and data and all(isinstance(x, int) for x in data):
        raise SystemExit(f"{source}: this is a list of token ids. Decode it to text with the run's tokenizer first.")
    raise SystemExit(f"{source}: give one request per file: text, a list of chat messages, "
                     "or a request body with `messages` or `prompt`.")


def squash(text):
    return " ".join(text.split())


def history_lines(history, requests):
    """What the player did and saw before, and which requests leave it out."""
    if not history:
        return ["No list of what the player did and saw earlier was given (--history). Ask for it before you approve "
                "a request that comes after the first turn.", ""]
    facts = [line.strip() for path in history for line in path.read_text().splitlines() if line.strip()]
    lines = []
    for number, text in enumerate(requests, 1):
        absent = [fact for fact in facts if squash(fact) not in squash(text)]
        lines += [f"NOT in request {number}: {len(absent)} of {len(facts)}", *(f"  - {fact}" for fact in absent)]
    return lines + [""]


def make(root, cfg, run, sources, commands=(), history=()):
    if not RUN_NAME.match(run):
        raise SystemExit(f"Run name {run!r}: use letters, digits, dot, hyphen and underscore.")
    found = [item for command in commands for item in launches(command, root, cfg)]
    if not found:
        raise SystemExit("--command must be the exact command that starts the run. "
                         f"The gate finds no model run in: {'; '.join(commands) or '(nothing given)'}")
    covers = sorted({item.text for item in found})
    code = code_hashes(root, cfg, found)
    today = datetime.date.today().isoformat()
    requests = [render(source) for source in sources]
    parts = [f"Player view: {run}", f"Made {today}. Requests: {len(sources)}.", "",
             "Commands this approval covers:", *(f"  {text}" for text in covers), ""]
    for number, (source, text) in enumerate(zip(sources, requests), 1):
        parts += [f"===== Request {number} of {len(sources)}: {source.name} =====", text, ""]
    parts += ["===== What the player did and saw earlier =====", *history_lines(history, requests)]
    folder = views_dir(root, cfg) / run
    folder.mkdir(parents=True, exist_ok=True)
    view = folder / "view.txt"
    view.write_text("\n".join(parts))
    register = read_register(root, cfg)
    register["runs"][run] = {"made": today, "requests": len(sources), "view_sha256": sha256(view),
                             "commands": covers, "code_sha256": code}
    write_register(root, cfg, register)
    print(view.read_text())
    print(f"Saved to {view}\n"
          f"Next: paste the text above into your reply to the owner, in full, and wait for their answer.\n"
          f"Then record it: {script_name(root)} approve {run} --quote \"<their words>\"", file=sys.stderr)


def approve(root, cfg, run, quote):
    register = read_register(root, cfg)
    problem = view_problem(root, cfg, register, run) or code_problem(root, register["runs"][run], run)
    if problem:
        raise SystemExit(problem)
    if not quote.strip():
        raise SystemExit("--quote needs the owner's own words.")
    register["runs"][run]["approved"] = {"quote": quote.strip(), "date": datetime.date.today().isoformat()}
    write_register(root, cfg, register)
    print(f"Recorded. Start the run with PLAYER_VIEW={run} in front of the command.")


def view_problem(root, cfg, register, run):
    entry = register["runs"].get(run)
    view = views_dir(root, cfg) / run / "view.txt"
    if not entry or not view.is_file():
        return f"There is no player view named {run!r}."
    if sha256(view) != entry.get("view_sha256"):
        return f"The view file for {run!r} changed after it was made. Run `make` again and show the new text."
    return None


def code_problem(root, entry, run):
    if not entry.get("commands"):
        return (f"The view {run!r} was made before the gate recorded commands, so it covers none. "
                "Run `make` again with --command and show the new text.")
    changed = [name for name, value in entry.get("code_sha256", {}).items()
               if not (root / name).is_file() or sha256(root / name) != value]
    if changed:
        return f"Code changed after the view {run!r} was made: {', '.join(changed)}. Run `make` again and show the new text."
    return None


def approval_problem(root, cfg, register, run):
    problem = view_problem(root, cfg, register, run) or code_problem(root, register["runs"][run], run)
    if problem:
        return problem
    approved = register["runs"][run].get("approved") or {}
    if not (approved.get("quote") and approved.get("date")):
        return f"The owner has not approved the player view {run!r}."
    return None


def code_hashes(root, cfg, found):
    """The launched files, the local files they name or import, and the `prompt_code` files."""
    waiting = [item.file for item in found if item.file]
    waiting += [path for pattern in cfg["prompt_code"] for path in root.glob(pattern)]
    seen = {}
    while waiting:
        path = waiting.pop().resolve()
        if not path.is_file() or root not in path.parents or path.suffix not in (".py", ".sh", ".json", ".md", ".txt", ""):
            continue
        name = str(path.relative_to(root))
        if name in seen or path == Path(__file__).resolve():
            continue
        seen[name] = sha256(path)
        if path.suffix in (".json", ".md", ".txt"):
            continue
        text = path.read_text(errors="ignore")
        names = MENTIONED.findall(text)
        for module, imported in MODULE.findall(text):
            base = module.replace(".", "/")
            names += [f"{base}.py", f"{base}/__init__.py"]
            names += [f"{base}/{part.split()[0]}.py" for part in imported.split(",") if part.split()]
        waiting += [folder / name for name in names for folder in (root, path.parent)]
    return dict(sorted(seen.items()))


# ---------------------------------------------------------------- reading a command

class Launch:
    """One model run found in a command. `text` is the same for the same settings, script and arguments."""

    def __init__(self, label, text, file=None, words=()):
        self.label, self.text, self.file, self.words = label, text, file, list(words)


def split_heredocs(command):
    """The command without heredoc text that is only data, and the text given to Python."""
    lines, kept, python = command.split("\n"), [], []
    while lines:
        line = lines.pop(0)
        kept.append(line)
        for tag in HEREDOC.findall(line):
            body = []
            while lines and lines[0].strip() != tag:
                body.append(lines.pop(0))
            if lines:
                lines.pop(0)
            reader = RUNS_ITS_INPUT.search(line)
            if reader and reader.group(2).startswith("python"):
                python.append("\n".join(body))
            elif reader:
                kept += body
    return "\n".join(kept), python


def without_redirects(words):
    kept, skip = [], False
    for word in words:
        found = REDIRECT.match(word)
        if skip:
            skip = False
        elif found:
            skip = not found.group(2)
        else:
            kept.append(word)
    return kept


def make_recipe(rest, cwd):
    """The commands of the targets given to `make`, and of the targets they need."""
    names, i = [], 0
    path = None
    while i < len(rest):
        if rest[i] in ("-C", "-f") and i + 1 < len(rest):
            if rest[i] == "-C":
                cwd = resolve(rest[i + 1], cwd)
            else:
                path = resolve(rest[i + 1], cwd)
            i += 1
        elif rest[i] in ("-n", "--dry-run", "--just-print"):
            return "", cwd
        elif not rest[i].startswith("-") and not ASSIGN.match(rest[i]):
            names.append(rest[i])
        i += 1
    path = path or next((cwd / n for n in ("GNUmakefile", "makefile", "Makefile") if (cwd / n).is_file()), None)
    if path is None or not path.is_file():
        return "", cwd
    values, rules, target = dict(w.split("=", 1) for w in rest if ASSIGN.match(w)), {}, []
    for line in path.read_text(errors="ignore").replace("\\\n", " ").splitlines():
        setting = re.match(r"^([A-Za-z_]\w*)\s*[:?]?=\s*(.*)$", line)
        rule = re.match(r"^([^\s:#=][^:=]*):(?!=)([^#]*)", line)
        if line.startswith("\t"):
            for name in target:
                rules[name][1].append(line.strip().lstrip("@-+"))
        elif setting:
            values.setdefault(setting.group(1), setting.group(2))
        elif rule:
            target = rule.group(1).split()
            for name in target:
                rules.setdefault(name, ([], []))[0].extend(rule.group(2).split())
    waiting, done, lines = names or [n for n in rules if not n.startswith(".")][:1], set(), []
    while waiting:
        name = waiting.pop(0)
        if name in done or name not in rules:
            continue
        done.add(name)
        waiting += rules[name][0]
        lines += rules[name][1]
    text = "\n".join(lines)
    for _ in range(3):
        text = re.sub(r"\$[({]([A-Za-z_]\w*)[)}]", lambda m: values.get(m.group(1), ""), text)
    return text.replace("$$", "$"), cwd


def simple_commands(command):
    text = command.replace("\\\n", " ").replace("\n", " ; ")
    try:
        lexer = shlex.shlex(text, posix=True, punctuation_chars=PUNCTUATION)
        lexer.whitespace_split = True
        lexer.commenters = ""
        tokens = list(lexer)
    except ValueError:
        tokens = re.findall(r"[;|&()]+|[^\s;|&()]+", text)
    words = []
    for token in tokens:
        if token and all(c in PUNCTUATION for c in token):
            if words:
                yield words
            words = []
        else:
            words.append(token)
    if words:
        yield words


def script_of(rest, shell):
    """What an interpreter was told to run: ('file' | 'inline' | 'module' | None, value, remaining args)."""
    i = 0
    while i < len(rest):
        word = rest[i]
        if i + 1 < len(rest):
            if (shell and SHELL_INLINE.match(word)) or (not shell and word == "-c"):
                return "inline", rest[i + 1], rest[i + 2:]
            if not shell and word == "-m":
                return "module", rest[i + 1], rest[i + 2:]
        if not shell and word in ("-X", "-W"):
            i += 2
        elif word.startswith("-"):
            i += 1
        else:
            return "file", word, rest[i + 1:]
    return None, None, []


def ssh_command(rest):
    i = 0
    while i < len(rest) and rest[i].startswith("-"):
        i += 2 if len(rest[i]) == 2 and rest[i][1] in SSH_VALUE_FLAGS else 1
    return " ".join(rest[i + 1:])


def resolve(target, cwd):
    path = Path(os.path.expanduser(target))
    return path if path.is_absolute() else cwd / path


def calls_model(names, file, cfg):
    if any(re.search(pattern, name) for pattern in cfg["launchers"] for name in names):
        return True
    try:
        if file and file.is_file() and file.stat().st_size < 2_000_000:
            text = file.read_text(errors="ignore")
            return any(re.search(pattern, text) for pattern in cfg["markers"])
    except OSError:
        pass
    return False


def launches(command, cwd, cfg, depth=0, settings=()):
    """The parts of a shell command that start a model run."""
    found, settings = [], list(settings)
    if depth > 4:
        return found
    command, python = split_heredocs(command)
    if any(re.search(pattern, text) for text in python for pattern in cfg["markers"]):
        found += [Launch("python heredoc", "python heredoc " + hashlib.sha256(text.encode()).hexdigest()) for text in python]
    for words in simple_commands(command):
        for word in words:
            for inner in INNER.findall(word):
                found += launches(inner[0] or inner[1], cwd, cfg, depth + 1, settings)
        words, mine = without_redirects(words), []
        exported = words[:1] == ["export"]
        while words and (ASSIGN.match(words[0]) or words[0] in WRAPPERS or words[0].startswith("-")
                         or DURATION.match(words[0])):
            word = words.pop(0)
            if word in WRAPPER_VALUES and words:
                words.pop(0)
            if ASSIGN.match(word) and not word.startswith("PLAYER_VIEW="):
                mine.append(word)
        if not words:
            settings += mine
            continue
        if exported:
            continue
        mine = settings + mine
        head, rest = os.path.basename(words[0]), words[1:]
        if head == "cd":
            if rest:
                cwd = resolve(rest[0], cwd)
            continue
        if head == "ssh":
            found += launches(ssh_command(rest), cwd, cfg, depth + 1, mine)
            continue
        if head in CARRIERS:
            for word in rest:
                found += launches(word, cwd, cfg, depth + 1, mine)
            start = next((n for n, word in enumerate(rest) if not word.startswith("-")), len(rest))
            for n in range(start, min(start + 3, len(rest) - 1)):  # an option may take a value: xargs -n 1 claude -p
                more = launches(shlex.join(rest[n:]), cwd, cfg, depth + 1, mine)
                found += more
                if more:
                    break
            continue
        if head in ("make", "gmake"):
            recipe, folder = make_recipe(rest, cwd)
            found += launches(recipe, folder, cfg, depth + 1, mine)
            continue
        whole = shlex.join([head, *rest])
        kind, value, args, file = None, None, rest, None
        shell = bool(SHELL.match(head)) or head in ("source", ".")
        if shell or PYTHON.match(head):
            kind, value, args = script_of(rest, shell)
        elif "/" in words[0] or words[0].endswith((".sh", ".py")):
            kind, value = "file", words[0]
        if kind == "inline" and shell:
            found += launches(value, cwd, cfg, depth + 1, mine)
            continue
        if kind == "module":
            names, file = [f"-m {value}"], cwd / (value.replace(".", "/") + ".py")
        elif kind == "file":
            file = resolve(value, cwd)
            names = [value, str(file)]
        else:
            names = [head]
        if file and (file.resolve() == Path(__file__).resolve() or os.path.basename(value).startswith("test_")):
            continue
        if any(arg in cfg["staging_args"] for arg in args if arg.startswith("-")) or args[:1] and args[0] in cfg["staging_args"]:
            continue
        plain = " ".join([head, *rest])
        if any(re.search(pattern, plain) for pattern in cfg["not_launch"]):
            continue
        named = any(re.search(pattern, plain) for pattern in cfg["commands"])
        if kind == "inline":
            named = named or any(re.search(pattern, value) for pattern in cfg["markers"])
        if named or (file and calls_model(names, file, cfg)):
            script = f"{names[0] if kind == 'module' else file.resolve()} " if file else ""
            text = script + shlex.join(args) if file else whole
            found.append(Launch("python -c" if kind == "inline" else names[0],
                                " ".join([shlex.join(sorted(mine)), text]).strip(), file, [head, *rest]))
    return found


def loads_settings(launch):
    """True for `claude -p` without `--setting-sources ""`: it adds CLAUDE.md and personal notes to the request."""
    words = launch.words
    if not words or words[0] != "claude":
        return False
    empty = any(a == "--setting-sources" and b == "" for a, b in zip(words, words[1:]))
    return not (empty or "--setting-sources=" in words)


def script_name(root):
    here = Path(__file__).resolve()
    try:
        return f"python3 {here.relative_to(root)}"
    except ValueError:
        return f"python3 {here}"


def steps(root):
    tool = script_name(root)
    return ("Before a run, the owner reads what the model receives:\n"
            "1. Write real requests, as text, without calling the model (the runner's `stage` or `--dry-run` step): "
            "one of each kind, from the first turn and from a later turn.\n"
            "   Also write a text file with what that player did and saw earlier, one item per line.\n"
            f"2. {tool} make <run> --command \"<the exact command>\" --history <that file> <request file>...\n"
            "3. Paste the printed text into your reply to the owner, in full. Wait for their answer.\n"
            f"4. {tool} approve <run> --quote \"<their words>\"\n"
            "5. Start the run with PLAYER_VIEW=<run> in front of the command.\n"
            f"If this command does not call the model, add a pattern for it to `not_launch` in {CONFIG}.")


def check(command, cwd, root):
    """Why a command may not run yet, or None."""
    cfg = load_config(root)
    found = launches(command, Path(cwd), cfg)
    if not found:
        return None
    what = ", ".join(dict.fromkeys(item.label for item in found))
    if cfg["claude_without_settings"] and any(loads_settings(item) for item in found):
        return ("Blocked: `claude -p` adds CLAUDE.md and personal instructions to the request. "
                "Add --setting-sources \"\" --tools \"\" --strict-mcp-config, and start it in an empty folder.")
    runs = list(dict.fromkeys(NAMED.findall(command)))
    if not runs:
        return f"Blocked: this command starts a model run ({what}) and names no player view.\n" + steps(root)
    register = read_register(root, cfg)
    problems = [p for p in (approval_problem(root, cfg, register, run) for run in runs) if p]
    if problems:
        return f"Blocked: this command starts a model run ({what}). " + " ".join(problems) + "\n" + steps(root)
    covered = {text for run in runs for text in register["runs"][run]["commands"]}
    other = [item.text for item in found if item.text not in covered]
    if other:
        return (f"Blocked: the approval for {', '.join(runs)} does not cover this command.\n"
                f"This command: {'; '.join(other)}\nApproved: {'; '.join(sorted(covered))}\n" + steps(root))
    return None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, help="repo root (default: the nearest folder above this file with player-view.json)")
    sub = parser.add_subparsers(dest="action", required=True)
    making = sub.add_parser("make")
    making.add_argument("run")
    making.add_argument("sources", type=Path, nargs="+")
    making.add_argument("--command", action="append", required=True, help="the exact command that starts the run; repeat for more")
    making.add_argument("--history", type=Path, action="append", default=[],
                        help="text file: what the player did and saw earlier, one item per line")
    approving = sub.add_parser("approve")
    approving.add_argument("run")
    approving.add_argument("--quote", required=True)
    sub.add_parser("check")
    args = parser.parse_args(argv)
    root = args.root.resolve() if args.root else find_root()
    if args.action == "check":
        if root is None or not (root / CONFIG).is_file():
            return 0
        try:
            payload = json.load(sys.stdin)
            command = (payload.get("tool_input") or {}).get("command")
            if command is None:  # another tool
                return 0
            problem = check(command, payload.get("cwd") or os.getcwd(), root)
        except Exception as error:  # any other exit code would let the command run
            problem = f"Blocked: the player view gate failed ({type(error).__name__}: {error})."
        if problem:
            print(problem, file=sys.stderr)
            return 2
        return 0
    if root is None:
        raise SystemExit(f"No {CONFIG} found above {Path(__file__).resolve().parent}.")
    cfg = load_config(root)
    if args.action == "make":
        make(root, cfg, args.run, args.sources, args.command, args.history)
    else:
        approve(root, cfg, args.run, args.quote)
    return 0


if __name__ == "__main__":
    sys.exit(main())
