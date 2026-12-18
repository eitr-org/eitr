"""Machine-local assistant accounts; Default leaves the CLI environment untouched."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import uuid

from eitr_i18n import tr, mark
from eitr_paths import code, config, data, state, read_settings, write_settings

# Checked against CLI help and vendor docs: Claude config directory reference,
# Codex environment variables, Gemini bundled configuration.md, Grok settings,
# and `copilot help environment`. agy --help/reference exposes no config override.
CONFIGURATION = {
    'claude': ('CLAUDE_CONFIG_DIR', '.claude', []),
    'codex': ('CODEX_HOME', '.codex', ['login']),
    'gemini': ('GEMINI_CLI_HOME', '.gemini', []),
    'grok': ('GROK_HOME', '.grok', []),
    'copilot': ('COPILOT_HOME', '.copilot', ['login']),
    'agy': (None, '.gemini/antigravity-cli', []),
    # OPENCODE_CONFIG_DIR does not isolate the shared auth.json.
    'opencode': (None, '.config/opencode', []),
    'pi': ('PI_CODING_AGENT_DIR', '.pi/agent', []),
}
DEFAULT = 'default'


def validate(identifier, value, *, require_existing=True, retained=()):
    if identifier not in CONFIGURATION or not isinstance(value, dict):
        raise ValueError('Invalid assistant settings')
    accounts = value.get('accounts', {})
    if not isinstance(accounts, dict) or any(not isinstance(key, str) or not re.fullmatch(r'[0-9a-f]{32}', key)
            or not valid_label(label) for key, label in accounts.items()):
        raise ValueError('Invalid account settings')
    known = {DEFAULT, *accounts}
    rules = value.get('folders', [])
    selected = value.get('selected', DEFAULT)
    if (not isinstance(rules, list) or not isinstance(selected, str) or selected not in known
            or not CONFIGURATION[identifier][0] and (accounts or rules)):
        raise ValueError(tr('Invalid folder rule'))
    seen = set()
    for rule in rules:
        if not isinstance(rule, dict) or not isinstance(rule.get('path'), str):
            raise ValueError(tr('Invalid folder rule'))
        path = Path(rule['path'])
        if not path.is_absolute() or any(ord(char) < 32 or ord(char) == 127 for char in str(path)):
            raise ValueError(tr('Invalid folder rule'))
        if require_existing and rule not in retained:
            path = path.resolve()
            if not path.is_dir() or any(ord(char) < 32 or ord(char) == 127 for char in str(path)):
                raise ValueError(tr('Invalid folder rule'))
            rule['path'] = str(path)
        if path in seen or not isinstance(rule.get('account'), str) or rule['account'] not in known:
            raise ValueError(tr('Duplicate folder or unknown account'))
        seen.add(path)


def load(identifier):
    value = read_settings(config('eitr/ai-accounts.json')).get(identifier, {})
    # An unplugged drive must not prevent launching elsewhere or removing its rule.
    validate(identifier, value, require_existing=False)
    return value


def valid_label(label):
    return isinstance(label, str) and 0 < len(label.strip()) <= 80 and not any(ord(character) < 32 or ord(character) == 127 for character in label)


def resolve_account(value, directory):
    directory = Path(directory).resolve()
    matches = (rule for rule in value.get('folders', []) if directory.is_relative_to(rule['path']))
    best = max(matches, key=lambda rule: len(Path(rule['path']).parts), default=None)
    return best['account'] if best else value.get('selected', DEFAULT)


def account_for(identifier, directory):
    return resolve_account(load(identifier), directory)


def rows(identifier):
    value = load(identifier)
    selected = value.get('selected', DEFAULT)
    accounts = value.get('accounts', {})
    result = []
    for key, label in [(DEFAULT, tr('Default')), *sorted(accounts.items(), key=lambda pair: pair[1].casefold())]:
        folders = [Path(rule['path']).name or '/' for rule in value.get('folders', []) if rule['account'] == key]
        places = ([tr('Default')] if selected == key else []) + folders
        result.append({'id': key, 'label': label, 'current': selected == key, 'folders': folders,
                       'detail': ' · '.join(places) or tr('Not used yet')})
    return result


def folder(identifier, account):
    if identifier not in CONFIGURATION or not re.fullmatch(r'[0-9a-f]{32}', account):
        raise ValueError('Invalid account')
    return data('eitr/ai-accounts') / identifier / account


def environment(identifier, base=None, account=None, directory=None):
    result = dict(os.environ if base is None else base)
    variable = CONFIGURATION.get(identifier, (None,))[0]
    if variable:
        explicit = account is not None
        if account is None:
            account = account_for(identifier, directory if directory is not None else Path.cwd())
        marker = 'EITR_AI_' + variable
        managed = result.pop(marker, None)
        if managed and managed == result.get(variable):
            result.pop(variable)
        elif variable in result and not explicit:
            # A folder the user exported by hand wins over the folder rules.
            return result
        if account != DEFAULT:
            if account not in load(identifier).get('accounts', {}):
                raise ValueError('Unknown account')
            result[variable] = str(folder(identifier, account))
            result[marker] = result[variable]
            if identifier == 'grok':
                result.pop('GROK_AUTH_PATH', None)
    return result


def config_folder(identifier, account=None, directory=None):
    variable, relative, _ = CONFIGURATION[identifier]
    env = environment(identifier, account=account, directory=directory)
    root = Path(env[variable]) if variable and env.get(variable) else Path.home() / relative
    # Gemini's override is a home containing .gemini, unlike the other CLIs.
    return root / '.gemini' if identifier == 'gemini' and env.get(variable) else root


def project_rules(settings=None):
    """Publish an atomic, data-only snapshot, from broad to specific."""
    if settings is None:
        settings = read_settings(config('eitr/ai-accounts.json'))
    lines = [uuid.uuid4().hex]
    for identifier, (variable, _, _) in CONFIGURATION.items():
        if not variable:
            continue
        value = settings.get(identifier, {})
        validate(identifier, value, require_existing=False)
        default = {'path': '/', 'account': value.get('selected', DEFAULT)}
        for rule in [default, *sorted(value.get('folders', []), key=lambda item: len(Path(item['path']).parts))]:
            target = '-' if rule['account'] == DEFAULT else str(folder(identifier, rule['account']))
            if any(char in target for char in '\t\n\r'):
                raise ValueError(tr('Invalid folder rule'))
            lines.append('\t'.join((variable, rule['path'], target)))
    path = state('eitr/ai-accounts.rules')
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(descriptor, 'w') as output:
            output.write('\n'.join(lines) + '\n')
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def save(identifier, value):
    validate(identifier, value, retained=load(identifier).get('folders', []))
    path = config('eitr/ai-accounts.json')
    project_rules(write_settings(path, {identifier: value}))


def set_folder(identifier, account, directory):
    path = Path(directory)
    if not path.is_absolute():
        raise ValueError(tr('Invalid folder rule'))
    path = path.resolve()
    if not path.is_dir():
        raise ValueError(tr('Invalid folder rule'))
    path = str(path)
    value = load(identifier)
    value['folders'] = [rule for rule in value.get('folders', []) if rule['path'] != path]
    value['folders'].append({'path': path, 'account': account})
    save(identifier, value)


def remove_folder(identifier, account, directory):
    value = load(identifier)
    value['folders'].remove({'path': str(directory), 'account': account})
    save(identifier, value)


def switch(identifier, account):
    if account not in {row['id'] for row in rows(identifier)}:
        raise ValueError('Unknown account')
    value = load(identifier)
    value['selected'] = account
    save(identifier, value)


def add(identifier, label, *, offer_copy=False):
    from eitr_assistants import executable
    variable, _, login = CONFIGURATION[identifier]
    if not variable or not valid_label(label):
        raise ValueError('Unsupported account or invalid name')
    binary = executable(identifier)
    if binary is None:
        raise ValueError(tr('Choose an installed assistant.'))
    account = uuid.uuid4().hex
    path = folder(identifier, account)
    for directory in (path.parent.parent, path.parent, path):
        if directory.is_symlink():
            raise ValueError('Unsafe account folder')
        directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        directory.chmod(0o700)
    value = load(identifier)
    value.setdefault('accounts', {})[account] = label.strip()
    save(identifier, value)
    env = environment(identifier, account=account)
    env['PATH'] = str(binary.parent) + os.pathsep + env.get('PATH', '')
    env['BROWSER'] = str(code('walker/scripts/actions/ai-private-browser.py'))
    # A cancelled login retains the account so the user can retry by opening it.
    result = subprocess.run([str(binary), *login], env=env, check=False)
    if offer_copy:
        from eitr_ai_copy import review
        review(identifier, account)
    return result.returncode


def delete(identifier, account):
    value = load(identifier)
    if account == DEFAULT or account not in value.get('accounts', {}):
        raise ValueError('Cannot remove this account')
    path = folder(identifier, account)
    if path.is_symlink() or path.parent.is_symlink() or path.parent.parent.is_symlink():
        raise ValueError('Unsafe account folder')
    del value['accounts'][account]
    value['folders'] = [rule for rule in value.get('folders', []) if rule['account'] != account]
    if value.get('selected') == account:
        value['selected'] = DEFAULT
    save(identifier, value)
    if path.exists():
        shutil.rmtree(path)


def menu(identifier):
    return {'accounts': rows(identifier), 'supported': bool(CONFIGURATION[identifier][0])}


def choose_folder(identifier, account, action):
    from eitr_account_folders import approved, project_folders, short, walker
    row = next((item for item in rows(identifier) if item['id'] == account), None)
    if not row or not CONFIGURATION[identifier][0]:
        raise ValueError('Unknown account')
    label = row['label']
    if action == 'remove-folder':
        choices = {short(rule['path']): rule['path'] for rule in load(identifier).get('folders', [])
                   if rule['account'] == account}
        picked = walker(list(choices), tr('Folder to stop using {label} in', label=label))
        if picked and approved(tr('Stop using {label} in {picked}?', label=label, picked=picked)):
            remove_folder(identifier, account, choices[picked])
        return
    if action == 'use-folder':
        options = {short(path): path for path in project_folders() if str(path).isprintable()}
        picked = walker([*options, tr('Other folder…')], tr('Use {label} in folder', label=label))
        if not picked:
            return
        if picked == tr('Other folder…'):
            os.execv(sys.executable, [sys.executable, str(code('walker/scripts/menus/choose-folder.py')),
                     'start', '--icon', '󰉗', '--back', f'menus:ai-{identifier}-account', '--',
                     sys.executable, str(code('walker/scripts/actions/ai-accounts.py')), 'chosen', identifier, account])
        path = options[picked]
    else:
        path = os.environ['EITR_CHOSEN_FOLDER']
    if approved(tr('Use {label} in {picked}?', label=label, picked=short(path))):
        set_folder(identifier, account, path)


def main(arguments):
    action, identifier, *rest = arguments
    if action == 'list':
        print(json.dumps(menu(identifier)))
    elif action == 'switch':
        switch(identifier, rest[0])
    elif action == 'add':
        from eitr_wizard import Step, collect
        values = collect(tr('Add Account…'), [Step('name', mark('Account name'), validator=valid_label,
                         description=mark('Choose a label for this account.'))])
        return add(identifier, values['name'], offer_copy=True)
    elif action in ('use-folder', 'chosen', 'remove-folder'):
        choose_folder(identifier, rest[0], action)
    elif action == 'copy':
        from eitr_ai_copy import review
        review(identifier, rest[0])
    elif action == 'delete':
        from eitr_terminal import read_key
        if not sys.stdin.isatty():
            return 1
        print(tr('Remove this account and its local configuration?'))
        print(tr('Press Enter to confirm; Esc to cancel.'))
        if read_key() not in ('\r', '\n'):
            return 1
        delete(identifier, rest[0])
    else:
        return 2
    return 0
