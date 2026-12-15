"""The offline default assistant: Ollama run by a per-user service, bound to 127.0.0.1."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request

from eitr_choice_lists import OLLAMA_MODELS
from eitr_i18n import tr
from eitr_paths import code, config, data, read_settings, state, write_settings

IDENTIFIER = 'local'
DEFAULT_MODEL = 'qwen3:4b'  # Apache-2.0; qwen2.5:3b is under a non-commercial research licence
HOST = '127.0.0.1:11434'
URL = 'http://' + HOST
UNIT = 'eitr-ollama.service'
TIMEOUT = 180
START_TIMEOUT = 20
# Ollama types/model/name.go. Registry-qualified names are for existing local copies only.
MODEL_NAME = re.compile(
    r'(?:(?:(?P<host>[\w][\w.-]{0,244}(?::[0-9]{1,5})?)/)?(?P<namespace>\w[\w-]{0,79})/)?'
    r'(?P<name>\w[\w.-]{0,79})(?::(?P<tag>\w[\w.-]{0,79}))?', re.ASCII)
DIGEST = re.compile(r'sha256:[0-9a-f]{64}\Z')


def model_manifest(value):
    match = MODEL_NAME.fullmatch(value) if isinstance(value, str) else None
    if not match or value.lower().endswith(('-cloud', ':cloud')):
        raise ValueError(tr('Invalid local Ollama model name.'))
    host, namespace, name, tag = match.groups()
    return Path('manifests', host or 'registry.ollama.ai', namespace or 'library', name, tag or 'latest')


def selected_model():
    try:
        value = read_settings(config('eitr/ai.json')).get('localModel', DEFAULT_MODEL)
        model_manifest(value)
        return value
    except (OSError, ValueError):
        return DEFAULT_MODEL


def set_model(value, *, require_installed=False):
    model_manifest(value)
    if (require_installed or value.count('/') == 2) and not model_present(model=value):
        raise ValueError(tr('The local Ollama model is unavailable.'))
    write_settings(config('eitr/ai.json'), {'localModel': value})


def binary():
    found = shutil.which('ollama')
    return Path(found) if found else None


def unit_path():
    return config('systemd/user') / UNIT


def models():
    return data('eitr/ollama')


def record_path():
    """Whether setup installed the Ollama package, so removal only takes back its own install."""
    return state('eitr/local-assistant.json')


def model_present(folder=None, *, model=None):
    folder = folder or models()
    try:
        manifest = json.loads((folder / model_manifest(model if model is not None else selected_model())).read_text())
        layers = [manifest['config'], *manifest['layers']]
        digests = [layer['digest'] for layer in layers]
        if not all(isinstance(digest, str) and DIGEST.match(digest) for digest in digests):
            return False
        blobs = [folder / 'blobs' / digest.replace(':', '-') for digest in digests]
        if not all(blob.is_file() for blob in blobs):
            return False
        # A cloud-backed model can have a local alias and manifest. Never send it a prompt.
        with blobs[0].open('rb') as source:
            metadata = json.loads(source.read(1024 * 1024))
        return isinstance(metadata, dict) and not (metadata.get('remote_host') or metadata.get('remote_model'))
    except (OSError, ValueError, KeyError, TypeError):
        return False


def installed(model=None):
    return binary() is not None and unit_path().is_file() and model_present(model=model)


def present():
    """Anything setup leaves behind, complete or not, that removal can clean up."""
    return unit_path().exists() or models().exists() or record_path().exists()


def unit_content(executable, folder):
    def quote(value):
        return '"' + value.replace('\\', '\\\\').replace('"', '\\"').replace('%', '%%').replace('$', '$$') + '"'
    return ('[Unit]\nDescription=Eitr local assistant (Ollama)\n\n[Service]\nType=exec\n'
            'ExecStart=' + quote(str(executable)) + ' serve\n'
            'Environment=' + quote('OLLAMA_HOST=' + HOST) + '\n'
            'Environment=' + quote('OLLAMA_MODELS=' + str(folder)) + '\n'
            'NoNewPrivileges=yes\nRestart=on-failure\nRestartSec=5\n')


def systemctl(*arguments):
    return subprocess.run(['systemctl', '--user', *arguments], capture_output=True, text=True,
                          timeout=60, check=False)


def opener():
    # The service is on this machine; a proxy from the environment must never see a prompt.
    return urllib.request.build_opener(urllib.request.ProxyHandler({}))


def responding():
    try:
        with opener().open(URL + '/api/version', timeout=2) as response:
            return response.status == 200
    except (OSError, ValueError):
        return False


def ensure_running(wait=START_TIMEOUT):
    if not unit_path().is_file():
        raise ValueError(tr('Ollama is not set up.'))
    active = systemctl('is-active', '--quiet', UNIT).returncode == 0
    if responding():
        if active:
            return
        # Another server (the package's system service, or one started by hand) owns the
        # port; its models and settings are not this assistant's.
        raise ValueError(tr('Another Ollama server is already using {host}. Stop it, then try again.', host=HOST))
    systemctl('start', UNIT)
    deadline = time.monotonic() + wait
    while time.monotonic() < deadline:
        if responding():
            return
        time.sleep(0.25)
    raise ValueError(tr('Ollama service did not start. Check it with: systemctl --user status {unit}', unit=UNIT))


def ask(question, *, response_format=None, timeout=TIMEOUT, context_tokens=None):
    """One tool-free local answer, with optional JSON format and explicit context budget."""
    model = selected_model()
    if not installed(model):
        raise ValueError(tr('Ollama is not set up.'))
    ensure_running()
    # Qwen3 reasons aloud by default; one-shot answers skip it (faster, plain text or JSON).
    body = {'model': model, 'prompt': question, 'stream': False, 'think': False}
    if response_format == 'json':
        body['format'] = 'json'
        body['options'] = {'temperature': 0}
    if context_tokens is not None:
        body.setdefault('options', {}).update(num_ctx=context_tokens, num_predict=4096)
    request = urllib.request.Request(URL + '/api/generate', data=json.dumps(body).encode(),
                                     headers={'Content-Type': 'application/json'}, method='POST')
    try:
        with opener().open(request, timeout=timeout) as response:
            payload = json.loads(response.read(16 * 1024 * 1024))
    except TimeoutError:
        raise ValueError(tr('Ollama timed out.')) from None
    except urllib.error.HTTPError as error:
        with error:
            try:
                reason = json.loads(error.read(4096)).get('error')
            except (OSError, ValueError, AttributeError):
                reason = None
        raise ValueError(tr('Ollama could not answer: {reason}',
                            reason=reason if isinstance(reason, str) and reason else error.reason)) from None
    except urllib.error.URLError as error:
        if isinstance(error.reason, TimeoutError):
            raise ValueError(tr('Ollama timed out.')) from None
        raise ValueError(tr('Ollama is unavailable.')) from None
    except (OSError, ValueError):
        raise ValueError(tr('Ollama could not complete the request.')) from None
    answer = payload.get('response') if isinstance(payload, dict) else None
    if not isinstance(answer, str) or not answer.strip():
        raise ValueError(tr('The assistant returned no answer.'))
    return answer


def environment():
    return dict(os.environ, OLLAMA_HOST=HOST)


def launch(arguments):
    """The terminal session SUPER + Shift + A opens; a prompt from the caller is answered first."""
    from eitr_terminal import wait_for_escape
    executable = binary()
    model = selected_model()
    try:
        if not installed(model):
            raise ValueError(tr('Ollama is not set up. Choose it in Development > AI > Default Assistant.'))
        ensure_running()
    except ValueError as error:
        print(error, file=sys.stderr)
        # The shortcut's terminal would otherwise close before the reason can be read.
        if sys.stdin.isatty():
            try:
                wait_for_escape()
            except (EOFError, KeyboardInterrupt):
                pass
        return 1
    print(tr('Ollama ({model}) runs only on this PC. Type /bye to close.', model=model), flush=True)
    if arguments:
        subprocess.run([str(executable), 'run', model, '--', ' '.join(arguments)], env=environment(), check=False)
    os.execve(str(executable), [str(executable), 'run', model], environment())
    return 0


def explain(model):
    print(tr('Ollama (offline, experimental)'))
    print()
    size = next((choice['size'] for choice in OLLAMA_MODELS if choice['model'] == model), None)
    description = tr('{model}, about {size}', model=model, size=size) if size else model
    for line in (tr('Setup downloads Ollama (Arch package ollama, about 15 MB) and the model {model} if needed.', model=description),
                 tr('It runs only on this PC: your requests never leave it, and no account is needed.'),
                 tr('It is noticeably less reliable than the cloud assistants, especially with unusual phrasing.'),
                 tr('You can remove it later from Development > AI > Default Assistant.')):
        print('  • ' + line)
    print()


def setup(confirm):
    """Install, start and pull, then make it the default. CONFIRM asks the single question."""
    from eitr_assistants import set_default
    model = selected_model()
    explain(model)
    if not confirm(tr('Set up Ollama?')):
        print(tr('Nothing changed.'))
        return 0
    if binary() is None:
        result = subprocess.run([sys.executable, str(code('walker/scripts/actions/install/software.py')),
                                 'recipe', 'tools', 'ollama'], check=False)
        if result.returncode or binary() is None:
            print(tr('Ollama could not be installed. Your default assistant is unchanged.'), file=sys.stderr)
            return result.returncode or 1
        write_settings(record_path(), {'installed_package': True})
    models().mkdir(parents=True, exist_ok=True)
    unit_path().parent.mkdir(parents=True, exist_ok=True)
    unit_path().write_text(unit_content(binary(), models()))
    try:
        if systemctl('daemon-reload').returncode:
            raise ValueError(tr('The user service could not be loaded.'))
        ensure_running()
        if not model_present(model=model):
            if model.count('/') == 2:
                raise ValueError(tr('The local Ollama model is unavailable.'))
            print(tr('Downloading {model}…', model=model), flush=True)
            if subprocess.run([str(binary()), 'pull', model], env=environment(), check=False).returncode or not model_present(model=model):
                raise ValueError(tr('The model download did not finish. Run setup again to resume it.'))
        set_default(IDENTIFIER)
    except ValueError as error:
        print(error, file=sys.stderr)
        print(tr('Your default assistant is unchanged.'), file=sys.stderr)
        return 1
    print(tr('Ollama is ready and is now your default assistant.'))
    return 0


def folder_size(folder):
    try:
        return sum(path.stat().st_size for path in folder.rglob('*') if path.is_file() and not path.is_symlink())
    except OSError:
        return 0


def remove(confirm):
    """Stop the service, delete the unit and models, reset a local default, then the package Eitr installed."""
    try:
        record = read_settings(record_path())
    except (OSError, ValueError):
        record = {}
    package = record.get('installed_package') is True and binary() is not None
    print(tr('Remove Ollama'))
    print()
    print('  • ' + tr('Stops and deletes its background service ({unit}).', unit=UNIT))
    folder = models()
    shown = '~/' + str(folder.relative_to(Path.home())) if folder.is_relative_to(Path.home()) else str(folder)
    print('  • ' + tr('Deletes the downloaded models ({size} GB) in {folder}.',
                      size=f'{folder_size(folder) / 1e9:.1f}', folder=shown))
    if package:
        print('  • ' + tr('Uninstalls the Ollama package that setup installed (asks for your password).'))
    print()
    if not confirm(tr('Remove Ollama?')):
        print(tr('Nothing changed.'))
        return 0
    if unit_path().exists():
        systemctl('disable', '--now', UNIT)
        unit_path().unlink()
        systemctl('daemon-reload')
    if folder.is_symlink():
        folder.unlink()
    elif folder.exists():
        shutil.rmtree(folder)
    try:
        if read_settings(config('eitr/ai.json')).get('assistant') == IDENTIFIER:
            write_settings(config('eitr/ai.json'), {'assistant': ''})
    except (OSError, ValueError):
        pass
    if package:
        result = subprocess.run([sys.executable, str(code('walker/scripts/actions/install/software.py')),
                                 'recipe-remove', 'tools', 'ollama'], check=False)
        if result.returncode:
            print(tr('The Ollama package is still installed; remove it with: sudo pacman -R ollama'), file=sys.stderr)
            return result.returncode
    record_path().unlink(missing_ok=True)
    print(tr('Ollama was removed.'))
    return 0
