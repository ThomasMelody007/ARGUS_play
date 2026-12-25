"""ARGUS Play sports arcade, original local multiplayer game."""
import time
from argus_play.arena import SPORTS, clamp, timing_quality
from argus_play.session import Session
from argus_play.motion import Motion
from argus_play.camera_worker import CameraWorker
from argus_play.calibration import Calibration
from argus_play.render import draw_arena
from argus_play.settings import load_settings,save_settings
from argus_play.history import save_match,read_history
from argus_play.effects import Effects
from argus_play.tournament import Cup
from argus_play.statistics import summarize
from argus_play.profiles import PALETTES,name_for

W,H=1200,760
BG=(12,23,37)
PANEL=(25,43,63)
WHITE=(236,246,255)
MUTED=(148,177,199)
ACCENT=(30,147,187)
MODES={"solo":"Solo","cpu":"Vs CPU","duo":"2 players","party":"4 players","split":"Simultaneous","practice":"Practice"}

def main(max_frames=None):
    import pygame as pg
    pg.init()
    settings=load_settings()
    effects=Effects(pg)
    window=pg.display.set_mode((W,H),pg.SCALED|(pg.FULLSCREEN if settings["fullscreen"] else 0))
    pg.display.set_caption("ARGUS Play | Sports Arena")
    icon=pg.Surface((48,48),pg.SRCALPHA)
    pg.draw.circle(icon,(30,147,187),(24,24),23)
    pg.draw.polygon(icon,WHITE,[(17,11),(36,24),(17,37)])
    pg.display.set_icon(icon)
    clock=pg.time.Clock()
    fonts={n:pg.font.SysFont("segoeui",n,bold=n>=30) for n in (16,20,24,32,48)}
    game="bowling";mode="solo";match=None;camera=None
    status="Camera off. Use keyboard or click Shoot."
    motions=[Motion(sensitivity={"low":.75,"normal":1.,"high":1.3}[settings["sensitivity"]]) for _ in range(2)];aim=[.5,.5];power=[.7,.7]
    packet=None;last_seq=0;calibration=None;retiring=None
    preview_sequence=-1;preview=None;preview_small=None;preview_large=None
    camera_enabled=False
    cup=None
    visible=set()
    paused=False;page="games";buttons=[];frames=0;recorded=False
    editing=None;draft=""
    recent=read_history()
    running=True

    def say(value,x,y,size=20,color=WHITE):
        window.blit(fonts[size].render(str(value),True,color),(x,y))

    def button(label,rect,action,active=False):
        rect=pg.Rect(rect)
        pg.draw.rect(window,PALETTES[settings["theme"]] if active else PANEL,rect,border_radius=10)
        say(label,rect.x+12,rect.y+max(5,(rect.h-fonts[20].get_height())//2),20)
        buttons.append((rect,action))

    def set_setting(key,value):
        nonlocal window,status
        settings[key]=value
        try: save_settings(settings)
        except OSError: status="Settings could not be saved"
        if key=="fullscreen":
            window=pg.display.set_mode((W,H),pg.SCALED|(pg.FULLSCREEN if value else 0))
        if key=="sensitivity":
            for m in motions: m.sensitivity={"low":.75,"normal":1.,"high":1.3}[value];m.reset()
        if camera and key in ("camera","left","camera_quality"):
            restart_camera()

    def restart_camera():
        nonlocal camera,camera_enabled,status,visible,packet,last_seq,calibration,retiring,preview_sequence,preview,preview_small,preview_large
        if camera:
            if not camera.close(): retiring=camera
            camera=None
        packet=None;last_seq=0;calibration=None
        preview_sequence=-1;preview=preview_small=preview_large=None
        visible=set()
        for m in motions: m.reset();m.neutral=0.
        if not camera_enabled: return
        try:
            if retiring and not retiring.close():
                raise RuntimeError("Previous camera is still closing. Try again shortly.")
            retiring=None
            camera=CameraWorker(settings["camera"],mode=="split",settings["left"],game=="football",settings["camera_quality"])
            status="Starting camera; wait for tracking"
        except Exception as exc:
            status=f"Camera unavailable: {exc}"
            camera_enabled=False

    def toggle_camera():
        nonlocal camera_enabled,status
        camera_enabled=not camera_enabled
        restart_camera()
        if not camera_enabled and not status.startswith("Camera unavailable"):
            status="Camera off. Keyboard controls available."

    def select_game(value):
        nonlocal game
        game=value
        if camera: restart_camera()

    def select_mode(value):
        nonlocal mode
        mode=value
        if camera: restart_camera()

    def start():
        nonlocal match,paused,recorded,status,game
        if cup and not cup.finished:
            game=cup.current
            if camera: restart_camera()
        match=Session(game,mode,settings["rounds"],difficulty=settings["difficulty"])
        paused=False;recorded=False
        aim[:]=[.5,.5];power[:]=[SPORTS[game].target_power]*2
        for m in motions: m.reset()
        status=SPORTS[game].gesture

    def start_cup():
        nonlocal cup,mode
        mode="duo"
        cup=Cup()
        start()

    def next_cup():
        nonlocal cup,match
        if cup.finished:
            cup=None;match=None
        else:
            start()

    def shoot(slot=0):
        if match and not paused and not match.finished:
            player=slot if match.mode=="split" else match.turn
            if mode=="cpu" and player==1: return
            control=slot if mode=="split" else 0
            if match.launch(player,aim[control],power[control]):
                motions[control].reset()
                if settings["sound"]: effects.play("shot")

    def calibrate():
        nonlocal status,calibration
        if camera:
            calibration=Calibration(range(2 if mode=="split" else 1),time.monotonic())
            for m in motions:m.reset()
            status="Hold a comfortable neutral pose for one second"
        else: status="Enable camera first"

    def edit_name(index):
        nonlocal editing,draft
        editing=index;draft=settings["names"][index]

    def show_page(name):
        nonlocal page
        page=name

    try:
        while running and (max_frames is None or frames<max_frames):
            frames+=1
            dt=min(.1,clock.tick(60)/1000)
            previous=buttons[:];buttons.clear()
            for event in pg.event.get():
                if event.type==pg.QUIT: running=False
                elif event.type==pg.KEYDOWN:
                    if editing is not None:
                        if event.key==pg.K_RETURN:
                            names=settings["names"][:];names[editing]=draft.strip() or f"Player {editing+1}"
                            set_setting("names",names);editing=None
                        elif event.key==pg.K_ESCAPE: editing=None
                        elif event.key==pg.K_BACKSPACE: draft=draft[:-1]
                        elif len(draft)<16 and getattr(event,"unicode","").isprintable(): draft+=event.unicode
                        continue
                    if event.key==pg.K_ESCAPE:
                        match=None;paused=False;page="games";cup=None
                        for m in motions: m.reset()
                    elif event.key==pg.K_F11: set_setting("fullscreen",not settings["fullscreen"])
                    elif event.key==pg.K_c: toggle_camera()
                    elif event.key==pg.K_p and match:
                        paused=not paused
                        for m in motions:m.reset()
                    elif event.key==pg.K_SPACE: shoot(0)
                    elif event.key==pg.K_RETURN and mode=="split": shoot(1)
                    elif event.key==pg.K_k: calibrate()
                elif event.type==pg.MOUSEBUTTONDOWN and event.button==1:
                    for rect,action in reversed(previous):
                        if rect.collidepoint(event.pos):
                            action();break
            if not running: break
            if camera:
                packet=camera.snapshot()
                now=time.monotonic()
                if packet and packet.error:
                    status=f"Camera stopped: {packet.error}"
                    camera.close();camera=None;camera_enabled=False;visible=set()
                    calibration=None;packet=None
                    for m in motions:m.reset()
                elif packet and now-packet.timestamp<=.45:
                    if packet.sequence!=last_seq:
                        last_seq=packet.sequence
                        visible={p.slot for p in packet.poses}
                        if status.startswith("Starting camera"):
                            status="Camera ready | K to calibrate"
                        if packet.frame is not None and packet.sequence!=preview_sequence:
                            frame=packet.frame
                            rgb=frame[:,:,::-1].copy()
                            preview=pg.image.frombuffer(rgb.tobytes(),(frame.shape[1],frame.shape[0]),"RGB").copy()
                            preview_small=pg.transform.smoothscale(preview,(160,120))
                            preview_large=pg.transform.smoothscale(preview,(400,300))
                            preview_sequence=packet.sequence
                        for slot in range(2):
                            if slot not in visible:motions[slot].lost(packet.timestamp)
                        if calibration:
                            result=calibration.feed(packet.poses,now)
                            if result is not None:
                                for slot,neutral in result.items():
                                    motions[slot].neutral=neutral
                                    motions[slot].reset()
                                status="Calibration complete" if result else "Calibration failed: stay still and visible, then retry"
                                calibration=None
                        elif match and not paused and not match.finished:
                            for p in packet.poses:
                                slot=p.slot
                                player=slot if mode=="split" else match.turn
                                if player in match.shots or (mode=="cpu" and player==1):
                                    motions[slot].reset();continue
                                a,fired=motions[slot].update(*p.relative,packet.timestamp,SPORTS[game].kind,p.scale)
                                aim[slot]=a
                                if fired is not None:
                                    power[slot]=fired
                                    shoot(slot)
                else:
                    visible=set()
                    for m in motions:m.lost(now)
                if calibration and now-calibration.started>2.:
                    status="Calibration timed out: check camera visibility"
                    calibration=None
            if match and not paused and not match.finished:
                keys=pg.key.get_pressed()
                if not camera or not visible:
                    for i,controls in enumerate(((pg.K_LEFT,pg.K_RIGHT,pg.K_DOWN,pg.K_UP),(pg.K_a,pg.K_d,pg.K_s,pg.K_w))):
                        l,r,d,u=controls
                        aim[i]=clamp(aim[i]+(int(keys[r])-int(keys[l]))*dt*.65)
                        power[i]=clamp(power[i]+(int(keys[u])-int(keys[d]))*dt*.65,.05,1)
                before=match.attempts[:]
                match.update(dt)
                if before!=match.attempts and settings["sound"]: effects.play("score")
            if match and match.finished and not recorded:
                recorded=True
                if cup: cup.award(match.scores,match.rounds)
                if settings["sound"]: effects.play("win")
                try: save_match(game,match.scores);recent=read_history()
                except OSError: status="Could not save scores"
            window.fill(BG)
            say("ARGUS PLAY",30,20,32)
            say("F11 Fullscreen  |  C Camera  |  Esc Menu",720,32,16,MUTED)
            pg.draw.line(window,(43,68,87),(30,76),(1170,76),2)
            if match is None:
                for i,(title,name) in enumerate((("Sports","games"),("Settings","settings"),("Statistics","stats"),("Players","players"))):
                    button(title,(30+i*150,90,140,43),lambda n=name:show_page(n),page==name)
                if page=="games":
                    say("Choose your sport",30,151,32)
                    for i,(name,spec) in enumerate(SPORTS.items()):
                        col,row=i%5,i//5
                        bx=30+col*230;by=205+row*102
                        button(spec.name,(bx,by,215,90),lambda n=name:select_game(n),game==name)
                        pg.draw.rect(window,spec.palette,(bx+12,by+77,191,4),border_radius=2)
                        if fonts[20].size(spec.name)[0]<115:
                            draw_arena(pg,window,(bx+132,by+10,70,60),name,.5,.5)
                    say("Game mode",30,418,24)
                    for i,(key,label) in enumerate(MODES.items()):
                        button(label,(30+i*190,456,180,48),lambda n=key:select_mode(n),mode==key)
                    button("Start game",(30,530,220,60),start,True)
                    button("Toggle camera",(270,530,205,60),toggle_camera)
                    button("Calibrate",(490,530,155,60),calibrate)
                    button("Sports Cup",(665,530,190,60),start_cup)
                    say(SPORTS[game].gesture,30,610,20,MUTED)
                    if mode=="split": say("Stand in separate camera halves; keyboard: arrows/Space and WASD/Enter.",30,646,16,MUTED)
                elif page=="settings":
                    say("Settings",30,155,32)
                    options=[("Fullscreen","fullscreen",not settings["fullscreen"]),("Hand: "+("Left" if settings["left"] else "Right"),"left",not settings["left"]),("Camera "+str(settings["camera"]),"camera",(settings["camera"]+1)%5),("Rounds "+str(settings["rounds"]),"rounds",{3:5,5:10,10:3}[settings["rounds"]]),("CPU "+settings["difficulty"],"difficulty",{"easy":"normal","normal":"hard","hard":"easy"}[settings["difficulty"]]),("Sound: "+("On" if settings["sound"] else "Off"),"sound",not settings["sound"])]
                    for i,(label,key,value) in enumerate(options):
                        button(label,(30,215+i*68,320,54),lambda k=key,v=value:set_setting(k,v))
                    button("Camera on/off",(420,215,200,54),toggle_camera)
                    button("Calibrate",(420,283,200,54),calibrate)
                    button("Camera: "+settings["camera_quality"],(420,351,235,54),lambda:set_setting("camera_quality","fast" if settings["camera_quality"]=="balanced" else "balanced"))
                    button("Sensitivity: "+settings["sensitivity"],(420,419,235,54),lambda:set_setting("sensitivity",{"low":"normal","normal":"high","high":"low"}[settings["sensitivity"]]))
                    if camera and packet:
                        say(f"{packet.fps:.0f} FPS | {len(visible)} tracked",750,530,20,MUTED)
                        say(f"Frame age: {max(0,(time.monotonic()-packet.timestamp)*1000):.0f} ms",750,560,16,MUTED)
                elif page=="players":
                    say("Local player names",30,150,32)
                    for i,name in enumerate(settings["names"]):
                        button(name,(30,215+i*72,340,54),lambda n=i:edit_name(n))
                    button("Change accent",(420,215,220,54),lambda:set_setting("theme",(settings["theme"]+1)%len(PALETTES)))
                    if editing is not None:
                        say("Type a name, Enter to save, Esc to cancel",30,535,20,MUTED)
                        say(draft+"|",30,575,32)
                else:
                    say("Match history",30,150,32)
                    summary=summarize(recent)
                    say(f"Completed matches: {summary['matches']}",630,150,24)
                    say("Personal bests",630,190,24)
                    for i,(sport,score) in enumerate(summary["best"].items()):
                        say(f"{sport.title()}  {score}",630,225+i*29,20,MUTED)
                    say("Achievements",630,535,24)
                    for i,a in enumerate(summary["achievements"]):
                        say(a,630,570+i*28,20,MUTED)
                    for i,item in enumerate(reversed(recent[-12:])):
                        if isinstance(item,dict):
                            say(str(item.get("game","")).title()+"   "+str(item.get("scores",[])),30,205+i*36,20,MUTED)
                    if not recent:say("Complete a match to see results.",30,220,20,MUTED)
                if camera and preview_small is not None:
                    if page=="settings":
                        window.blit(preview_large,(750,215))
                    elif page=="games":
                        window.blit(preview_small,(1000,520))
                say(status[:100],30,713,16,MUTED)
            else:
                say(SPORTS[game].name,30,93,48)
                say("Paused" if paused else ("Match complete" if match.finished else MODES[mode]),30,151,20,MUTED)
                if cup: say(f"Cup {min(cup.index+1,len(cup.sports))}/{len(cup.sports)} | Total {cup.totals}",650,151,20,MUTED)
                for i,score in enumerate(match.scores):
                    name=name_for(settings["names"],i,mode)[:12]
                    say(f"{name}  {score} pts  /  {match.attempts[i]} shots",30+i*285,187,20,WHITE if i==match.turn or mode=="split" else MUTED)
                slots=2 if mode=="split" else 1
                for i in range(slots):
                    player=i if slots==2 else match.turn
                    rect=(30+i*575,230,560 if slots==2 else 1140,350)
                    draw_arena(pg,window,rect,game,match.target(player),aim[i],match.shots.get(player),match.clock)
                    if slots==2:say(f"Player {i+1}",rect[0]+12,rect[1]+12,20)
                    say(f"Aim {aim[i]*100:.0f}%  |  Power {power[i]*100:.0f}% ",rect[0],590,20)
                    pg.draw.rect(window,PANEL,(rect[0],625,220,10),border_radius=4)
                    pg.draw.rect(window,ACCENT,(rect[0],625,int(220*power[i]),10),border_radius=4)
                    if SPORTS[game].kind in ("court","ring"):
                        say(f"Timing {timing_quality(game,match.clock)*100:.0f}%",rect[0]+240,590,16,MUTED)
                    if not match.finished:button("Shoot",(rect[0]+rect[2]-120,623,110,48),lambda n=i:shoot(n),True)
                if match.finished:
                    result=f"Score: {match.scores[0]}" if len(match.scores)==1 else ("Draw" if len(match.winner)>1 else f"{name_for(settings['names'],match.winner[0],mode)} wins")
                    say(result,30,657,32)
                    if cup:
                        if cup.finished: say(f"Cup totals {cup.totals}",450,660,24)
                        button("Finish cup" if cup.finished else "Next sport",(980,660,190,48),next_cup,True)
                    else: button("Play again",(980,660,190,48),start,True)
                else:
                    say(match.last_result or SPORTS[game].gesture,30,670,20,MUTED)
                    say("P pause  |  K calibrate  |  Space shoot",650,715,16,MUTED)
                if camera and packet and preview_small is not None:
                    window.blit(preview_small,(1000,245))
                    say(f"Tracking {len(visible)}/{slots} | {packet.fps:.0f} FPS",995,369,16,MUTED)
                say(status[:85],30,715,16,MUTED)
            pg.display.flip()
    finally:
        if camera: camera.close()
        if retiring: retiring.close()
        pg.quit()

if __name__=="__main__":
    import os,sys
    if "--pose-smoke-test" in sys.argv:
        import cv2
        import mediapipe as mp
        import numpy as np
        frame=np.zeros((480,640,3),dtype=np.uint8)
        with mp.solutions.pose.Pose(model_complexity=1) as model:
            result=model.process(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB))
            assert result is not None
    elif "--smoke-test" in sys.argv:
        os.environ["SDL_VIDEODRIVER"]="dummy"
        os.environ["SDL_AUDIODRIVER"]="dummy"
        main(max_frames=5)
    else:
        main()
