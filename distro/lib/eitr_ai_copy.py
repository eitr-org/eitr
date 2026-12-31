"""Review a snapshot of portable preferences. Never merge login or session state."""
from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import shlex
import sys
import tomllib

import eitr_ai_accounts as accounts
from eitr_i18n import tr
from eitr_terminal import confirm, wait_for_escape


# Personal files only. In particular Copilot's config.json is application state.
FILES = {
    'claude': ('CLAUDE.md', 'settings.json'),
    'codex': ('AGENTS.md', 'AGENTS.override.md', 'config.toml'),
    'gemini': ('GEMINI.md', 'settings.json'),
    'grok': ('AGENTS.md', 'Agents.md', 'AGENT.md', 'CLAUDE.md', 'Claude.md', 'CLAUDE.local.md', 'config.toml'),
    'copilot': ('copilot-instructions.md', 'settings.json'),
    'pi': ('AGENTS.md', 'CLAUDE.md', 'SYSTEM.md', 'APPEND_SYSTEM.md', 'settings.json'),
}
DIRECTORIES = {
    'claude': ('skills', 'agents', 'commands'),
    'codex': ('skills', 'prompts', 'agents'),
    'gemini': ('skills', 'commands', 'agents'),
    'grok': ('skills', 'commands', 'agents', 'rules', 'personas'),
    'copilot': ('skills', 'agents', 'instructions'),
    'pi': ('skills', 'prompts'),
}
SCRIPTS = {'.sh', '.bash', '.zsh', '.py', '.js', '.mjs', '.ts', '.rb'}
HOOK_INTERPRETERS = frozenset({'sh', 'bash', 'zsh', 'python', 'python3', 'node', 'bun', 'deno', 'ruby', 'tsx', 'ts-node'})
HOOK_BIN_DIRS = (Path('/bin'), Path('/usr/bin'), Path('/usr/local/bin'))
SHELL_META = ('|', ';', '&', '>', '<', '`', '\n', '\r', '\x00')
# Settings can themselves embed auth, MCP headers, environment variables or IDs.
# Keep only portable preferences, including explicitly named nested settings.
PREFERENCES = {
    'claude': 'model language theme effortLevel alwaysThinkingEnabled autoMemoryEnabled '
              'outputStyle includeCoAuthoredBy showTurnDuration spinnerTipsEnabled '
              'permissions.allow permissions.deny permissions.ask permissions.defaultMode',
    'codex': 'model model_reasoning_effort model_reasoning_summary model_verbosity personality '
             'approval_policy sandbox_mode web_search service_tier developer_instructions '
             'tui.theme tui.notifications tui.animations tui.status_line tui.alternate_screen',
    'gemini': 'theme ui.theme ui.hideBanner ui.hideTips ui.showLineNumbers ui.showMemoryUsage '
              'model.name model.maxSessionTurns general.vimMode general.preferredEditor '
              'general.enableAutoUpdate general.enablePromptCompletion context.fileName',
    'grok': 'model theme ui.theme ui.show_token_usage ui.show_cost ui.vim_mode '
            'reasoning_effort permission.default_mode skills.enabled memory.enabled',
    'copilot': 'theme model reasoningEffort banner renderMarkdown screenReader '
               'showModelInPrompt streaming experimental useMouse showTips',
    'pi': 'theme defaultProvider defaultModel defaultThinkingLevel hideThinkingBlock '
          'quietStartup collapseChangelog editorPaddingX showHardwareCursor '
          'compaction.enabled compaction.reserveTokens compaction.keepRecentTokens '
          'skills prompts enableSkillCommands',
}


def portable(value):
    if isinstance(value, list):
        return all(portable(item) for item in value)
    return type(value) in (str, bool, int, float)


