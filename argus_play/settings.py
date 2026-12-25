"""Validated local preferences."""
import json
from argus_play.profiles import player_names,PALETTES
from pathlib import Path
from argus_play.history import history_path

DEFAULTS={"fullscreen":False,"names":["Player 1","Player 2","Player 3","Player 4"],"theme":0,"sound":True,"left":False,"hands":["default"]*4,"camera":0,"camera_quality":"balanced","action_ai":True,"smart_motion":True,"game_preview":True,"graphics":"high","sensitivity":"normal","rounds":5,"difficulty":"normal"}

def load_settings(path=None):
    path=Path(path or history_path().with_name("settings.json"))
    try:
        raw=json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(raw,dict): return DEFAULTS.copy()
    except (ValueError,OSError):
        return DEFAULTS.copy()
    out=DEFAULTS.copy()
    for key,default in DEFAULTS.items():
        val=raw.get(key,default)
        if type(val) is type(default):
            out[key]=val
    if out["camera"] not in range(5): out["camera"]=0
    if out["rounds"] not in (3,5,10): out["rounds"]=5
    if out["difficulty"] not in ("easy","normal","hard"): out["difficulty"]="normal"
    if out["camera_quality"] not in ("fast","balanced","detail"): out["camera_quality"]="balanced"
    if out["graphics"] not in ("high","balanced","fast","compatibility"):out["graphics"]="high"
    if out["sensitivity"] not in ("low","normal","high"): out["sensitivity"]="normal"
    out["names"]=player_names(out["names"])
    hands=out["hands"]
    out["hands"]=[hands[i] if i<len(hands) and hands[i] in ("default","left","right") else "default" for i in range(4)]
    if out["theme"] not in range(len(PALETTES)): out["theme"]=0
    return out

def save_settings(settings,path=None):
    path=Path(path or history_path().with_name("settings.json"))
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(settings,indent=2),encoding="utf-8")


def player_left(settings,player):
    hand=settings["hands"][player]
    return settings["left"] if hand=="default" else hand=="left"
