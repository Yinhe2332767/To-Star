"""Small append-only debug log with API-key redaction.

Enable/disable from Settings > Advanced (`debug_log_enabled`). Files are
written under the application's `logs/` directory.
"""
import datetime
import json
import os
import re
import sys
import threading
import traceback

_LOCK = threading.Lock()
_HOOK_INSTALLED = False
_KEY_RE = re.compile(r'sk-[A-Za-z0-9_\-]{8,}')


def logs_dir():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(root, 'logs')


def enabled():
    try:
        from Basics.Config import get_debug_log_enabled
        return get_debug_log_enabled()
    except Exception:
        return False


def _secret():
    try:
        from Basics.Config import load_config
        return str(load_config().get('agent_api_key', '') or '')
    except Exception:
        return ''


def redact(value, key=''):
    key_lower = str(key).lower()
    if any(part in key_lower for part in ('api_key', 'apikey', 'token', 'password', 'secret')):
        return '***'
    if isinstance(value, dict):
        return {k: redact(v, k) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [redact(v) for v in value]
    text = str(value)
    secret = _secret()
    if secret:
        text = text.replace(secret, '***')
    text = _KEY_RE.sub('***', text)
    return text


def _write(category, message):
    if not enabled():
        return
    try:
        directory = logs_dir()
        os.makedirs(directory, exist_ok=True)
        path = os.path.join(
            directory,
            'tostar_' + datetime.datetime.now().strftime('%Y%m%d') + '.log',
        )
        stamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        line = '[%s] [%s] %s\n' % (stamp, category, redact(message))
        with _LOCK:
            with open(path, 'a', encoding='utf-8') as handle:
                handle.write(line)
    except Exception:
        # Logging must never break the application.
        pass


def log(message, category='INFO'):
    _write(category, message)


def log_settings(settings, reason='settings'):
    try:
        safe = redact(settings)
        _write('SETTINGS', reason + ': ' + json.dumps(
            safe, ensure_ascii=False, sort_keys=True, default=str
        ))
    except Exception:
        pass


def log_action(action, **fields):
    try:
        payload = dict(fields)
        _write('ACTION', action + ' ' + json.dumps(
            redact(payload), ensure_ascii=False, default=str
        ))
    except Exception:
        pass


def log_agent(direction, text):
    _write('AGENT-' + str(direction).upper(), str(text))


def log_exception(context, exc=None):
    if exc is None:
        text = traceback.format_exc()
    else:
        text = ''.join(traceback.format_exception(
            type(exc), exc, exc.__traceback__
        ))
    _write('ERROR', context + '\n' + text)


def install_exception_hook():
    global _HOOK_INSTALLED
    if _HOOK_INSTALLED:
        return
    _HOOK_INSTALLED = True
    previous = sys.excepthook

    def hook(exc_type, exc_value, exc_tb):
        try:
            _write('ERROR', ''.join(
                traceback.format_exception(exc_type, exc_value, exc_tb)
            ))
        finally:
            previous(exc_type, exc_value, exc_tb)

    sys.excepthook = hook
