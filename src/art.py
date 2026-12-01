"""Recursos visuales locales, cargados una sola vez por tamaño."""
from pathlib import Path
from functools import lru_cache
import pygame as pg
ROOT=Path(__file__).resolve().parents[1]/'assets'
@lru_cache(maxsize=100)
def image(name,size=None):
    path=ROOT/name
    if not path.exists(): return None
    im=pg.image.load(str(path)).convert_alpha()
    return pg.transform.smoothscale(im,size) if size else im

def world_background(game):
    room=getattr(game,"room",None)
    if room:return room.lower()+".jpg"
    if game.level==1 and game.floor.photos:return "piso1_habilitado.png"
    if game.level==2 and 6 in game.done:return "piso2_habilitado.png"
    return f"piso{game.level}.jpg"

def draw_world(game):
    from .config import WORLD_WIDTH,HEIGHT,GROUND,WIDTH
    bg=image(world_background(game),(WORLD_WIDTH,HEIGHT))
    if bg:game.screen.blit(bg,(-game.camera,0))
    if game.level==1:
        for i,(x,y,w,h) in enumerate([(598,120,94,29),(730,200,68,35)]):
            alpha=255 if i in game.floor.revealed else int(255*max(0,1-game.reveal_time/2)) if game.reveal_index==i and game.reveal_time>0 else 0
            if alpha:
                patch=image(f'reveal{i}.png',(round(w*WORLD_WIDTH/1086),round(h*HEIGHT/362))).copy();patch.set_alpha(alpha);game.screen.blit(patch,(round(x*WORLD_WIDTH/1086)-game.camera,round(y*HEIGHT/362)))
    if game.level==3:
        if game.met:
            dog=image(f'cereza/idle_{int(game.player.anim*3)%4}.png',(150,120))
            if game.player.pos.x<2350:dog=pg.transform.flip(dog,True,False)
            game.screen.blit(dog,dog.get_rect(midbottom=(2350-game.camera,515)))
        x=1250-game.camera
        if game.mark_c and -420<x<WIDTH+420:
            alpha=int(255*max(0,1-game.apply_age/2))
            layer=image('reveal2.png').copy();layer.set_alpha(alpha)
            game.screen.blit(layer,(x-210,145))

def prop(game,label,x):
    # El escenario ya contiene los terminales, válvulas y demás mobiliario.
    # Los objetos pequeños se dibujan solamente mientras estén disponibles.
    names={'Llave':('llave',42,365),'Batería':('bateria',44,425),'Collar':('collar',48,382)}
    if label not in names or label in game.items:return
    if label=='Llave' and 7 not in game.done:return
    if label=='Batería' and 'Calibrador' in game.items:return
    name,size,y=names[label]
    im=image('objetos/'+name+'.png',(size,size))
    if im:game.screen.blit(im,(x-size//2,y))