def _hook_script(command, source):
    if not isinstance(command, str) or not command.strip() or not command.isprintable():
        return None
    if any(ch in command for ch in SHELL_META) or '$(' in command or '://' in command:
        return None
    try:
        tokens = shlex.split(command, posix=True)
    except ValueError:
        return None
    if len(tokens) == 2:
        interp, token = tokens
        path = Path(interp)
        if interp not in HOOK_INTERPRETERS and not (
                path.is_absolute() and path.parent in HOOK_BIN_DIRS and path.name in HOOK_INTERPRETERS):
            return None
    elif len(tokens) == 1:
        token = tokens[0]
    else:
        return None
    if not token or token.startswith('-') or '://' in token:
        return None
    home = Path.home()
    prefixes = (('~/', home), ('$HOME/', home), ('${HOME}/', home),
                ('$CLAUDE_CONFIG_DIR/', source), ('${CLAUDE_CONFIG_DIR}/', source))
    candidate = next((base / token[len(prefix):] for prefix, base in prefixes if token.startswith(prefix)), Path(token))
    if '$' in str(candidate) or not candidate.is_absolute() or '..' in candidate.parts:
        return None
    hooks_dir = source / 'hooks'
    relative = next((candidate.relative_to(base) for base in (hooks_dir, hooks_dir.resolve()) if candidate.is_relative_to(base)), None)
    if (not relative or not relative.parts or any(part.startswith('.') for part in relative.parts)
            or not str(relative).isprintable() or not allowed('claude', 'hooks', relative)):
        return None
    try:
        resolved = (hooks_dir / relative).resolve(strict=True)
    except OSError:
        return None
    if not resolved.is_file() or not resolved.is_relative_to(hooks_dir.resolve()):
        return None
    return Path('hooks') / relative


def hook_commands(settings, source=None):
    """Only local command hooks running one script inside the source account's hooks directory."""
    root = source or accounts.config_folder('claude', account=accounts.DEFAULT)
    result, scripts, skipped, seen = {}, [], [], set()
    for event, groups in settings.items():
        safe_event = event if isinstance(event, str) and re.fullmatch(r'[A-Za-z0-9_.-]{1,40}', event) else 'hook'
        if not isinstance(groups, list):
            skipped.append(f'settings.json:hooks.{safe_event}')
            continue
        index = 0
        for group in groups:
            if not isinstance(group, dict) or not isinstance(group.get('hooks'), list):
                index += 1
                skipped.append(f'settings.json:hooks.{safe_event}[{index}]')
                continue
            commands = []
            for hook in group['hooks']:
                index += 1
                script = _hook_script(hook.get('command'), root) if isinstance(hook, dict) and hook.get('type') == 'command' else None
                if script is None:
                    skipped.append(f'settings.json:hooks.{safe_event}[{index}]')
                    continue
                commands.append({'type': 'command', 'command': hook['command']})
                if script not in seen:
                    seen.add(script)
                    scripts.append(script)
            if commands:
                item = {'hooks': commands}
                if isinstance(group.get('matcher'), str):
                    item['matcher'] = group['matcher']
                result.setdefault(event, []).append(item)
    return result, scripts, skipped


def preferences(identifier, path):
    toml = path.suffix == '.toml'
    original = tomllib.loads(path.read_text()) if toml else json.loads(path.read_bytes())
    if not isinstance(original, dict):
        raise ValueError('Invalid preferences')
    result, lines = {}, []
    for key in PREFERENCES[identifier].split():
        section, dot, field = key.partition('.')
        parent = original.get(section) if dot else original
        if not isinstance(parent, dict):
            continue
        value = parent.get(field or section)
        if not portable(value):
            continue
        if dot:
            result.setdefault(section, {})[field] = value
        else:
            result[section] = value
        if toml:
            lines.append(key + ' = ' + json.dumps(value, ensure_ascii=False, allow_nan=False))
    hook_scripts, skipped_hooks = [], []
    if identifier == 'claude' and isinstance(original.get('hooks'), dict):
        hooks, hook_scripts, skipped_hooks = hook_commands(original['hooks'], path.parent)
        if hooks:
            result['hooks'] = hooks
    text = '\n'.join(lines) if toml else json.dumps(result, ensure_ascii=False, indent=2)
    if toml and tomllib.loads(text) != result:
        raise ValueError('Invalid preferences')
    return (text + '\n').encode(), hook_scripts, skipped_hooks, result != original


def project_paths(source):
    """Claude slugs lose punctuation and path separators. Never guess by prefix."""
    metadata = (source.parent if source == Path.home() / '.claude' else source) / '.claude.json'
    try:
        projects = json.loads(metadata.read_bytes()).get('projects', {})
    except (OSError, ValueError, AttributeError):
        projects = {}
    return set(projects) if isinstance(projects, dict) else set()


