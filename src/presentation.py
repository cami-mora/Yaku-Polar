"""Presentación narrativa, sin modificar las reglas de los acertijos."""
import pygame as pg
import random
from .art import image
from .graphics import circle, polygon, bezier
from .config import WIDTH, HEIGHT
from functools import lru_cache

@lru_cache(maxsize=1)
def paper():
    s=pg.Surface((900,470));s.fill((213,190,147));r=random.Random(23)
    for _ in range(16000):
        x,y=r.randrange(900),r.randrange(470);v=r.randrange(-16,17);s.set_at((x,y),(213+v,190+v,147+v))
    for i in range(14):pg.draw.rect(s,(151+i*4,117+i*5,78+i*5),(i,i,900-2*i,470-2*i),1)
    return s

def wrapped(g,text,x,y,w,font,color,step=32):
    for paragraph in text.split('\n'):
        row=''
        for word in paragraph.split():
            candidate=(row+' '+word).strip()
            if font.size(candidate)[0]>w and row:g.screen.blit(font.render(row,True,color),(x,y));y+=step;row=word
            else:row=candidate
        if row:g.screen.blit(font.render(row,True,color),(x,y));y+=step
        y+=8
    return y

def document(g):
    g.panel('ARCHIVO RECUPERADO',g.doc);g.screen.blit(paper(),(190,155));ink=(60,39,29)
    title=pg.font.SysFont('georgia,serif',36,bold=True);font=pg.font.SysFont('segoe script,comic sans ms,georgia,serif',28,italic=True)
    if g.doc=='Graduación':
        g.screen.blit(image('graduacion.jpg',(650,365)),(315,165));wrapped(g,'2023 — El final de una etapa.',315,550,700,font,ink)
    else:
        g.screen.blit(title.render(g.doc,True,ink),(235,185));pg.draw.line(g.screen,ink,(235,230),(1040,230),2)
        if g.doc=='Registro operativo':
            body='PROYECTO YAKU POLAR\nClasificación: restringida. Cámara de aislamiento 03: operativa.\nEl acceso a los niveles superiores permanecerá condicionado a la sincronización de los registros de seguridad.'
        else:body='Ha pasado demasiado tiempo. A veces me pregunto si todavía recuerda aquellas conversaciones, las promesas que nunca hicimos y todo lo que dejamos pendiente. Quizá, cuando volvamos a encontrarnos, pueda explicarle aquello que nunca fui capaz de decirle.'
        y=wrapped(g,body,235,250,805,font,ink,30)
        if g.doc=='Notas personales':
            from .campaign import HIDDEN_NOTE
            secret_font=pg.font.SysFont('segoe script,comic sans ms,georgia,serif',23,italic=True)
            sy=max(y+5,447)
            if 'Mensaje oculto' in g.secrets or g.note_age>0:
                layer=pg.Surface((WIDTH,HEIGHT),pg.SRCALPHA)
                # Render the full text once per frame, then reveal it by a gradual fade.
                old=g.screen;g.screen=layer
                wrapped(g,HIDDEN_NOTE,235,sy,805,secret_font,(91,43,105),25)
                g.screen=old
                layer.set_alpha(255 if 'Mensaje oculto' in g.secrets else int(255*(1-g.note_age/2)))
                g.screen.blit(layer,(0,0))
            else:
                for i in range(3):
                    pg.draw.line(g.screen,(177,151,120),(240+i*18,sy+8),(252+i*18,sy+6),2)
                bezier(g.screen,(177,151,120),((301,sy+7),(307,sy-3),(334,sy-3),(341,sy+6)))
            if g.note_age>0:g.text('Revelando inscripción...',840,660,(190,150,220))
            elif 'Mensaje oculto' not in g.secrets:g.button('Inventario · Tab',965,650,270,g.open_note_inventory)
    if g.doc=='Graduación' and g.graduation_reaction:
        g.frame((260,630,960,78));g.text('MILA',280,638,(110,220,220));g.text('¿Mi graduación...? ¿Qué hace esta fotografía aquí?',280,666)
    g.button('Volver',45,650,180,g.close_document)

