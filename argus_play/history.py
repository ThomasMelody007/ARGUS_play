"""Local high-score history; only game and score data are stored."""
import json
import os
from pathlib import Path


def history_path():
    base = Path(os.environ.get('LOCALAPPDATA') or Path.home() / '.local' / 'share')
    return base / 'ARGUS Play' / 'history.json'


def read_history(path=None):
    target = Path(path) if path else history_path()
    try:
        data = json.loads(target.read_text(encoding='utf-8'))
        return data if isinstance(data, list) else []
    except (OSError, ValueError):
        return []


def save_match(game, scores, path=None, *, mode=None):
    target = Path(path) if path else history_path()
    records = read_history(target)
    entry={'game': game, 'scores': list(scores)}
    if mode:entry['mode']=mode
    records.append(entry)
    target.parent.mkdir(parents=True, exist_ok=True)
    temp=target.with_suffix('.tmp')
    temp.write_text(json.dumps(records[-100:], indent=2), encoding='utf-8')
    temp.replace(target)
    return target
