import pygame as pg
from .config import *
from niveles import points_for
from .player import Player
from .puzzles import FloorOne, MESSAGES
from pathlib import Path
import random

class Game:
    def __init__(self):
        pg.init(); self.window=pg.display.set_mode((WIDTH,HEIGHT),pg.RESIZABLE)
        pg.display.set_caption('Yaku Polar | Camila Mora Pineda')
        self.screen=pg.Surface((WIDTH,HEIGHT)); self.clock=pg.time.Clock()
        self.font=pg.font.Font(None,28); self.big=pg.font.Font(None,48)
        self.running=True; self.scene='menu'; self.reset()
    def reset(self):
        self.player=Player(); self.camera=0; self.floor=FloorOne(); self.order=[]
        self.photo_order=random.sample(range(4),4); self.timer=None; self.notice=''; self.notice_time=0
        self.reveal_time=0; self.reveal_index=None; self.buttons=[]
        self.points=points_for(1)
    def text(self,s,x,y,color=(230,232,235),big=False):
        self.screen.blit((self.big if big else self.font).render(s,True,color),(x,y))
    def tell(self,s): self.notice=s; self.notice_time=4
    def button(self,label,x,y,w,action):
        r=pg.Rect(x,y,w,48); pg.draw.rect(self.screen,(55,31,39),r); pg.draw.rect(self.screen,(180,53,65),r,2); self.text(label,x+12,y+12); self.buttons.append((r,action))
    def near(self): return min(self.points,key=lambda p:abs(p[0]-self.player.pos.x))
    def interact(self):
        x,label=self.near()
        if abs(x-self.player.pos.x)>110: return
        if label=='Tablero':
            for clue in ('1987 + 36 = ?','2 = círculo','0 = cuadrado','2 = triángulo','3 = rombo'):
                if clue not in self.floor.clues:self.floor.clues.append(clue)
            self.tell('Equivalencias guardadas en el registro.')
        elif label=='Terminal': self.scene='symbols'; self.order=[]
        elif label=='Elixir': self.floor.elixir=True; self.tell('Elixir guardado en el inventario.')
        elif label.startswith('Marca'):
            self.tell('Abre el inventario y aplica el elixir sobre la marca.')
        elif label=='Vigilancia':
            if self.floor.symbols and self.floor.elixir and len(self.floor.revealed)==2: self.scene='photos'; self.order=[]
            else: self.tell('Completa la terminal y revela ambas inscripciones.')
        elif label=='Acceso piso 2':
            if self.floor.photos: self.scene='complete'
            else: self.tell('Acceso bloqueado.')
        else:
            if label not in self.floor.clues: self.floor.clues.append(label)
            self.tell(label)
    def apply(self):
        x,label=self.near()
        self.scene='play'
        if abs(x-self.player.pos.x)<=110 and label in ('Marca A','Marca B'):
            self.reveal_index=int(label=='Marca B'); self.reveal_time=2
        else: self.tell('El elixir no produce ningún efecto aquí.')
    def choose(self,i):
        if i not in self.order: self.order.append(i)
    def validate(self):
        if self.scene=='symbols':
            if self.floor.solve_symbols(self.order): self.scene='play'; self.tell('Terminal desbloqueada.')
            else: self.tell('Secuencia incorrecta. Intenta nuevamente.'); self.order=[]
        elif self.floor.solve_photos(self.order):
            self.scene='dialogue'; self.timer=900
        else: self.tell('Orden incorrecto. Intenta nuevamente.'); self.order=[]
    def events(self):
        for e in pg.event.get():
            if e.type==pg.QUIT: self.running=False
            if e.type==pg.MOUSEBUTTONDOWN and e.button==1:
                w,h=self.window.get_size(); s=min(w/WIDTH,h/HEIGHT); p=((e.pos[0]-(w-WIDTH*s)/2)/s,(e.pos[1]-(h-HEIGHT*s)/2)/s)
                for r,a in self.buttons:
                    if r.collidepoint(p): a(); break
            if e.type!=pg.KEYDOWN: continue
            if e.key==pg.K_ESCAPE:
                if self.scene=='play': self.scene='pause'
                elif self.scene in ('pause','inventory','clues','symbols','photos'): self.scene='play'
            elif e.key==pg.K_RETURN and self.scene=='menu': self.start()
            elif e.key==pg.K_e and self.scene=='play': self.interact()
            elif e.key==pg.K_TAB and self.scene in ('play','inventory'): self.scene='inventory' if self.scene=='play' else 'play'
            elif e.key==pg.K_t and self.scene in ('play','clues'): self.scene='clues' if self.scene=='play' else 'play'
            elif e.key==pg.K_SPACE and self.scene=='dialogue': self.scene='play'
    def start(self): self.reset(); self.scene='play'
    def update(self,dt):
        if self.scene=='play':
            self.player.update(dt,[]); self.camera=round(max(0,min(WORLD_WIDTH-WIDTH,self.player.pos.x-WIDTH/2)))
            if self.reveal_time>0:
                self.reveal_time-=dt
                if self.reveal_time<=0 and self.floor.reveal(self.reveal_index): self.tell(MESSAGES[self.reveal_index])
        if self.timer is not None and self.scene in ('play','inventory','clues','symbols','photos'):
            self.timer=max(0,self.timer-dt)
            if self.timer==0: self.scene='defeat'
        self.notice_time=max(0,self.notice_time-dt)
    def draw(self):
        """La campaña concreta implementa la presentación completa."""
        raise NotImplementedError
    def run(self):
        try:
            while self.running:
                dt=min(self.clock.tick(FPS)/1000,.05); self.events(); self.update(dt); self.draw()
        finally: pg.quit()