def memory_matches(project, known, model, account):
    # An older sessions index may identify the project even after settings reset.
    index = project / 'sessions-index.json'
    paths = known.copy()
    if index.is_file() and not index.is_symlink():
        try:
            original = json.loads(index.read_bytes()).get('originalPath')
            if isinstance(original, str):
                paths.add(original)
        except (OSError, ValueError, AttributeError):
            return False
    matches = {Path(path).resolve() for path in paths if Path(path).is_absolute()
               and re.sub('[^a-zA-Z0-9]', '-', path) == project.name}
    if len(matches) != 1:
        return False
    directory = matches.pop()
    return directory.is_dir() and accounts.resolve_account(model, directory) == account


def allowed(identifier, group, path):
    if group == 'skills':
        # Treat a skill as instructions plus its standard resource directories.
        # A loose text file elsewhere in a skill can be runtime state.
        if len(path.parts) <= 2:
            return path.suffix == '.md'
        if path.parts[1] == 'scripts':
            return path.suffix in SCRIPTS
        if path.parts[1] in ('references', 'assets'):
            return path.suffix in ('.md', '.txt', '.svg', '.png', '.jpg')
        return path.parts[1:] == ('agents', 'openai.yaml')
    if group == 'hooks':
        return path.suffix in SCRIPTS
    if group == 'instructions':
        return path.name.endswith('.instructions.md')
    if (identifier, group) in {('codex', 'agents'), ('grok', 'personas'), ('gemini', 'commands')}:
        return path.suffix == '.toml'
    return path.suffix == '.md'


@dataclass(frozen=True)
class Entry:
    relative: Path
    content: bytes | Path
    executable: bool = False
    filtered: bool = False


def resource_link(source, path, group, identifier):
    target = path.resolve(strict=True)
    root = source.resolve()
    if group == 'memory':
        if not target.is_relative_to(path.parent.resolve()):
            raise ValueError('External memory')
    elif target.is_relative_to(root):
        relative = target.relative_to(root)
        if not relative.parts or (relative.parts[0] not in DIRECTORIES[identifier]
                                  and str(relative) not in FILES[identifier]):
            raise ValueError('Outside the resource list')
    if target.is_dir():
        # A linked tree cannot be filtered. Only share a dedicated resource
        # directory when the entire tree would be eligible on its own.
        if group in (None, 'memory') or (target.name != group and not (target / 'SKILL.md').is_file()):
            raise ValueError('Unsafe directory link')
        prefix = path.relative_to(source).parts[1:]
        for item in target.rglob('*'):
            resource = Path(*prefix) / item.relative_to(target)
            if (item.is_symlink() or item.suffix == '.toml' or item.name.startswith('.') or not item.name.isprintable()
                    or not item.is_dir() and (not item.is_file() or not allowed(identifier, group, resource))):
                raise ValueError('Unfiltered directory link')
    elif not target.is_file() or target.suffix != path.suffix or path.suffix in ('.json', '.toml'):
        raise ValueError('Unsafe link')
    link = path.readlink()
    if not link.is_absolute() and not target.is_relative_to(root):
        return target
    return link


def snapshot(source, relative, identifier, group):
    path = source / relative
    resource = Path(*relative.parts[1:])
    if group and not (path.is_symlink() and path.is_dir()) and not allowed(identifier, group, resource):
        raise ValueError('Not a portable resource')
    if path.is_symlink():
        return Entry(relative, resource_link(source, path, group, identifier)), [], []
    if not path.is_file():
        raise ValueError('Not a regular file')
    if group and path.suffix == '.toml':
        # Agent definitions may contain the same provider and MCP secrets
        # as config.toml. Keep only prompt, identity and model fields.
        fields = {
            'gemini': ('description', 'prompt'),
            'codex': ('name', 'description', 'developer_instructions', 'model',
                      'model_reasoning_effort', 'sandbox_mode', 'nickname_candidates'),
            'grok': ('name', 'description', 'prompt', 'system_prompt', 'model'),
        }
        original = tomllib.loads(path.read_text())
        values = {key: value for key, value in original.items() if key in fields[identifier] and portable(value)}
        if not values:
            raise ValueError('No portable fields')
        lines = [key + ' = ' + json.dumps(value, ensure_ascii=False, allow_nan=False) for key, value in values.items()]
        data = '\n'.join(lines) + '\n'
        if tomllib.loads(data) != values:
            raise ValueError('Invalid resource')
        return Entry(relative, data.encode(), filtered=values != original), [], []
    if not group and path.suffix in ('.json', '.toml'):
        data, hook_scripts, skipped_hooks, filtered = preferences(identifier, path)
        return Entry(relative, data, filtered=filtered), hook_scripts, skipped_hooks
    return Entry(relative, path.read_bytes(), bool(path.stat().st_mode & 0o100)), [], []


