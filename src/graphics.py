"""Rasterización propia: coordenadas enteras y primitivas sin pygame.draw."""
import math
from functools import lru_cache

@lru_cache(maxsize=256)
def line_pixels(a,b):
    """Bresenham en los ocho octantes, incluyendo ambos extremos."""
    x,y=a; X,Y=b; dx=abs(X-x); dy=-abs(Y-y)
    sx=1 if x<X else -1; sy=1 if y<Y else -1; err=dx+dy; points=[]
    while True:
        points.append((x,y))
        if (x,y)==(X,Y): return tuple(points)
        e=2*err
        if e>=dy: err+=dy; x+=sx
        if e<=dx: err+=dx; y+=sy

def line(surface,a,b,color,width=5):
    for x,y in line_pixels(a,b): surface.fill(color,(x-width//2,y-width//2,width,width))

@lru_cache(maxsize=64)
def circle_pixels(radius):
    """Punto medio: decisión incremental y simetría de ocho octantes."""
    if radius<0: raise ValueError('Radio negativo')
    x,y,d=0,radius,1-radius; points=set()
    while x<=y:
        points.update((a,b) for a,b in ((x,y),(y,x),(-x,y),(-y,x),(x,-y),(y,-x),(-x,-y),(-y,-x)))
        x+=1
        if d<0: d+=2*x+1
        else: y-=1; d+=2*(x-y)+1
    return frozenset(points)

def circle(surface,color,center,radius,width=0):
    cx,cy=center
    if width:
        for r in range(max(0,radius-width+1),radius+1):
            for x,y in circle_pixels(r): surface.fill(color,(cx+x,cy+y,1,1))
    else:
        rows={}
        for x,y in circle_pixels(radius): rows[y]=max(abs(x),rows.get(y,0))
        for y,x in rows.items(): surface.fill(color,(cx-x,cy+y,2*x+1,1))

@lru_cache(maxsize=128)
def scan_spans(vertices):
    """Scanline par-impar: intersecciones a la altura del centro del píxel."""
    spans=[]
    for y in range(min(p[1] for p in vertices),max(p[1] for p in vertices)):
        h=y+.5; xs=[]
        for (x1,y1),(x2,y2) in zip(vertices,vertices[1:]+vertices[:1]):
            if min(y1,y2)<=h<max(y1,y2): xs.append(x1+(h-y1)*(x2-x1)/(y2-y1))
        xs.sort()
        for a,b in zip(xs[::2],xs[1::2]):
            left=math.ceil(a-.5); right=math.ceil(b-.5)
            if right>left: spans.append((left,y,right-left,1))
    return tuple(spans)

def polygon(surface,color,vertices):
    for span in scan_spans(tuple(vertices)): surface.fill(color,span)

@lru_cache(maxsize=64)
def bezier_points(control,steps=32):
    """Bézier cúbica evaluada por Bernstein; extremos incluidos."""
    if steps<1: raise ValueError('Pasos insuficientes')
    result=[]
    for i in range(steps+1):
        t=i/steps; u=1-t; weights=(u**3,3*u*u*t,3*u*t*t,t**3)
        result.append(tuple(round(sum(w*p[k] for w,p in zip(weights,control))) for k in (0,1)))
    return tuple(result)

def bezier(surface,color,control,width=1):
    points=bezier_points(tuple(control))
    for a,b in zip(points,points[1:]): line(surface,a,b,color,width)
