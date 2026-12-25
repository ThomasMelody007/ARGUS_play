"""Local achievement and high-score summaries."""
from argus_play.arena import SPORTS

def summarize(records):
    best={};challenge_best={}
    games=0
    for record in records:
        if not isinstance(record,dict): continue
        name=record.get("game")
        scores=record.get("scores")
        if name not in SPORTS or not isinstance(scores,list) or not scores:
            continue
        if not all(type(x) is int and x>=0 for x in scores): continue
        games+=1
        bucket=challenge_best if record.get("mode")=="challenge" else best
        bucket[name]=max(bucket.get(name,0),max(scores))
    achievements=[]
    if games: achievements.append("First match")
    if games>=10: achievements.append("Ten matches")
    if len(best)>=5: achievements.append("Multi-sport athlete")
    if len(best)==len(SPORTS): achievements.append("All-rounder")
    return {"matches":games,"best":best,"challenge_best":challenge_best,"achievements":achievements}
