import pygame as pg
import random, copy, json, math
from pathlib import Path
from datetime import datetime
from .game import Game as Base
from .audio import Audio
from .config import *
from .art import image, draw_world, prop
from . import presentation as ui
from .graphics import line, circle
from niveles import points_for
HIDDEN_NOTE="Lo descubriste... Siempre tan inteligente, niña. Sabía que encontrarías la manera. Esta vez no dejaré que todo termine sin haberte dicho la verdad."
SOLVED=[{2,3},{1,2},{1,3},{0,2},{0,2},{1,2},{0,1},{0,1,3},{0,3}]
def connected(board):
    """BFS: recorre puertos recíprocos desde la entrada izquierda."""
    if 3 not in board[0]: return set()
    seen={0}; queue=[0]
    for i in queue:
        for d in board[i]:
            r,c=divmod(i,3); dr,dc=[(-1,0),(0,1),(1,0),(0,-1)][d]; r+=dr;c+=dc
            if 0<=r<3 and 0<=c<3:
                j=r*3+c
                if j not in seen and (d+2)%4 in board[j]: seen.add(j);queue.append(j)
    return seen

def solved(board): return len(connected(board))==9 and 1 in board[2] and 1 in board[5]
class Game(Base):
    def reset(self):
        super().reset(); self.level=1;self.done=set();self.items=set();self.route=None;self.valves=[False,True,False];self.frames=[1,7,3];self.controls=[0,0,0];self.boost=0;self.errors=0;self.cal=False;self.hits=0;self.phase=0;self.zone=.55;self.board=[];self.met=False
        for ports in SOLVED:
            k=random.randrange(4);self.board.append({(d+k)%4 for d in ports})
        if solved(self.board): self.board[0]={ (d+1)%4 for d in self.board[0] }
        self.dialog=[];self.after='play';self.ending=None;self.checkpoint=None;self.secrets=set();self.pending=None;self.recorded=False;self.room=None;self.gallery_index=0;self.overlay_return="play";self.scroll=0;self.selected_item=None;self.clue_levels={};self.doc_return="play";self.cal_hint=False;self.graduation_reaction=False;self.notes_reaction=False;self.note_age=0;self.story_age=0;self.mark_c=False;self.apply_age=0
    def __init__(self):
        super().__init__();self.audio=Audio();pg.display.set_caption('Yaku Polar v1.1.0 | Camila Mora Pineda')
    def say(self,lines,after='play'):
        self.story_age=0;self.dialog=list(lines);self.after=after;self.scene='story';self.audio.story_line(self)
    def advance(self):
        if self.dialog and self.dialog[0].startswith('Cereza se acerca') and self.story_age<2.1:return
        if self.dialog and self.dialog[0].startswith('La conexión se corta') and self.story_age<1.4:return
        if self.dialog and '¡Lo conseguí, pulguita!' in self.dialog[0] and self.story_age<.7:return
        self.story_age=0
        if self.dialog: self.dialog.pop(0)
        if not self.dialog: self.scene=self.after
        self.audio.story_line(self)
    def enter(self,n):
        self.audio.play("door");self.room=None;self.level=n;self.player.pos.x=180;self.player.rect.midbottom=(180,GROUND);self.camera=0;self.scene='play';self.layout();self.checkpoint=copy.deepcopy({k:getattr(self,k) for k in ('level','floor','done','items','route','valves','frames','controls','boost','errors','cal','hits','phase','zone','board','timer','secrets','met','clue_levels','cal_hint','mark_c')})
    def retry(self):
        if not self.checkpoint: self.start();return
        for k,v in self.checkpoint.items(): setattr(self,k,copy.deepcopy(v))
        self.ending=None;self.pending=None;self.dialog=[];self.after="play";self.recorded=False;self.story_age=0;self.notice_time=0;self.notes_reaction=False;self.note_age=0;self.graduation_reaction=False;self.apply_age=0;self.overlay_return="play";self.buttons=[]
        self.enter(self.level)
    def layout(self):
        """Carga las coordenadas aprobadas del piso o compartimento."""
        self.points=points_for(self.level,self.room)
    def clue(self,s):
        if s not in self.floor.clues:self.floor.clues.append(s)
        self.clue_levels[s]=self.level
    def interact(self):
        x,l=self.near()
        if abs(x-self.player.pos.x)>110:return
        if self.level==1:
            if l=='Acceso piso 2' and self.floor.photos:self.enter(2);return
            if l=='Vigilancia' and self.floor.photos:self.tell('Registros sincronizados.');return
            if l=='Terminal' and self.floor.symbols:self.tell('Terminal desbloqueada.');return
            return super().interact()
        if self.level==2:
            if l.startswith('V') and l[1:2].isdigit():
                i=int(l[1])-1
                self.clue(('El suministro de entrada debe permanecer activo.','El conducto superior no soporta más presión.','El depósito de seguridad debe recibir el excedente.')[i])
                if 4 in self.done:return
                self.valves[i]=not self.valves[i];self.tell(l+(': abierta' if self.valves[i] else ': cerrada'))
                if self.valves==[True,False,True]:self.done.add(4);self.tell('Desvío de emergencia completado. Presión reducida.')
            elif l=='Selector de sala':
                if 4 not in self.done:self.tell('Primero desvía la presión.')
                elif self.route:self.open_room()
                else:self.scene='route'
            elif l=='Regresar':self.leave_room()
            elif l in ('Módulo','Batería'): 
                if 'Calibrador' not in self.items:self.items.add(l);self.tell(l+' recogido.')
            elif l=='Banco':
                if {'Módulo','Batería'}<=self.items:self.items-={'Módulo','Batería'};self.items.add('Calibrador');self.done.add(5);self.say(['Mila: Este dispositivo permite estabilizar las señales electrónicas. Podría servirme para sincronizar algún sistema de seguridad.'])
                else:self.tell('Necesitas módulo y batería.')
            elif l=='Collar':
                if l not in self.items:self.items.add(l);self.secrets.add(l);self.say(['Mila: El collar de Cereza...','Mila: Aguanta un poco más, pulguita. Voy a encontrarte.'])
            elif l in ('Registro operativo','Graduación','Notas personales'):
                first=l not in self.items;self.items.add(l);self.done.add(5);self.clue(l);self.scene='document';self.doc=l;self.doc_return='play';self.note_overlay_return='play'
                if first and l=='Graduación':self.graduation_reaction=True
            elif l=='Monitores':
                if 5 in self.done and 6 not in self.done:self.scene='monitors'
                else:self.tell('Acceso '+('habilitado' if 6 in self.done else 'bloqueado: completa el compartimento'))
            elif l=='Acceso piso 3':
                if 6 in self.done:self.enter(3)
                else:self.tell('Sincroniza los monitores.')
        else:
            if l in ('Panel eléctrico','Regulador'):
                s={'Panel eléctrico':'El suministro principal no soportará otra sobrecarga.','Regulador':'La presión debe mantenerse dentro de los límites operativos.'}[l];self.clue(s);self.tell(s)
            elif l=='Marca C':self.tell('Aplica el elixir desde el inventario.')
            elif l=='Control central' and 7 not in self.done:self.scene='controls'
            elif l=='Llave':
                if 7 in self.done:
                    first='Llave' not in self.items;self.items.add('Llave');self.tell('Llave electrónica recogida.')
                    if first and 'Calibrador' in self.items:self.say(['Mila: Con el calibrador que ensamblé, debería ser mucho más fácil sincronizar esta llave.'])
                else:self.tell('Compartimento bloqueado.')
            elif l=='Sincronización':
                if 'Llave' in self.items and 8 not in self.done:
                    lines=[]
                    if not self.met:
                        self.met=True;lines.extend(['Mila: ¡Cereza! ¡Estoy aquí!','Cereza se acerca al cristal y ladra.','Mila: Tranquila, pulguita. Ya casi estamos fuera.'])
                    if 'Calibrador' in self.items and not self.cal:
                        self.cal=True;self.hits=0;self.cal_hint=True
                        lines.append('SISTEMA: Calibrador conectado. Sincronización asistida habilitada.')
                    if lines:self.say(lines,'sync')
                    else:self.scene='sync'
                else:self.tell('Necesitas la llave o ya completaste la sincronización.')
            elif l=='Circuito':
                if 8 in self.done:self.scene='circuit' if 9 not in self.done else 'choice'
                else:self.tell('Sincroniza la llave primero.')
    def apply(self):
        if self.scene=='inventory' and (self.overlay_return=='pause' or (self.overlay_return=='document' and getattr(self,'note_overlay_return',None)=='pause')):self.tell('Continúa la partida para usar objetos.');return
        if self.scene=='inventory' and self.overlay_return=='document':
            self.scene='document'
            if self.doc=='Notas personales':self.reveal_note()
            else:self.tell('El elixir no produce efecto en este documento.')
            return
        if self.level==1:
            super().apply()
            if self.reveal_time>0:self.apply_age=2
            return
        x,l=self.near();self.scene='play'
        if abs(x-self.player.pos.x)>110:return
        if l=='Notas personales' and l in self.items:
            self.read_doc('Notas personales');self.reveal_note()
        elif l=='Marca C':self.apply_age=2;self.mark_c=True
        else:self.tell('El elixir no produce efecto aquí.')
    def calibrate(self):
        if self.overlay_return=='pause' and self.scene=='inventory':return
        x,l=self.near()
        if self.level==3 and l=='Sincronización' and abs(x-self.player.pos.x)<=110 and 'Llave' in self.items and 8 not in self.done and 'Calibrador' in self.items:
            self.cal=True;self.hits=0;self.tell('Con esto debería ser mucho más fácil.');self.scene='sync'
        else:self.tell('Acércate a la terminal con la llave.');self.close_overlay()
    def leave_room(self):
        self.room=None;self.player.pos.x=2110;self.layout();self.scene='play'
    def open_room(self):self.room=self.route;self.player.pos.x=180;self.camera=0;self.layout();self.scene='play'
    def select_route(self,r):self.route=r;self.open_room()
    def error(self):
        self.errors+=1;self.audio.play("error")
    def rate(self):
        return min(1.5,1+0.05*self.errors)
    def validate(self):
        before=self.scene
        super().validate()
        if self.scene==before:self.error()
        else:self.audio.play("success")
    def monitor_validate(self):
        if self.frames==[6,3,8]:self.done.add(6);self.say(['Yaku: No necesitamos buscar a otro candidato. Sé exactamente cómo reaccionará.','Mila: ¿Otro candidato...? ¿De qué está hablando?'])
        else:self.error();self.tell('Los registros no coinciden.')
    def control_validate(self):
        if self.controls==[1,1,1]:self.done.add(7);self.say(['Yaku: Has llegado más lejos de lo que esperaba. Aunque, conociéndote, debí imaginarlo.'])
        else:
            if self.controls[:2]==[2,2]:self.boost=8
            self.error();self.tell('Configuración incorrecta.')
    def hit(self):
        p=1-abs(self.phase%2-1);width=.25 if self.cal else .05
        if abs(p-self.zone)<=width/2:
            self.hits+=1
            if self.hits>=(1 if self.cal else 3):self.done.add(8);self.scene='play';self.tell('Llave sincronizada. Sistema de evacuación habilitado.')
            else:self.zone=random.uniform(.15,.85)
        else:self.error();self.hits=0;self.tell('Fallo. Intenta nuevamente.')
    def rotate(self,i):
        self.board[i]={(d+1)%4 for d in self.board[i]}
        if solved(self.board):
            self.done.add(9);lines=['Mila: ¡Lo conseguí, pulguita! Nos vamos a casa.','RESERVA ENERGÉTICA CRÍTICA: solo se puede activar una ruta.','Mila: No... No puede ser.','Mila: Tiene que haber otra manera.']
            if 'Collar' in self.items:lines.append('Mila sostiene el collar mirando a Cereza.')
            self.say(lines,'choice')
    def finish(self):
        self.story_age=0;self.ending=self.pending;self.scene='story';self.after='credits'
        if self.ending=='Huida':
            self.dialog=['Mila alcanza el exterior.','CÁMARA 03 — CEREZA: señal vital detectada. Evacuación pendiente.']
            if 'Collar' in self.items:self.dialog.append('Mila baja la mirada y contempla el collar de Cereza.')
            self.dialog.extend(['Mila: Cereza...','Mila: Voy a volver por ti.'])
        elif self.route=='Archivos' and 'Mensaje oculto' in self.secrets:self.dialog=['Cereza escapa por el conducto. Mila queda atrapada.','Mila: ¿Yaku...? ¿Acaso eres tú P-?','Yaku: Pensé que tardarías un poco más en descubrirlo.','Mila: Todo este tiempo... ¿eras tú?','Yaku: No sabía si llegarías a reconocerme.','Mila: ¿Por eso la máscara? ¿Por eso el oso polar?','Yaku: Recordaba que era tu favorito.','Mila: También recordabas cuánto quiero a Cereza.','Yaku: Sabía que vendrías por ella.','Mila: Entonces sabías lo que me estabas haciendo.','Yaku guarda silencio.','Mila: ¿Todo esto...? ¿Por qué lo hiciste?','Yaku: Quería encontrarte otra vez.','Mila: Podrías haberme buscado.','Yaku: Hay cosas que todavía no entiendes.','Mila: Entonces explícamelas.','La conexión se corta. Yaku permanece ante una puerta cerrada en otra zona.']
        else:self.dialog=['Cereza escapa por el conducto. Mila queda atrapada.', 'Mila: ¿Quién eres? ¿Por qué has hecho todo esto?', 'Yaku: Sabía que vendrías por ella.', 'Mila: ¿Secuestraste a Cereza solo para traerme hasta aquí?', 'Yaku: ¿De verdad no sospechas quién soy?', 'Mila: No. Y después de todo lo que has hecho, no esperes que quiera conocerte.', 'Yaku: Pensé que recordarías algo de mí.', 'Mila: ¿Recordarte? ¿Acaso nos conocemos?', 'Yaku: Más de lo que imaginas.', 'Mila: Entonces quítate esa máscara y dame la cara.', 'Yaku: Todavía no es el momento.', 'Mila: No sé quién eres, pero haré todo lo que esté a mi alcance para descubrirlo.', 'Yaku: Sigues siendo la misma de siempre.', 'Mila: ¡No vuelvas a acercarte a Cereza!', 'La conexión se corta. Yaku permanece ante una puerta cerrada en otra zona.']
        self.audio.story_line(self)
    def score(self):return 900+50*len(self.secrets)+int(self.timer or 0)
    def record(self):
        if not self.recorded:
            p=Path(__file__).resolve().parents[1]/'data'/'registros.json';p.parent.mkdir(exist_ok=True)
            try: rows=json.loads(p.read_text(encoding='utf8')) if p.exists() else []
            except (ValueError,OSError):rows=[]
            rows.append(dict(fecha=datetime.now().isoformat(),final=self.ending,puntos=self.score(),tiempo_restante=int(self.timer),secretos=len(self.secrets)))
            try:p.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8');self.recorded=True
            except OSError:self.tell('No se pudo guardar el registro.')
        self.scene='results'
    def update(self,dt):
        if self.scene=='story':self.story_age+=dt
        if self.scene=='document' and self.note_age>0:
            self.note_age=max(0,self.note_age-dt)
            if self.note_age==0:
                self.audio.play('success');self.secrets.add('Mensaje oculto');self.clue(HIDDEN_NOTE);self.clue_levels[HIDDEN_NOTE]=2;self.notes_reaction=True
        if self.scene=='play' and self.apply_age>0:
            self.apply_age=max(0,self.apply_age-dt)
            if self.apply_age==0 and self.level==3 and self.mark_c:self.clue('El mantenimiento permite acceder donde la fuerza no puede.')
        if self.level==3 and self.scene=='play' and self.player.pos.x>=1740 and not self.met:
            self.met=True;self.say(['Mila: ¡Cereza! ¡Estoy aquí!','Cereza se acerca al cristal y ladra.','Mila: Tranquila, pulguita. Ya casi estamos fuera.'])
        if self.scene=='sync':self.phase+=dt*(0.85 if self.cal else 1.5)
        active=self.timer is not None and not self.ending and not self.scene.startswith('profile_') and not (self.scene in ('inventory','clues') and self.overlay_return=='pause') and self.scene not in ('menu','gallery','help','about','pause','options','dialogue','story','defeat','credits','results')
        old=self.timer
        old_x=self.player.pos.x
        super().update(dt)
        if self.apply_age>0 and self.scene=='play':
            self.player.pos.x=old_x;self.player.rect.midbottom=(round(old_x),GROUND);self.camera=round(max(0,min(WORLD_WIDTH-WIDTH,old_x-WIDTH/2)))
        if active:
            fast=(self.level==2 and self.valves[0] and self.valves[1] and 4 not in self.done) or self.boost>0
            self.timer=max(0,old-dt*self.rate()*(2 if fast else 1));self.boost=max(0,self.boost-dt)
            if self.timer<=0:self.scene='defeat'
        self.audio.update(self,dt)
    def events(self):
        before_done=set(self.done);before_items=set(self.items);before_secrets=set(self.secrets);before_reveal=self.note_age or self.apply_age;before_scene=self.scene
        any_click=False
        for e in pg.event.get():
            if e.type==pg.QUIT:self.running=False
            elif e.type==pg.MOUSEBUTTONDOWN and e.button==1:
                any_click=True;self.audio.play("click")
                w,h=self.window.get_size();s=min(w/WIDTH,h/HEIGHT);p=((e.pos[0]-(w-WIDTH*s)/2)/s,(e.pos[1]-(h-HEIGHT*s)/2)/s)
                for r,a in self.buttons:
                    if r.collidepoint(p):a();self.buttons=[];break
            elif e.type==pg.MOUSEWHEEL and self.scene in ('clues','inventory'):
                self.scroll=max(0,self.scroll-e.y)
            elif e.type==pg.KEYDOWN:
                k=e.key
                if k==pg.K_ESCAPE:
                    if self.scene in ('inventory','clues'):self.close_overlay()
                    elif self.scene=='document':self.close_document()
                    elif self.scene=='options':self.scene='pause'
                    elif self.scene=='choice':self.open_pause()
                    elif self.scene=='play':self.open_pause()
                    elif self.scene.startswith('profile_'):self.scene='gallery'
                    elif self.scene in ('gallery','help','about'):self.scene='menu'
                    elif self.scene=='pause':self.scene=getattr(self,'pause_return','play')
                    elif self.scene in ('inventory','clues','symbols','photos','route','monitors','controls','sync','circuit','document'):self.scene='play'
                    elif self.scene=='confirm':self.scene='choice'
                elif k==pg.K_RETURN and self.scene=='menu':self.start()
                elif k==pg.K_e and self.scene=='play':self.interact()
                elif k==pg.K_BACKSPACE and self.scene=='play' and self.room:self.leave_room()
                elif k in (pg.K_LEFT,pg.K_RIGHT) and self.scene.startswith('profile_'):self.profile_step(-1 if k==pg.K_LEFT else 1)
                elif k==pg.K_TAB and self.scene in ('document','play','inventory','sync','choice','clues','pause','symbols','photos','monitors','controls','circuit'):
                    if self.scene=='document' and self.note_age>0:continue
                    if self.scene=='document':self.open_note_inventory()
                    else:self.close_overlay() if self.scene=='inventory' else self.open_overlay('inventory')
                elif k==pg.K_t and self.scene in ('play','clues','inventory','sync','choice','pause','symbols','photos','monitors','controls','circuit'):
                    self.close_overlay() if self.scene=='clues' else self.open_overlay('clues')
                elif k==pg.K_SPACE:
                    if self.scene=='dialogue':self.scene='play'
                    elif self.scene=='story':self.advance()
                    elif self.scene=='sync':self.hit()
                    elif self.scene=='document':self.close_document()
        if self.done-before_done or self.secrets-before_secrets:self.audio.play("success")
        elif self.items-before_items and not any_click:self.audio.play("pickup")
        if not before_reveal and (self.note_age or self.apply_age):self.audio.play("elixir")
        if before_scene!=self.scene and self.scene=="dialogue":self.audio.play("alarm")
    def load_checkpoint(self):
        if self.checkpoint:self.retry()
        else:self.tell('No hay un punto de control en esta sesión.')
    def profile_step(self,d):
        names=('mila','cereza','yaku');self.scene='profile_'+names[(names.index(self.scene[8:])+d)%3]
    def hot(self,rect,action):
        r=pg.Rect(rect);self.buttons.append((r,action));w,h=self.window.get_size();scale=min(w/WIDTH,h/HEIGHT);x,y=pg.mouse.get_pos();pos=((x-(w-WIDTH*scale)/2)/scale,(y-(h-HEIGHT*scale)/2)/scale)
        if r.collidepoint(pos):pg.draw.rect(self.screen,(255,120,120),r,2,border_radius=5)
    def shape(self,i,x,y):
        c=(245,235,220)
        if i==0:circle(self.screen,c,(x,y),20,3)
        elif i==1:pg.draw.rect(self.screen,c,(x-19,y-19,38,38),3)
        elif i==2:pg.draw.polygon(self.screen,c,[(x,y-22),(x-22,y+19),(x+22,y+19)],3)
        else:pg.draw.polygon(self.screen,c,[(x,y-23),(x+23,y),(x,y+23),(x-23,y)],3)
    def wraptext(self,s,x,y,w=1120):
        words=s.split();row=''
        for word in words:
            if self.font.size(row+' '+word)[0]>w:self.text(row,x,y);y+=30;row=word
            else:row=(row+' '+word).strip()
        if row:self.text(row,x,y)
        return y+34
    def draw(self):
        if self.scene=='dialogue':self.say(['Mila: Cereza está en el tercer piso... Tengo que llegar hasta ella.','Mila: Todavía queda un poco de este elixir... Será mejor guardarlo. Podría servirme más adelante.'])
        self.buttons=[];self.screen.fill((20,25,32));s=self.scene
        b=self.button;t=self.text
        back=lambda:setattr(self,'scene','play')
        if s=='menu':
            self.screen.blit(image('interfaces/menu.jpg',(WIDTH,HEIGHT)),(0,0))
            actions=[self.start,self.load_checkpoint,lambda:setattr(self,'scene','help'),lambda:setattr(self,'scene','gallery'),lambda:setattr(self,'scene','about'),lambda:setattr(self,'running',False)]
            for y,action in zip((230,287,340,394,447,500),actions):self.hot((52,y,260,44),action)
        elif s=='gallery':
            self.screen.blit(image('interfaces/gallery.jpg',(WIDTH,HEIGHT)),(0,0))
            for i,n in enumerate(('mila','cereza','yaku')):self.gallery_hot((165+i*325,134,300,466),lambda n=n:setattr(self,'scene','profile_'+n))
            self.hot((45,632,250,48),lambda:setattr(self,'scene','menu'))
        elif s.startswith('profile_'):
            # Reserve a separate navigation strip, never cover the character sheet.
            sheet=image('interfaces/profile_'+s[8:]+'.png')
            sw,sh=sheet.get_size(); scale=min(WIDTH/sw,650/sh)
            sheet=image('interfaces/profile_'+s[8:]+'.png',(round(sw*scale),round(sh*scale)))
            self.screen.blit(sheet,sheet.get_rect(center=(WIDTH//2,325)))
            self.nav('Anterior',40,lambda:self.profile_step(-1));self.nav('Volver a galería',510,lambda:setattr(self,'scene','gallery'));self.nav('Siguiente',980,lambda:self.profile_step(1))
        elif s=='about':
            self.draw_credits(False)
        elif s=='help':
            ui.help_screen(self)
        elif s=='symbols':
            self.screen.blit(image('interfaces/symbols.jpg',(WIDTH,HEIGHT)),(0,0))
            pg.draw.rect(self.screen,(12,16,22),(950,8,185,63));pg.draw.rect(self.screen,(12,16,22),(944,320,310,260))
            for i,x in enumerate((477,580,684,788)):
                self.hot((x-44,470,88,80),lambda i=i:self.choose(i))
                if i in self.order:pg.draw.rect(self.screen,(80,220,150),(x-43,470,86,80),3)
            for j,i in enumerate(self.order):
                x=495+j*87;pg.draw.rect(self.screen,(15,20,25),(x-31,296,62,60));self.shape(i,x,326)
            self.hot((425,580,200,52),self.validate);self.hot((655,580,185,52),lambda:self.order.clear());self.hot((40,645,160,45),back)
        elif s=='photos':
            self.screen.blit(image('interfaces/photos.jpg',(WIDTH,HEIGHT)),(0,0))
            pg.draw.rect(self.screen,(15,20,25),(318,170,650,190))
            for j,i in enumerate(self.photo_order):
                x=325+j*160;self.screen.blit(image(f'foto{i}.jpg',(146,120)),(x,193));t(('22:28:47','22:14:08','22:21:05','22:17:36')[i],x+10,174);self.hot((x,174,146,150),lambda i=i:self.choose(i))
                if i in self.order:pg.draw.rect(self.screen,(80,220,150),(x,193,146,120),3)
            for j,i in enumerate(self.order):self.screen.blit(image(f'foto{i}.jpg',(110,100)),(367+j*152,416))
            self.hot((438,598,210,50),self.validate);self.hot((680,598,195,50),lambda:self.order.clear());self.hot((40,645,160,45),back)
        elif s=='play':
            draw_world(self);self.hud_floor()
            for x,l in self.points:
                xx=x-self.camera
                if -150<xx<WIDTH+150:prop(self,l,xx)
                if self.level==2 and l.startswith('V') and l[1:2].isdigit() and abs(x-self.player.pos.x)<=110:t('ABIERTA' if self.valves[int(l[1])-1] else 'CERRADA',xx-45,390)
            if self.apply_age>0:
                im=image(f'mila/apply_{min(3,int((2-self.apply_age)*2))}.png');self.screen.blit(im,im.get_rect(midbottom=(round(self.player.pos.x-self.camera),GROUND)))
            else:self.player.draw(self.screen,self.camera)
            if abs(self.near()[0]-self.player.pos.x)<=110:
                x,l=self.near();label='E — '+l;im=self.font.render(label,True,(245,245,245));r=im.get_rect(midbottom=(max(120,min(WIDTH-120,x-self.camera)),360));pg.draw.rect(self.screen,(20,25,32),r.inflate(12,8));self.screen.blit(im,r)
            ui.controls(self)
            if self.room:b('Salir de la sala',1010,660,245,self.leave_room)
            if self.level==2 and not self.room and abs(self.near()[0]-self.player.pos.x)<=110 and self.near()[1].startswith(('V1','V2','V3')):
                i=int(self.near()[1][1])-1;self.wraptext(('El suministro de entrada debe permanecer activo.','El conducto superior no soporta más presión.','El depósito de seguridad debe recibir el excedente.')[i],30,90)
        elif s=='inventory':self.draw_inventory()
        elif s=='clues':self.draw_clues()
        elif s=='options':
            self.panel('OPCIONES','Pantalla y sonido');b('Pantalla completa / ventana',390,200,500,self.toggle_fullscreen)
            for i,(label,kind) in enumerate((('Música','music'),('Efectos','effects'))):
                y=310+i*95;t(f'{label}: {round(getattr(self.audio,kind)*100)}%',470,y+12);b('-',390,y,65,lambda kind=kind:self.audio.adjust(kind,-.1));b('+',825,y,65,lambda kind=kind:self.audio.adjust(kind,.1))
            b('Volver',50,650,180,lambda:setattr(self,'scene','pause'))
        elif s=='route':
            ui.route(self)
        elif s=='document':ui.document(self)
        elif s=='monitors':ui.monitors(self)
        elif s=='controls':
            ui.central(self)
        elif s=='sync':
            t('Sincronización electrónica',50,55,big=True);t('Calibrador conectado · Sincronización asistida' if self.cal else 'Cereza espera detrás del cristal.',60,130);t(f'Aciertos: {self.hits}/{1 if self.cal else 3} | Espacio para sincronizar',60,200)
            x=140;y=320;w=1000;z=.25 if self.cal else .05;pg.draw.rect(self.screen,(75,80,90),(x,y,w,55));pg.draw.rect(self.screen,(40,160,95),(int(x+w*(self.zone-z/2)),y,int(w*z),55));p=1-abs(self.phase%2-1);pg.draw.rect(self.screen,(245,245,245),(int(x+w*p)-3,y-10,6,75));b('Volver',60,590,180,back)
        elif s=='circuit':
            ui.circuit(self,connected(self.board),line)
        elif s=='story':self.draw_story()
        elif s in ('choice','confirm'):
            self.screen.blit(image('interfaces/choice.jpg',(WIDTH,HEIGHT)),(0,0))
            self.hot((290,110,455,425),lambda:self.pick('Huida')) if s=='choice' else None
            self.hot((770,110,460,425),lambda:self.pick('Sacrificio')) if s=='choice' else None
            if s=='choice':self.hot((40,640,160,55),back);self.hot((1060,15,110,45),lambda:self.open_overlay('inventory'));self.hot((1180,15,95,45),lambda:self.open_pause())
            else:
                shade=pg.Surface((WIDTH,HEIGHT),pg.SRCALPHA);shade.fill((0,0,0,175));self.screen.blit(shade,(0,0));self.frame((340,240,600,235));t('¿Confirmar '+self.pending+'?',390,275,big=True);t('Esta decisión es irreversible.',390,335);b('Confirmar',390,390,220,self.finish);b('Cancelar',650,390,220,lambda:setattr(self,'scene','choice'))
            pg.draw.rect(self.screen,(25,10,15),(955,24,70,31));t(self.time_label(),957,25,(255,210,210))
        elif s in ('credits','results','defeat'):self.draw_end_screen(s)
        elif s=='pause':self.draw_pause()
        if self.timer is not None and not s.startswith('profile_') and s not in ('gallery','help','menu','choice','confirm','inventory','clues','pause','options','story','credits','results','monitors','document','about','route','controls','circuit'):self.hud_clock()
        if self.notice_time and s not in ('inventory','clues','pause','choice','confirm','story','photos','about','credits','results','gallery','menu','help') and not s.startswith('profile_'):ui.notice(self)
        w,h=self.window.get_size();scale=min(w/WIDTH,h/HEIGHT);size=(max(1,int(WIDTH*scale)),max(1,int(HEIGHT*scale)));self.window.fill((0,0,0));self.window.blit(pg.transform.smoothscale(self.screen,size),((w-size[0])//2,(h-size[1])//2));pg.display.flip()
    def step(self,i,d):self.frames[i]=(self.frames[i]-1+d)%9+1
    def pick(self,e):self.pending=e;self.scene='confirm'

    def hud_floor(self):
        r=pg.Rect(18,16,190,58);self.hud_panel(r,(91,205,218))
        font=pg.font.SysFont('georgia,cambria,serif',32,bold=True)
        im=font.render(f'PISO {self.level:02}',True,(218,235,231));self.screen.blit(im,im.get_rect(center=r.center))
    def hud_panel(self,r,color):
        panel=pg.Surface(r.size,pg.SRCALPHA);panel.fill((8,17,24,225));self.screen.blit(panel,r)
        pg.draw.rect(self.screen,color,r,1,border_radius=5);pg.draw.line(self.screen,color,r.topleft,(r.left+34,r.top),3)
    def hud_clock(self):
        r=pg.Rect(1080,16,182,76);color=(255,110,110) if self.timer<=60 else (245,202,128) if self.rate()>1 else (112,225,232)
        self.hud_panel(r,color);font=pg.font.SysFont('consolas,monospace',34,bold=True)
        im=font.render(self.time_label(),True,color);self.screen.blit(im,im.get_rect(center=(1171,39)))
        small=pg.font.Font(None,20).render(f'RITMO x{self.rate():.2f}',True,color);self.screen.blit(small,small.get_rect(center=(1171,65)))
        pg.draw.rect(self.screen,(35,45,52),(1092,79,158,4));pg.draw.rect(self.screen,color,(1092,79,int(158*min(1,self.timer/900)),4))
    def time_label(self):
        n=math.ceil(self.timer or 0);return f'{n//60:02}:{n%60:02}' if self.timer is not None else '—'
    def frame(self,rect):
        pg.draw.rect(self.screen,(15,23,32),rect,border_radius=8);pg.draw.rect(self.screen,(116,48,59),rect,2,border_radius=8)
    def panel(self,title,subtitle):
        self.screen.blit(image(f'piso{self.level}.jpg',(WIDTH,HEIGHT)),(0,0));shade=pg.Surface((WIDTH,HEIGHT),pg.SRCALPHA);shade.fill((5,9,15,220));self.screen.blit(shade,(0,0));self.text('YAKU POLAR  ///',45,28,(230,75,80));self.text(title,45,65,big=True);self.text(subtitle,48,112,(150,185,195));pg.draw.line(self.screen,(175,45,55),(45,145),(1235,145),2);self.text(self.time_label(),1120,50,(255,100,100),True)
    def open_overlay(self,name):
        if self.scene not in ('inventory','clues'):self.overlay_return=self.scene
        self.scene=name;self.scroll=0
    def close_overlay(self):self.scene=self.overlay_return
    def open_note_inventory(self):
        if self.note_age>0:return
        self.open_overlay('inventory')
        if self.floor.elixir:self.selected_item='Elixir'
    def reveal_note(self):
        if self.floor.elixir and 'Notas personales' in self.items and 'Mensaje oculto' not in self.secrets and self.note_age==0:
            self.note_age=2.0
    def close_document(self):
        if self.note_age>0:return
        target=self.doc_return;self.doc_return='play';self.graduation_reaction=False
        if target in ('inventory','clues'):
            self.overlay_return=getattr(self,'note_overlay_return',self.overlay_return)
        if self.doc=='Notas personales' and self.notes_reaction:
            self.notes_reaction=False
            self.say(['Mila: ¿Niña...? Hace años que nadie me llama así.','Mila: Estas palabras... Hay algo demasiado familiar en ellas.','Mila: No puede ser él... ¿O sí?','Mila: No quiero sacar conclusiones todavía. Primero tengo que encontrar a Cereza.'],target);return
        self.scene=target
    def read_doc(self,name):
        self.doc=name;self.doc_return=self.scene;self.note_overlay_return=self.overlay_return;self.scene='document'
    def toggle_fullscreen(self):pg.display.toggle_fullscreen()
    def draw_inventory(self):
        self.panel('INVENTARIO','Objetos recuperados durante la exploración');items=sorted(self.items|({'Elixir'} if self.floor.elixir else set()));icons={'Elixir':'elixir','Llave':'llave','Calibrador':'calibrador','Batería':'bateria','Módulo':'calibrador','Collar':'collar'}
        if self.selected_item not in items:self.selected_item=items[0] if items else None
        self.frame((45,165,720,465));self.frame((790,165,445,465));self.scroll=min(self.scroll,max(0,(len(items)-1)//3-2))
        for j,item in enumerate(items[self.scroll*3:self.scroll*3+9]):
            x=60+j%3*230;y=180+j//3*145;self.frame((x,y,215,135));self.screen.blit(image('objetos/'+icons.get(item,'archivo')+'.png',(75,75)),(x+70,y+8));self.text(item,x+10,y+95);self.hot((x,y,215,135),lambda item=item:setattr(self,'selected_item',item))
            if item==self.selected_item:pg.draw.rect(self.screen,(85,205,215),(x,y,215,135),2,border_radius=8)
        item=self.selected_item
        if item:
            self.text(item,815,190,big=True);self.screen.blit(image('objetos/'+icons.get(item,'archivo')+'.png',(160,160)),(930,245));desc={'Elixir':'Revela inscripciones ocultas. No se consume.','Calibrador':'Estabiliza la señal de la terminal de sincronización del piso 3.','Collar':'El collar de Cereza.','Llave':'Llave electrónica de seguridad.'};self.wraptext(desc.get(item,'Recurso recuperado durante la exploración.'),815,420,390)
            if item=='Elixir':self.button('Aplicar elixir',815,550,380,self.apply)
            elif item=='Calibrador':self.wraptext('Se instala automáticamente al acceder a la terminal.',815,550,380)
            elif item in ('Graduación','Registro operativo','Notas personales') and self.overlay_return!='document':self.button('Leer documento',815,550,380,lambda:self.read_doc(item))
        else:self.text('No hay objetos recuperados.',75,200)
        self.button('Volver',45,650,180,self.close_overlay)
    def draw_clues(self):
        self.panel('REGISTRO DE PISTAS','Archivo de descubrimientos');self.frame((45,165,1190,465));rows=[]
        for c in self.floor.clues:
            n=self.clue_levels.get(c,1);rows.append((n,c))
        rows.sort(key=lambda x:x[0]);self.scroll=min(self.scroll,max(0,len(rows)-1));y=180;last=None
        for n,c in rows[self.scroll:]:
            if y>520:break
            if n!=last:self.text(f'PISO {n}',65,y,(85,205,215));y+=30;last=n
            if c in ('Graduación','Registro operativo','Notas personales'):self.button(c,75,y,400,lambda c=c:self.read_doc(c));y+=55
            else:y=self.wraptext(c,75,y,1100)+5
        self.button('Volver',45,650,180,self.close_overlay);self.button('Subir',840,650,170,lambda:setattr(self,'scroll',max(0,self.scroll-1)));self.button('Bajar',1030,650,170,lambda:setattr(self,'scroll',min(max(0,len(rows)-1),self.scroll+1)))
    def draw_pause(self):
        self.panel('PAUSA','Exploración suspendida');self.frame((380,165,520,465))
        actions=[('Continuar',lambda:setattr(self,'scene',getattr(self,'pause_return','play'))),('Registro de pistas',lambda:self.open_overlay('clues')),('Inventario',lambda:self.open_overlay('inventory')),('Opciones',lambda:setattr(self,'scene','options')),('Reiniciar partida',self.start),('Menú principal',lambda:setattr(self,'scene','menu'))]
        for i,(label,action) in enumerate(actions):self.button(label,425,185+i*70,430,action)
    def draw_credits(self, ending=False):
        self.screen.blit(image('exterior.jpg',(WIDTH,HEIGHT)),(0,0))
        shade=pg.Surface((WIDTH,HEIGHT),pg.SRCALPHA)
        shade.fill((3,8,17,115));self.screen.blit(shade,(0,0))
        panel=pg.Surface((WIDTH,HEIGHT),pg.SRCALPHA)
        pg.draw.rect(panel,(5,10,18,205),(265,120,750,465),border_radius=12)
        self.screen.blit(panel,(0,0))
        pg.draw.rect(self.screen,(170,43,55),(265,120,750,465),2,border_radius=12)
        def center(label,y,size,color):
            f=pg.font.SysFont('georgia',size,bold=True); im=f.render(label,True,color)
            self.screen.blit(im,im.get_rect(center=(640,y)))
        center('YAKU POLAR',190,62,(245,235,225))
        pg.draw.line(self.screen,(210,45,60),(430,240),(850,240),3)
        center('CRÉDITOS',280,26,(235,85,95))
        center('Concepto, diseño, narrativa y desarrollo',350,23,(215,220,230))
        center('Camila Mora Pineda',410,38,(250,245,240))
        center('Universidad Tecnológica de Pereira',475,22,(180,195,210))
        self.button('Resultados' if ending else 'Menú principal',490,525,300,self.record if ending else lambda:setattr(self,'scene','menu'))
    def draw_end_screen(self,s):
        if s=='credits':self.draw_credits(True);return
        bg='exterior.jpg' if self.ending=='Huida' else 'restricted.jpg' if self.ending=='Sacrificio' else f'piso{self.level}.jpg'
        self.screen.blit(image(bg,(WIDTH,HEIGHT)),(0,0));shade=pg.Surface((WIDTH,HEIGHT),pg.SRCALPHA);shade.fill((4,9,15,155));self.screen.blit(shade,(0,0));self.frame((75,80,650,550));self.text('YAKU POLAR  ///',110,110,(230,75,80),True)
        if s=='credits':
            self.text('CRÉDITOS',110,190,big=True);self.text('Concepto, diseño, narrativa y desarrollo',110,265);self.text('Camila Mora Pineda',110,315,big=True);self.button('Resultados',110,540,300,self.record)
        elif s=='results':
            self.text('DESENLACE — '+self.ending,110,185,big=True)
            for i,(label,value) in enumerate([('Puntuación',self.score()),('Acertijos',f'{len(self.done)}/9'),('Tiempo restante',self.time_label()),('Descubrimientos opcionales',len(self.secrets))]):
                self.text(label,110,260+i*55);self.text(str(value),505,260+i*55,(110,220,220),True)
            self.button('Menú principal',110,540,300,lambda:setattr(self,'scene','menu'))
        else:
            self.text('TIEMPO AGOTADO',110,185,big=True);self.wraptext('El proceso del elixir se ha completado.',110,245,550)
            self.button('Reintentar piso',110,340,350,self.retry);self.button('Reiniciar partida',110,410,350,self.start);self.button('Menú principal',110,480,350,lambda:setattr(self,'scene','menu'))
    def draw_story(self):
        from .art import world_background
        line=self.dialog[0];name=world_background(self)
        if self.ending=='Huida':name='huida.jpg' if line.startswith('Mila alcanza') else 'exterior.jpg'
        elif self.ending=='Sacrificio':name='restricted.jpg' if line.startswith('La conexión') else 'piso3.jpg'
        self.screen.blit(image(name,(WIDTH,HEIGHT)),(0,0))
        from .cinema import actors, portraits
        actors(self,line)
        if self.ending=='Sacrificio' and self.after=='credits' and not line.startswith('Cereza escapa'):
            if line.startswith('La conexión'):
                im=image('objetos/yaku_back_hd.png'); k=330/im.get_height(); im=pg.transform.smoothscale(im,(round(im.get_width()*k),330)); self.screen.blit(im,im.get_rect(midbottom=(885,595)))
            else:
                portraits(self,line,True)
        shade=pg.Surface((WIDTH,HEIGHT),pg.SRCALPHA);pg.draw.rect(shade,(0,0,0,210),(0,0,WIDTH,35));pg.draw.rect(shade,(0,0,0,225),(0,570,WIDTH,150));self.screen.blit(shade,(0,0))
        speaker,sep,body=line.partition(':')
        show_mila = speaker=='Mila' or (self.ending=='Sacrificio' and speaker=='Yaku')
        if show_mila:portraits(self,line,False)
        if sep and speaker in ('Mila','Yaku','Yaku Polar'):
            self.text('YAKU POLAR' if speaker=='Yaku' else speaker.upper(),220 if show_mila else 55,580,(110,210,220));self.wraptext(body.strip(),220 if show_mila else 55,610,690 if show_mila else 840)
        elif sep and speaker in ('RESERVA ENERGÉTICA CRÍTICA','CÁMARA 03 — CEREZA'):
            self.text(speaker,55,580,(230,90,90));self.wraptext(body.strip(),55,610,850)
        else:
            ui.wrapped(self,line,55,590,850,pg.font.SysFont('arial',25,italic=True),(215,220,225))
        self.button('Continuar · Espacio',930,650,300,self.advance)

    def open_pause(self):self.pause_return=self.scene;self.scene="pause"

    def gallery_hot(self,rect,action):
        r=pg.Rect(rect);self.buttons.append((r,action));w,h=self.window.get_size();k=min(w/WIDTH,h/HEIGHT);x,y=pg.mouse.get_pos();p=((x-(w-WIDTH*k)/2)/k,(y-(h-HEIGHT*k)/2)/k)
        if r.collidepoint(p):
            x,y,w,h=r;pts=[(x+32,y),(x+w-32,y),(x+w,y+32),(x+w,y+h-32),(x+w-32,y+h),(x+32,y+h),(x,y+h-32),(x,y+32)];pg.draw.polygon(self.screen,(255,110,110),pts,3)
    def nav(self,label,x,action):
        r=pg.Rect(x,662,260,46);pg.draw.rect(self.screen,(40,22,30),r,border_radius=7);pg.draw.rect(self.screen,(190,55,65),r,2,border_radius=7);im=self.font.render(label,True,(240,235,235));self.screen.blit(im,im.get_rect(center=r.center));self.hot(r,action)
