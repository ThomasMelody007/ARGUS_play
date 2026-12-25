"""Latest-frame worker: camera capture and inference never block the game loop."""
from dataclasses import dataclass
from threading import Event,Lock,Thread
import time

@dataclass(frozen=True)
class CameraPacket:
    sequence: int
    timestamp: float
    poses: tuple
    frame: object = None
    fps: float = 0.
    error: str = ""

class CameraWorker:
    def __init__(self,index=0,split=False,left=False,foot=False,quality="balanced",factory=None):
        if factory is None:
            from argus_play.tracking import CameraTracker
            factory=CameraTracker
        self._stop=Event()
        self._lock=Lock()
        self._packet=None
        self._thread=Thread(target=self._run,args=(factory,index,split,left,foot,quality),daemon=True,name="ARGUS camera")
        self._thread.start()

    def _publish(self,packet):
        with self._lock:
            self._packet=packet

    def snapshot(self):
        with self._lock:
            return self._packet

    @property
    def last_frame(self):
        packet=self.snapshot()
        return packet.frame if packet else None

    def _run(self,factory,index,split,left,foot,quality):
        tracker=None
        seq=0
        last=0.
        fps=0.
        try:
            tracker=factory(index,split,left,foot,quality)
            while not self._stop.is_set():
                poses=tracker.read()
                now=time.monotonic()
                delta=now-last
                if last and delta>0:
                    fps=.85*fps+.15/delta if fps else 1/delta
                last=now
                seq+=1
                stamp=getattr(tracker,"last_capture",now) if poses else now
                self._publish(CameraPacket(seq,stamp,tuple(poses),tracker.last_frame,fps))
                # Capture generally blocks at camera rate; avoid busy looping on failed reads.
                self._stop.wait(.005 if poses else .02)
        except Exception as exc:
            if not self._stop.is_set():
                self._publish(CameraPacket(seq+1,time.monotonic(),(),error=str(exc)))
        finally:
            if tracker:
                tracker.close()

    def close(self):
        self._stop.set()
        self._thread.join(.4)
        return not self._thread.is_alive()
