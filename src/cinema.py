import pygame as pg
from .art import image

def dog(g,state,x,y,height=95, left=False):
    im=image(f'cereza/{state}_{int(g.story_age*7)%4}.png');im=pg.transform.smoothscale(im,(round(height*1.25),height));im=pg.transform.flip(im,True,False) if left else im;g.screen.blit(im,im.get_rect(midbottom=(int(x),y)))

def collar_pose(g,x,y,left=False):
    im=image('mila/collar_pose.png'); h=256; w=round(im.get_width()*h/im.get_height());im=pg.transform.smoothscale(im,(w,h))
    if left:im=pg.transform.flip(im,True,False)
    g.screen.blit(im,im.get_rect(midbottom=(x,y)))

def actors(g,line):
    if g.level!=3:return
    if g.ending=='Huida':
        if line.startswith('Mila baja la mirada'):
            collar_pose(g,840,570,True)
        return
    if line.startswith('La conexión'):return
    if line.startswith('Cereza escapa'):
        dog(g,'run',min(1190,790+g.story_age*140),440);return
    if g.ending=='Sacrificio':return
    if g.met:
        moving=line.startswith('Cereza se acerca');x=850-min(1,g.story_age/1.4)*125 if moving else 725
        dog(g,'walk' if moving and g.story_age<1.4 else 'bark' if moving or '¡Lo conseguí, pulguita!' in line else 'idle',x,510,125,True)
        if line.startswith('Mila sostiene'):collar_pose(g,535,605)
        else:
            im=image('mila/idle_0.png',(256,320));g.screen.blit(im,im.get_rect(midbottom=(535,605)))

# Explicit emotional beats for the final conversation, including listener reactions.
FINAL_MOODS = [
    ('¿Quién eres', 'determined', 'serious'),
    ('¿Secuestraste', 'determined', 'thoughtful'),
    ('¿De verdad no sospechas', 'worried', 'thoughtful'),
    ('no esperes', 'determined', 'serious'),
    ('Pensé que recordarías', 'determined', 'reflective'),
    ('¿Recordarte', 'surprised', 'thoughtful'),
    ('Más de lo', 'worried', 'reflective'),
    ('quítate esa máscara', 'determined', 'serious'),
    ('Todavía no es', 'determined', 'serious'),
    ('No sé quién eres', 'determined', 'thoughtful'),
    ('Sigues siendo', 'determined', 'reflective'),
    ('No vuelvas', 'determined', 'serious'),

    ('¿Yaku...?', 'surprised','serious'),
    ('Pensé que tardarías','surprised','reflective'),
    ('Todo este tiempo','worried','thoughtful'),
    ('No sabía si','worried','thoughtful'),
    ('¿Por eso la máscara','worried','reflective'),
    ('Recordaba que','sad','reflective'),
    ('También recordabas','determined','serious'),
    ('Sabía que vendrías','determined','serious'),
    ('Entonces sabías','determined','thoughtful'),
    ('guarda silencio','sad','thoughtful'),
    ('¿Todo esto','worried','thoughtful'),
    ('Quería encontrarte','sad','reflective'),
    ('Podrías haberme','sad','thoughtful'),
    ('Hay cosas que','worried','serious'),
    ('Entonces explícamelas','determined','serious'),
]
def final_moods(line):
    return next(((m,y) for key,m,y in FINAL_MOODS if key in line),('neutral','neutral'))

def portraits(g,line,remote):
    if remote:
        g.frame((420,65,440,390));g.text('TRANSMISIÓN REMOTA  ///',440,80,(90,220,230))
        mood='thoughtful' if 'silencio' in line or 'encontrarte otra vez' in line else 'serious' if 'haciendo' in line or 'explica' in line else 'reflective' if 'favorito' in line else 'neutral'
        if g.ending=='Sacrificio':mood=final_moods(line)[1]
        panel=pg.Surface((416,330));panel.fill((8,28,38));im=image(f'portraits/yaku_hd_{mood}.png');w,h=im.get_size();k=min(416/w,330/h);im=pg.transform.smoothscale(im,(int(w*k),int(h*k)));panel.blit(im,im.get_rect(midbottom=(208,330)))
        scan=pg.Surface((416,330),pg.SRCALPHA)
        for y in range(0,330,5):pg.draw.line(scan,(70,170,190,22),(0,y),(416,y))
        panel.blit(scan,(0,0));g.screen.blit(panel,(432,110))
    else:
        mood='surprised' if any(v in line for v in ('¿Yaku','¿Otro','¿eras','¡Cereza')) else 'sad' if any(v in line for v in ('pulguita','collar','Cereza...','No...')) else 'determined' if any(v in line for v in ('volver','explíca','haciendo')) else 'worried' if any(v in line for v in ('manera','inestable','tengo','Tengo')) else 'neutral'
        if 'Estas palabras' in line or 'No puede ser él' in line:mood='worried'
        if 'No quiero sacar conclusiones' in line:mood='determined'
        if g.ending=='Sacrificio':mood=final_moods(line)[0]
        g.frame((48,560,155,145));im=image(f'portraits/mila_final_{mood}.png');w,h=im.get_size();k=min(145/w,135/h);im=pg.transform.smoothscale(im,(int(w*k),int(h*k)));g.screen.blit(im,im.get_rect(center=(125,632)))
