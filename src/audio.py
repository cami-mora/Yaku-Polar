"""Audio local: recursos sintetizados y grabación real de ladrido; no requiere servicios ni dependencias adicionales."""
from pathlib import Path
import pygame as pg
import random

class Audio:
    def __init__(self):
        self.music=.55; self.effects=.65; self.track=None; self.sounds={}; self.ready=False
        self.step=0; self.warning=0; self.dialog=None; self.dog_barked=False; self.paw_next=0
        try:
            if not pg.mixer.get_init(): pg.mixer.init()
            self.path=Path(__file__).resolve().parents[1]/'assets'/'audio'
            self.sounds={p.stem:pg.mixer.Sound(str(p)) for p in self.path.glob('*.wav') if p.stem not in ('menu','floor1','floor2','floor3','Huida','Sacrificio','credits')}
            pg.mixer.set_num_channels(max(12,pg.mixer.get_num_channels()))
            pg.mixer.set_reserved(3)
            self.ready=True
            self.transmission=False
        except (pg.error,OSError): pass
    def play(self,name):
        if self.ready and name in self.sounds:
            s=self.sounds[name];s.set_volume(self.effects * (.55 if name.startswith("step") else .45 if name=="pickup" else .65 if name=="door" else .45 if name=="paw" else 1))
            if name=="bark":
                pg.mixer.Channel(0).set_volume(1);pg.mixer.Channel(0).play(s)
            elif name=="radio":
                pg.mixer.Channel(1).set_volume(1);pg.mixer.Channel(1).play(s)
            else:s.play()
    def adjust(self,kind,delta):
        setattr(self,kind,round(max(0,min(1,getattr(self,kind)+delta)),2))
        if self.ready:pg.mixer.music.set_volume(self.music)
    def story_line(self,g):
        if not self.ready:return
        line=g.dialog[0] if g.scene=='story' and g.dialog else None
        if line==self.dialog:return
        self.dialog=line
        self.dog_barked=False; self.paw_next=0
        if line and '¡Lo conseguí, pulguita!' in line:self.play('bark')
        if line and line.startswith('La conexión se corta'):self.play('radio')
    def update(self,g,dt):
        if not self.ready:return
        scene=g.scene
        track='menu' if scene in ('menu','gallery','help') or scene.startswith('profile_') else 'credits' if scene in ('credits','results','about') else g.ending if g.ending else 'floor'+str(g.level)
        line=g.dialog[0] if scene=='story' and g.dialog else None
        transmission=scene=='story' and g.ending=='Sacrificio' and line and not line.startswith(('Cereza escapa','La conexión'))
        transmission=bool(transmission)
        channel=pg.mixer.Channel(2)
        if transmission:
            if not channel.get_busy():
                self.sounds['tension'].set_volume(1)
                channel.play(self.sounds['tension'],loops=-1)
            channel.set_volume(self.music)
        elif self.transmission:channel.stop()
        self.transmission=transmission
        if track!=self.track:
            try:
                pg.mixer.music.load(str(self.path/(track+'.wav')));pg.mixer.music.play(-1,fade_ms=80 if track=="credits" else 400);self.track=track
            except (pg.error,OSError):return
        quiet=scene in ('pause','options','story','document')
        pg.mixer.music.set_volume(self.music*(0 if transmission else .4 if quiet else 1))
        self.step=max(0,self.step-dt);self.warning=max(0,self.warning-dt)
        if scene=='play' and g.player.state in ('WALK','RUN') and g.apply_age<=0 and self.step==0:
            self.play(random.choice(('step','step1','step2','step3')));self.step=.32 if g.player.state=='RUN' else .52
        if g.timer is not None and not g.ending and scene not in ('menu','gallery','help','about','pause','options','story','defeat','credits','results') and not scene.startswith('profile_') and g.timer<=60 and self.warning==0:
            self.play('alarm');self.warning=3 if g.timer<=15 else 8
        self.story_line(g)
        if line and line.startswith('Cereza se acerca'):
            if g.story_age < 1.4 and g.story_age >= self.paw_next:
                self.play('paw');self.paw_next=g.story_age+.23
            if g.story_age >= 1.4 and not self.dog_barked:
                self.play('bark');self.dog_barked=True