def blocked(root, relative):
    path = root / relative
    return (path.exists() or path.is_symlink()
            or any(parent.is_symlink() or (parent.exists() and not parent.is_dir()) for parent in path.parents))


def plan(identifier, account):
    model = accounts.load(identifier)
    if account not in model.get('accounts', {}):
        raise ValueError('Unknown account')
    source = accounts.config_folder(identifier, account=accounts.DEFAULT)
    destination = accounts.config_folder(identifier, account=account)
    entries, skipped, referenced_hooks = [], [], []
    groups = list(DIRECTORIES[identifier])

    def include(path, group=None):
        relative = path.relative_to(source)
        if not str(relative).isprintable() or blocked(destination, relative):
            skipped.append(relative)
            return
        try:
            entry, hook_scripts, skipped_hooks = snapshot(source, relative, identifier, group)
        except (ValueError, OSError, RuntimeError):
            skipped.append(relative)
            return
        referenced_hooks.extend(hook_scripts)
        skipped.extend(skipped_hooks)
        entries.append(entry)

    def tree(directory, group):
        if directory.is_symlink():
            include(directory, group)
        elif directory.is_dir():
            for path in sorted(directory.iterdir()):
                if path.name.startswith('.') or not path.name.isprintable():
                    skipped.append(path.relative_to(source))
                elif not path.is_symlink() and path.is_dir():
                    tree(path, group)
                else:
                    include(path, group)

    for name in FILES[identifier]:
        path = source / name
        if path.exists() or path.is_symlink():
            include(path)
    for group in groups:
        tree(source / group, group)
    for relative_hook in sorted(set(referenced_hooks)):
        include(source / relative_hook, 'hooks')
    projects = source / 'projects'
    if identifier == 'claude' and not projects.is_symlink() and projects.is_dir():
        known = project_paths(source)
        for project in sorted(projects.iterdir()):
            if project.is_symlink() or not (project / 'memory').is_dir():
                continue
            if memory_matches(project, known, model, account):
                tree(project / 'memory', 'memory')
            else:
                skipped.append((project / 'memory').relative_to(source))
    return destination, entries, skipped


def apply(destination, entries):
    skipped = []
    for item in entries:
        if blocked(destination, item.relative):
            skipped.append(item.relative)
            continue
        path = destination / item.relative
        try:
            for parent in reversed(path.parents):
                if not parent.exists():
                    parent.mkdir(mode=0o700)
            if isinstance(item.content, Path):
                path.symlink_to(item.content)
            else:
                mode = 0o700 if item.executable else 0o600
                descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, mode)
                with os.fdopen(descriptor, 'wb') as output:
                    output.write(item.content)
        except FileExistsError:
            skipped.append(item.relative)
    return skipped


def review(identifier, account):
    if not sys.stdin.isatty():
        return
    destination, entries, skipped = plan(identifier, account)
    print(tr('Copy settings from Default'), '→', destination)
    for item in entries:
        detail = tr('(portable settings only)') if item.filtered else ''
        if isinstance(item.content, Path):
            detail = '→ ' + repr(str(item.content))
        print('  +', item.relative, detail)
    for path in skipped:
        print(tr('Skipped {path}', path=repr(str(path))))
    if not entries:
        print(tr('No new files to copy.'))
        wait_for_escape()
        return
    if confirm(tr('Copy these files?')):
        if plan(identifier, account)[:2] != (destination, entries):
            raise ValueError(tr('Settings changed during the update; try again.'))
        for path in apply(destination, entries):
            print(tr('Skipped {path}', path=repr(str(path))))
