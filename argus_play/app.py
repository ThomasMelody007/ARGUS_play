"""ARGUS Play sports arcade, original local multiplayer game."""
import time
from argus_play.arena import SPORTS, clamp, timing_quality
from argus_play.session import Session
from argus_play.motion import Motion
from argus_play.sport_action import SportAction
from argus_play.diagnostics import tracking_status
from argus_play.camera_worker import CameraWorker
from argus_play.calibration import Calibration
from argus_play.action_ai import GestureLibrary,Recognizer,Demonstration,profile_key,MIN_EXAMPLES
from argus_play.graphics import Graphics
from argus_play.settings import load_settings,save_settings,player_left
from argus_play.tracking import select_hand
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
    pg.display.set_caption("ARGUS Play | Sports Arena 3D")
    graphics=Graphics(pg,settings["graphics"])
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
    library=GestureLibrary();recognizers=[Recognizer(),Recognizer()]
    smart=[SportAction(),SportAction()];probe=SportAction();probe_ai=Recognizer();probe_hit=-100.;probe_power=0.
    demo=None;demo_key=None;training_player=0
    preview_sequence=-1;preview=None;preview_small=None;preview_large=None
    camera_enabled=False
    cup=None
    visible=set();active_poses=()
    paused=False;page="games";buttons=[];frames=0;recorded=False
    editing=None;draft=""
    recent=read_history()
    running=True
    camera_style="player"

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
            graphics.set_quality(settings["graphics"])
            window=pg.display.set_mode((W,H),pg.SCALED|(pg.FULLSCREEN if value else 0))
        if key=="graphics":graphics.set_quality(value)
        if key in ("smart_motion","action_ai","sensitivity"):
            for model in (*recognizers,*smart,probe,probe_ai):model.reset()
        if key=="sensitivity":
            for m in motions: m.sensitivity={"low":.75,"normal":1.,"high":1.3}[value];m.reset()
        if camera and key in ("camera","left","camera_quality"):
            restart_camera()

    def restart_camera():
        nonlocal camera,camera_enabled,status,visible,packet,last_seq,calibration,retiring,preview_sequence,preview,preview_small,preview_large,demo,active_poses
        if camera:
            if not camera.close(): retiring=camera
            camera=None
        packet=None;last_seq=0;calibration=None;demo=None
        for model in (*recognizers,*smart,probe,probe_ai):model.reset()
        preview_sequence=-1;preview=preview_small=preview_large=None
        visible=set();active_poses=()
        for m in motions: m.reset();m.neutral=0.;m.neutral_scale=None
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
        nonlocal match,paused,recorded,status,game,demo
        demo=None
        for model in (*recognizers,*smart,probe,probe_ai):model.reset()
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

    def start_challenge():
        nonlocal cup,mode
        cup=None;mode="challenge"
        if camera:restart_camera()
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
                recognizers[control].reset();smart[control].reset()
                if settings["sound"]: effects.play("shot")

    def calibrate():
        nonlocal status,calibration,demo
        demo=None
        if camera:
            calibration=Calibration(range(2 if mode=="split" else 1),time.monotonic())
            for m in motions:m.reset()
            for model in (*recognizers,*smart,probe,probe_ai):model.reset()
            status="Hold a comfortable neutral pose for one second"
        else: status="Enable camera first"

    def hand_for(player):
        return player_left(settings,player)

    def player_for(slot):
        if mode=="split":return slot
        if match:return match.turn
        return training_player if page=="motion" else 0

    def cycle_hand(player):
        hands=settings["hands"][:]
        hands[player]={"default":"left","left":"right","right":"default"}[hands[player]]
        set_setting("hands",hands)
        for model in (*recognizers,*smart,probe,probe_ai):model.reset()
        for motion in motions:motion.reset();motion.neutral=0.;motion.neutral_scale=None

    def select_training_player(value):
        nonlocal training_player,demo,probe_hit
        probe_hit=-100.;training_player=value
        demo=None;probe.reset();probe_ai.reset()

    def start_demo():
        nonlocal demo,demo_key,status,calibration
        if not camera:
            status="Enable camera before recording a gesture"
            return
        if mode=="split" and training_player>=2:
            status="Select Player 1 or 2 in simultaneous mode"
            return
        calibration=None
        demo_key=profile_key(game,hand_for(training_player),training_player)
        demo=Demonstration(time.monotonic(),training_player if mode=="split" else 0)
        status="Get ready: perform one complete gesture when recording starts"

    def clear_demo():
        nonlocal status,demo
        demo=None
        try:
            library.clear(profile_key(game,hand_for(training_player),training_player))
            status="Learned examples cleared for this player and sport"
        except OSError:status="Could not update saved gesture examples"

    def edit_name(index):
        nonlocal editing,draft
        editing=index;draft=settings["names"][index]

    def show_page(name):
        nonlocal page,demo,probe_hit
        probe_hit=-100.;page=name
        probe.reset();probe_ai.reset()
        if name!="motion":demo=None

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
                        match=None;paused=False;page="games";cup=None;demo=None
                        for m in motions: m.reset()
                        for model in (*recognizers,*smart,probe,probe_ai):model.reset()
                    elif event.key==pg.K_v and match:camera_style="broadcast" if camera_style=="player" else "player"
                    elif event.key==pg.K_F11: set_setting("fullscreen",not settings["fullscreen"])
                    elif event.key==pg.K_c: toggle_camera()
                    elif event.key==pg.K_p and match:
                        paused=not paused
                        for m in motions:m.reset()
                        for model in (*recognizers,*smart,probe,probe_ai):model.reset()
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
                    active_poses=()
                    camera.close();camera=None;camera_enabled=False;visible=set()
                    calibration=None;packet=None;demo=None
                    for m in motions:m.reset()
                    for model in (*recognizers,*smart,probe,probe_ai):model.reset()
                elif packet and -.05<=now-packet.timestamp<=.45:
                    if packet.sequence!=last_seq:
                        last_seq=packet.sequence
                        active_poses=tuple(q for p in packet.poses if (q:=select_hand(p,hand_for(player_for(p.slot)))) is not None)
                        visible={p.slot for p in active_poses}
                        if status.startswith("Starting camera"):
                            status="Camera ready | K to calibrate"
                        if packet.frame is not None and packet.sequence!=preview_sequence and (match is None or settings["game_preview"]):
                            frame=packet.frame
                            rgb=frame[:,:,::-1].copy()
                            preview=pg.image.frombuffer(rgb.tobytes(),(frame.shape[1],frame.shape[0]),"RGB").copy()
                            preview_small=pg.transform.smoothscale(preview,(160,120))
                            preview_large=pg.transform.smoothscale(preview,(400,300))
                            preview_sequence=packet.sequence
                        for slot in range(2):
                            if slot not in visible:
                                motions[slot].lost(packet.timestamp)
                                recognizers[slot].reset();smart[slot].reset()
                        if calibration:
                            result=calibration.feed(active_poses,now)
                            if result is not None:
                                for slot,neutral in result.items():
                                    motions[slot].neutral=neutral
                                    motions[slot].neutral_scale=calibration.scales.get(slot)
                                    motions[slot].reset()
                                status="Calibration complete" if result else "Calibration failed: stay still and visible, then retry"
                                calibration=None
                        elif demo:
                            done,template=demo.feed(active_poses,packet.timestamp)
                            if done:
                                if template is not None:
                                    try:
                                        library.add(demo_key,template)
                                        count=len(library.examples(demo_key))
                                        status=f"Example saved ({count}/{MIN_EXAMPLES} needed)" if count<MIN_EXAMPLES else "Learned gesture ready"
                                    except OSError:status="Could not save gesture profile"
                                else:status="Example rejected: keep the limb visible and perform a complete movement"
                                demo=None
                        elif page=="motion" and match is None:
                            p=next((p for p in active_poses if p.slot==(training_player if mode=="split" else 0)),None)
                            if p is None:probe.reset();probe_ai.reset()
                            else:
                                key=profile_key(game,hand_for(training_player),training_player)
                                examples=library.examples(key)
                                if settings["action_ai"] and len(examples)>=MIN_EXAMPLES:
                                    result=probe_ai.update(key,p,packet.timestamp,examples)
                                else:
                                    result=probe.update(game,p,packet.timestamp,sensitivity=motions[0].sensitivity)
                                if result is not None:probe_hit=now;probe_power=result
                        elif match and not paused and not match.finished:
                            for p in active_poses:
                                slot=p.slot
                                player=slot if mode=="split" else match.turn
                                if player in match.shots or (mode=="cpu" and player==1):
                                    motions[slot].reset();recognizers[slot].reset();smart[slot].reset();continue
                                a,fired=motions[slot].update(*p.relative,packet.timestamp,SPORTS[game].kind,p.scale)
                                if smart[slot].start is None:aim[slot]=a
                                key=profile_key(game,hand_for(player),player)
                                examples=library.examples(key)
                                if settings["action_ai"] and len(examples)>=MIN_EXAMPLES:
                                    fired=recognizers[slot].update(key,p,packet.timestamp,examples)
                                    smart[slot].reset()
                                elif settings["smart_motion"]:
                                    recognizers[slot].reset()
                                    fired=smart[slot].update(game,p,packet.timestamp,aim[slot],motions[slot].sensitivity)
                                    if smart[slot].start is not None or fired is not None:aim[slot]=smart[slot].locked_aim
                                else:recognizers[slot].reset();smart[slot].reset()
                                if fired is not None:
                                    power[slot]=fired
                                    shoot(slot)
                else:
                    visible=set();active_poses=()
                    for m in motions:m.lost(now)
                    for model in (*recognizers,*smart,probe,probe_ai):model.reset()
                if demo and now-demo.started>demo.countdown+demo.duration+1:
                    demo=None;status="Recording timed out: check camera visibility"
                if calibration and now-calibration.started>2.:
                    status="Calibration timed out: check camera visibility"
                    calibration=None
            if match and not paused and not match.finished:
                keys=pg.key.get_pressed()
                if not camera or len(visible)<(2 if mode=="split" else 1):
                    for i,controls in enumerate(((pg.K_LEFT,pg.K_RIGHT,pg.K_DOWN,pg.K_UP),(pg.K_a,pg.K_d,pg.K_s,pg.K_w))):
                        if camera and i in visible:continue
                        l,r,d,u=controls
                        aim[i]=clamp(aim[i]+(int(keys[r])-int(keys[l]))*dt*.65)
                        power[i]=clamp(power[i]+(int(keys[u])-int(keys[d]))*dt*.65,.05,1)
                before=match.attempts[:];old_turn=match.turn
                match.update(dt)
                if old_turn!=match.turn:
                    motions[0].reset();motions[0].neutral=0.;motions[0].neutral_scale=None
                    smart[0].reset();recognizers[0].reset()
                if before!=match.attempts and settings["sound"]: effects.play("score")
            if match and match.finished and not recorded:
                recorded=True
                if cup: cup.award(match.scores,match.rounds)
                if settings["sound"]: effects.play("win")
                try:
                    save_match(game,match.scores,mode="challenge" if mode=="challenge" else None);recent=read_history()
                except OSError: status="Could not save scores"
            window.fill(BG)
            say("ARGUS PLAY",30,20,32)
            say("F11 Fullscreen  |  C Camera  |  Esc Menu",720,32,16,MUTED)
            pg.draw.line(window,(43,68,87),(30,76),(1170,76),2)
            if match is None:
                for i,(title,name) in enumerate((("Sports","games"),("Settings","settings"),("Statistics","stats"),("Players","players"),("Motion AI","motion"))):
                    button(title,(30+i*150,90,140,43),lambda n=name:show_page(n),page==name)
                if page=="games":
                    say("Choose your sport",30,151,32)
                    for i,(name,spec) in enumerate(SPORTS.items()):
                        col,row=i%5,i//5
                        bx=30+col*230;by=205+row*102
                        button(spec.name,(bx,by,215,90),lambda n=name:select_game(n),game==name)
                        pg.draw.rect(window,spec.palette,(bx+12,by+77,191,4),border_radius=2)
                        if fonts[20].size(spec.name)[0]<115:
                            graphics.draw(window,(bx+132,by+10,70,60),name,.5,.5)
                    say("Game mode",30,418,24)
                    for i,(key,label) in enumerate(MODES.items()):
                        button(label,(30+i*190,456,180,48),lambda n=key:select_mode(n),mode==key)
                    button("Start game",(30,530,220,60),start,True)
                    button("Toggle camera",(270,530,205,60),toggle_camera)
                    button("Calibrate",(490,530,155,60),calibrate)
                    button("Sports Cup",(665,530,190,60),start_cup)
                    button("Challenge",(865,530,130,60),start_challenge,mode=="challenge")
                    say(SPORTS[game].gesture,30,610,20,MUTED)
                    if mode=="split": say("Stand in separate camera halves; keyboard: arrows/Space and WASD/Enter.",30,646,16,MUTED)
                elif page=="settings":
                    say("Settings",30,155,32)
                    options=[("Fullscreen","fullscreen",not settings["fullscreen"]),("Hand: "+("Left" if settings["left"] else "Right"),"left",not settings["left"]),("Camera "+str(settings["camera"]),"camera",(settings["camera"]+1)%5),("Rounds "+str(settings["rounds"]),"rounds",{3:5,5:10,10:3}[settings["rounds"]]),("CPU "+settings["difficulty"],"difficulty",{"easy":"normal","normal":"hard","hard":"easy"}[settings["difficulty"]]),("Sound: "+("On" if settings["sound"] else "Off"),"sound",not settings["sound"])]
                    for i,(label,key,value) in enumerate(options):
                        button(label,(30,215+i*68,320,54),lambda k=key,v=value:set_setting(k,v))
                    button("Camera on/off",(420,215,200,54),toggle_camera)
                    button("Calibrate",(420,283,200,54),calibrate)
                    button("Camera: "+settings["camera_quality"],(420,351,235,54),lambda:set_setting("camera_quality",{"balanced":"detail","detail":"fast","fast":"balanced"}[settings["camera_quality"]]))
                    button("Sensitivity: "+settings["sensitivity"],(420,419,235,54),lambda:set_setting("sensitivity",{"low":"normal","normal":"high","high":"low"}[settings["sensitivity"]]))
                    button("Game preview: "+("On" if settings["game_preview"] else "Off"),(420,487,235,54),lambda:set_setting("game_preview",not settings["game_preview"]))
                    button("Graphics: "+settings["graphics"].title(),(420,555,235,54),lambda:set_setting("graphics",{"high":"balanced","balanced":"fast","fast":"compatibility","compatibility":"high"}[settings["graphics"]]))
                    say(graphics.label,420,620,16,MUTED)
                    if camera and packet:
                        say(f"{packet.fps:.0f} FPS | {len(visible)} tracked",750,530,20,MUTED)
                        say(f"Frame age: {max(0,(time.monotonic()-packet.timestamp)*1000):.0f} ms",750,560,16,MUTED)
                elif page=="motion":
                    say("Motion AI",30,150,32)
                    say(f"Selected sport: {SPORTS[game].name}",30,195,24)
                    say("Hand: "+("Left" if hand_for(training_player) else "Right")+" · Change in Players.",30,230,16,MUTED)
                    for i in range(4):
                        button(settings["names"][i],(30+i*170,270,160,46),lambda n=i:select_training_player(n),training_player==i)
                    count=len(library.examples(profile_key(game,hand_for(training_player),training_player)))
                    say(f"Learned examples: {count} / {MIN_EXAMPLES} required",30,335,24)
                    say("Record three complete gestures, including the starting and finishing poses.",30,374,20,MUTED)
                    button("Record gesture",(30,420,205,55),start_demo,True)
                    button("Clear examples",(250,420,190,55),clear_demo)
                    button("Camera on/off",(455,420,190,55),toggle_camera)
                    button("Learned AI: "+("On" if settings["action_ai"] else "Off"),(30,490,220,55),lambda:set_setting("action_ai",not settings["action_ai"]))
                    button("Smart motion: "+("On" if settings["smart_motion"] else "Off"),(265,490,230,55),lambda:set_setting("smart_motion",not settings["smart_motion"]))
                    if demo:
                        elapsed=time.monotonic()-demo.started
                        label=f"Get ready: {max(1,int(demo.countdown-elapsed)+1)}" if elapsed<demo.countdown else f"Recording: {max(0,demo.countdown+demo.duration-elapsed):.1f}s"
                        say(label,30,565,32)
                    else:
                        learned=settings["action_ai"] and count>=MIN_EXAMPLES
                        live_label="Gesture recognised! Power "+str(round(probe_power*100))+"%" if time.monotonic()-probe_hit<1.5 else ("Learned match: "+str(round(probe_ai.confidence*100))+"%" if learned else (probe.phase if settings["smart_motion"] else "Smart preview (classic gameplay enabled)"))
                        say(live_label if camera else "Enable camera to test gestures here.",30,565,24,WHITE)
                        if camera:
                            progress=probe_ai.confidence if learned else probe.progress
                            pg.draw.rect(window,PANEL,(30,600,320,8),border_radius=4)
                            pg.draw.rect(window,ACCENT,(30,600,int(320*progress),8),border_radius=4)
                    say(SPORTS[game].gesture,30,610,20,MUTED)
                elif page=="players":
                    say("Local player names",30,150,32)
                    for i,name in enumerate(settings["names"]):
                        button(name,(30,215+i*72,340,54),lambda n=i:edit_name(n))
                        button("Hand: "+settings["hands"][i].title(),(420,215+i*72,225,54),lambda n=i:cycle_hand(n))
                    button("Change accent",(700,215,220,54),lambda:set_setting("theme",(settings["theme"]+1)%len(PALETTES)))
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
                    for i,item in enumerate(reversed(recent[-8:])):
                        if isinstance(item,dict):
                            say(str(item.get("game","")).title()+(" Challenge" if item.get("mode")=="challenge" else "")+"   "+str(item.get("scores",[])),30,205+i*36,20,MUTED)
                    if not recent:say("Complete a match to see results.",30,220,20,MUTED)
                    say("Challenge records",30,520,24)
                    for i,(sport,score) in enumerate(sorted(summary["challenge_best"].items())):
                        say(f"{sport.title()} · {score}",30+(i%2)*290,555+(i//2)*28,16,MUTED)
                if camera and preview_small is not None:
                    if page in ("settings","motion"):
                        window.blit(preview_large,(750,215))
                        if packet:
                            for slot in range(2 if mode=="split" else 1):
                                p=next((p for p in active_poses if p.slot==slot),None)
                                q=tracking_status(p,packet.fps,time.monotonic()-packet.timestamp,game=="football")
                                say(f"P{slot+1}: {q.label}",750,585+slot*24,16,q.color)
                    elif page=="games":
                        window.blit(preview_small,(1000,520))
                say(status[:100],30,713,16,MUTED)
            else:
                say(SPORTS[game].name,30,83,32)
                say("Paused" if paused else ("Match complete" if match.finished else ("45-second challenge" if mode=="challenge" else MODES[mode])),30,120,20,MUTED)
                if mode=="challenge":
                    say(f"{match.time_left:04.1f}s  |  Best streak {match.best_streaks[0]}",700,115,24,WHITE)
                    pg.draw.rect(window,PANEL,(700,145,460,6),border_radius=3)
                    pg.draw.rect(window,ACCENT,(700,145,int(460*match.time_left/match.challenge_duration),6),border_radius=3)
                elif not match.finished and mode!="split" and not cup:
                    say(f"Up next: {name_for(settings['names'],match.turn,mode)}",700,120,20,WHITE)
                if cup: say(f"Cup {min(cup.index+1,len(cup.sports))}/{len(cup.sports)} | Total {cup.totals}",650,120,20,MUTED)
                for i,score in enumerate(match.scores):
                    name=name_for(settings["names"],i,mode)[:12]
                    say(f"{name}  {score} pts  /  {match.attempts[i]} shots",30+i*285,153,20,WHITE if i==match.turn or mode=="split" else MUTED)
                slots=2 if mode=="split" else 1
                for i in range(slots):
                    player=i if slots==2 else match.turn
                    rect=(30+i*575,188,560 if slots==2 else 1140,468)
                    visual=match.visual_shot(player)
                    graphics.draw(window,rect,game,visual.target if visual else match.target(player),aim[i],visual,match.clock,camera_style)
                    if slots==2:say(f"Player {i+1}",rect[0]+12,rect[1]+12,20)
                    if camera:
                        learned=settings["action_ai"] and len(library.examples(profile_key(game,hand_for(player),player)))>=MIN_EXAMPLES
                        label="Learned AI" if learned else ("Smart motion" if settings["smart_motion"] else "Classic controls")
                        say(label,rect[0]+12,rect[1]+42,16,WHITE)
                        pose=next((p for p in active_poses if p.slot==i),None) if packet else None
                        quality=tracking_status(pose,packet.fps if packet else 0,time.monotonic()-packet.timestamp if packet else 1,game=="football")
                        phase="Shot in flight" if player in match.shots else ("Match gesture" if learned else smart[i].phase if settings["smart_motion"] else "Ready")
                        say(phase if quality.good else quality.label,rect[0]+12,rect[1]+62,16,quality.color)
                    say(f"Aim {aim[i]*100:.0f}%  |  Power {power[i]*100:.0f}% ",rect[0],663,20)
                    pg.draw.rect(window,PANEL,(rect[0],689,220,8),border_radius=4)
                    pg.draw.rect(window,ACCENT,(rect[0],689,int(220*power[i]),8),border_radius=4)
                    if SPORTS[game].kind in ("court","ring"):
                        quality=timing_quality(game,match.clock)
                        say(f"Timing {quality*100:.0f}%",rect[0]+240,663,16,MUTED)
                        pg.draw.rect(window,PANEL,(rect[0]+240,689,160,8),border_radius=5)
                        pg.draw.rect(window,(88,178,117),(rect[0]+304,689,32,8),border_radius=3)
                        marker=rect[0]+240+int((match.clock%2.4)/2.4*158)
                        pg.draw.line(window,WHITE,(marker,685),(marker,701),3)
                    if player in match.last_shots and not match.finished:
                        pts,bonus,_,_,_=match.last_shots[player]
                        say(f"Last +{pts+bonus}  |  Streak {match.streaks[player]}",rect[0],705,16,MUTED)
                    if not match.finished:button("Shoot",(rect[0]+rect[2]-120,663,110,44),lambda n=i:shoot(n),True)
                if match.finished:
                    result=f"Score: {match.scores[0]}" if len(match.scores)==1 else ("Draw" if len(match.winner)>1 else f"{name_for(settings['names'],match.winner[0],mode)} wins")
                    say(result,30,705,24)
                    if cup:
                        if cup.finished: say(f"Cup totals {cup.totals}",450,705,20)
                        button("Finish cup" if cup.finished else "Next sport",(980,705,190,42),next_cup,True)
                    else: button("Play again",(980,705,190,42),start,True)
                else:
                    say(match.last_result or SPORTS[game].gesture,30,737,16,MUTED)
                    say("V view  |  P pause  |  K calibrate  |  Space shoot",650,737,16,MUTED)
                if camera and packet and preview_small is not None and settings["game_preview"]:
                    window.blit(preview_small,(1000,200))
                    say(f"Tracking {len(visible)}/{slots} | {packet.fps:.0f} FPS",995,324,16,MUTED)
                say(graphics.label+" · "+camera_style.title(),800,85,16,MUTED)
            pg.display.flip()
    finally:
        if camera: camera.close()
        if retiring: retiring.close()
        graphics.close()
        pg.quit()

if __name__=="__main__":
    import os,sys
    if "--3d-smoke-test" in sys.argv:
        from argus_play.renderer3d import OpenGLUnavailable
        from argus_play.smoke3d import run_3d_smoke
        try:assert run_3d_smoke()==20
        except OpenGLUnavailable:sys.exit(77)
    elif "--motion-smoke-test" in sys.argv:
        from argus_play.smoke import run_motion_smoke
        assert run_motion_smoke()==30
    elif "--pose-smoke-test" in sys.argv:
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
