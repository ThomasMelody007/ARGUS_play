"""Local player names and appearance options."""
from dataclasses import dataclass

PALETTES=((30,147,187),(93,150,92),(161,92,170),(190,120,52))

def player_names(raw):
    if not isinstance(raw,list): raw=[]
    return [str(raw[i]).strip()[:16] if i<len(raw) and isinstance(raw[i],str) and raw[i].strip() else f"Player {i+1}" for i in range(4)]

def name_for(names,index,mode):
    return "CPU" if mode=="cpu" and index==1 else names[index]