@lru_cache(maxsize=27)
def camera_frame(i,f):
    target=(6,3,8)[i];s=pg.Surface((350,200));bg=image(('piso1.jpg','restricted.jpg','piso3.jpg')[i]);w,h=bg.get_size();crop=bg.subsurface((0 if i!=2 else w//2,0,w//2 if i!=1 else w,h));s.blit(pg.transform.smoothscale(crop,(350,200)),(0,0))
    if i==1:
        pg.draw.rect(s,(25,45,55),(235,65,65,85));circle(s,(230,50,50) if f>=target else (100,110,110),(267,90),9)
        if f>=target:
            actor=image('objetos/yaku_press.png');w,h=actor.get_size();actor=pg.transform.smoothscale(actor,(round(w*155/h),155));s.blit(actor,(267-actor.get_width(),44))
        else:
            actor=image('objetos/yaku.png',(150,150));s.blit(actor,(90+f*8,40))
    elif i==0:
        tint=pg.Surface(s.get_size(),pg.SRCALPHA);tint.fill((180,0,0,75 if f>=target else 0));s.blit(tint,(0,0));pg.draw.rect(s,(240,45,45) if f>=target else (235,235,220),(125,12,100,8))
    else:
        gap=max(0,80-(f-target+1)*40) if f>=target else 80
        pg.draw.rect(s,(46,62,70),(105,35,70-gap//2,150));pg.draw.rect(s,(46,62,70),(175+gap//2,35,70-gap//2,150));circle(s,(240,45,45) if f>=target else (60,220,150),(175,20),7)
    scan=pg.Surface(s.get_size(),pg.SRCALPHA)
    for y in range(0,200,7):pg.draw.line(scan,(10,15,20,45),(0,y),(350,y))
    s.blit(scan,(0,0))
    return s

def monitors(g):
    g.panel('SINCRONIZACIÓN DE MONITORES','Alinea el instante en que se activa el protocolo de seguridad.')
    for i,f in enumerate(g.frames):
        x=55+i*400;g.frame((x,165,370,320));g.text(f'CAM 0{i+1}   |   {f:02}/09',x+12,180,(110,220,220));g.screen.blit(camera_frame(i,f),(x+10,215));g.button('Anterior',x+10,430,160,lambda i=i:g.step(i,-1));g.button('Siguiente',x+190,430,170,lambda i=i:g.step(i,1))
    g.button('Validar sincronización',465,550,350,g.monitor_validate);g.button('Volver',45,650,180,lambda:setattr(g,'scene','play'))

def controls(g):
    pg.draw.rect(g.screen,(12,18,25),(0,666,WIDTH,54))
    entries=[('A/D o flechas','Moverse'),('SHIFT','Correr'),('E','Interactuar'),('TAB','Inventario'),('T','Pistas'),('ESC','Pausa')]
    for i,(key,label) in enumerate(entries):
        x=15+i* (165 if g.room else 210);g.text(key,x,670,(115,210,220));g.text(label,x,695)

def notice(g):
    y=565 if g.scene=='play' else 565
    g.frame((25,y,940,92));g.text('AVISO',45,y+8,(110,210,220));g.wraptext(g.notice,45,y+34,890)


def route(g):
    g.panel('ELECCIÓN IRREVERSIBLE','La reserva energética solo permite abrir un compartimento.')
    for i,(name,asset,desc) in enumerate((('Herramientas','herramientas.jpg','Equipos y componentes electrónicos que podrían facilitar el acceso a los sistemas de seguridad.'),('Archivos','archivos.jpg','Documentos, registros y fotografías que podrían revelar información sobre el complejo y su responsable.'))):
        x=65+i*600;g.frame((x,165,550,420));bg=image(asset);w,h=bg.get_size();crop=bg.subsurface((w//4,0,w//2,h));g.screen.blit(pg.transform.smoothscale(crop,(526,215)),(x+12,177));g.text(name.upper(),x+20,410,(110,220,220),True);wrapped(g,desc,x+20,452,510,g.font,(225,230,235),26);g.button('Acceder',x+20,530,510,lambda name=name:g.select_route(name))
    g.text('La otra habitación quedará bloqueada permanentemente.',300,610,(255,140,140));g.button('Volver',45,650,180,lambda:setattr(g,'scene','play'))

def central(g):
    g.panel('CONTROL CENTRAL','Configura los tres sistemas y valida los parámetros de seguridad.')
    for i,opts in enumerate((('Apagada','Emergencia','Máxima'),('Baja','Estable','Alta'),('Activo','Mantenimiento','Deshabilitado'))):
        y=170+i*125;g.frame((55,y,1170,110));g.text(('01  ENERGÍA','02  PRESIÓN','03  BLOQUEO')[i],75,y+15,(110,220,220));enabled=i==0 or g.controls[0]!=0
        for j,opt in enumerate(opts):
            x=315+j*290;r=pg.Rect(x,y+30,270,48);selected=g.controls[i]==j
            pg.draw.rect(g.screen,(22,75,79) if selected and enabled else (34,40,48),r,border_radius=6);pg.draw.rect(g.screen,(100,220,220) if selected and enabled else (85,95,105),r,2,border_radius=6);g.text(opt,x+12,y+42,(230,235,240) if enabled else (110,115,120))
            if enabled:g.hot(r,lambda i=i,j=j:g.controls.__setitem__(i,j))
    g.button('Validar configuración',465,565,350,g.control_validate);g.button('Volver',45,650,180,lambda:setattr(g,'scene','play'))

def circuit(g,seen,line):
    g.panel('CIRCUITO DE EVACUACIÓN','Restablece la conexión eléctrica hacia las dos rutas de evacuación.')
    g.frame((45,165,790,445));g.frame((855,165,380,445));g.text('INSTRUCCIONES',875,185,(110,220,220),True)
    wrapped(g,'1. Haz clic en una pieza para girarla 90 grados.\n2. Une los extremos de las piezas vecinas.\n3. Conecta la entrada con las dos salidas utilizando las nueve piezas.\nEl verde indica las piezas conectadas a la fuente.',875,245,335,g.font,(225,230,235),26)
    for i,ports in enumerate(g.board):
        r,c=divmod(i,3);x=245+c*120;y=195+r*120;rect=pg.Rect(x,y,120,120);polygon(g.screen,(24,48,52) if i in seen else (29,39,49),((x,y),(x+120,y),(x+120,y+120),(x,y+120)));pg.draw.rect(g.screen,(65,85,95),rect,2);g.hot(rect,lambda i=i:g.rotate(i));center=(x+60,y+60);color=(80,220,150) if i in seen else (150,165,175)
        for d in ports:
            dx,dy=[(0,-60),(60,0),(0,60),(-60,0)][d];line(g.screen,center,(center[0]+dx,center[1]+dy),color)
        circle(g.screen,color,center,7)
    g.text('Entrada',75,242,(110,220,220));line(g.screen,(175,255),(245,255),(80,220,150))
    for i,label,y in ((2,'Cereza',255),(5,'Mila',375)):
        color=(80,220,150) if i in seen and 1 in g.board[i] else (150,165,175);line(g.screen,(605,y),(650,y),color);g.text(label,665,y-12,color)
    g.text(f'Piezas conectadas: {len(seen)}/9',245,565,(110,220,220));g.button('Volver',45,650,180,lambda:setattr(g,'scene','play'))

def help_screen(g):
    g.screen.blit(image('piso3.jpg',(WIDTH,HEIGHT)),(0,0));shade=pg.Surface((WIDTH,HEIGHT),pg.SRCALPHA);shade.fill((5,9,15,205));g.screen.blit(shade,(0,0))
    g.text('YAKU POLAR  ///',50,25,(230,75,80));g.text('GUÍA DE CONTROLES',50,65,big=True)
    entries=[('A / D  o flechas','Caminar'),('SHIFT','Correr'),('E','Interactuar'),('TAB','Inventario'),('T','Registro de pistas'),('ESPACIO','Diálogo / sincronizar'),('ESC','Pausa'),('CLIC IZQUIERDO','Seleccionar'),('RETROCESO','Salir de una sala')]
    for i,(key,label) in enumerate(entries):
        x=55+(i%3)*405;y=150+(i//3)*145;g.frame((x,y,380,125));r=pg.Rect(x+15,y+15,350,48);pg.draw.rect(g.screen,(35,45,54),r,border_radius=7);pg.draw.rect(g.screen,(100,200,210),r,2,border_radius=7);im=g.font.render(key,True,(230,240,245));g.screen.blit(im,im.get_rect(center=r.center));g.text(label,x+20,y+80,(180,220,225))
    g.nav('Volver al menú',510,lambda:setattr(g,'scene','menu'))
