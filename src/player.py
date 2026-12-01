import pygame as pg
from .config import *
from .art import image

class Player:
    def __init__(self):
        self.pos = pg.Vector2(180, GROUND)
        self.rect = pg.Rect(0, 0, 96, 256)
        self.rect.midbottom = self.pos
        self.state = 'IDLE'
        self.facing = 1
        self.anim = 0.0
    def update(self, dt, obstacles):
        keys = pg.key.get_pressed()
        direction = int(keys[pg.K_d] or keys[pg.K_RIGHT]) - int(keys[pg.K_a] or keys[pg.K_LEFT])
        running = keys[pg.K_LSHIFT] or keys[pg.K_RSHIFT]
        self.state = ('RUN' if running else 'WALK') if direction else 'IDLE'
        if direction: self.facing = direction
        self.anim += dt
        self.pos.x += direction * (RUN if running else WALK) * dt
        self.pos.x = max(48, min(WORLD_WIDTH-48, self.pos.x))
        self.rect.midbottom = round(self.pos.x), GROUND
        for obstacle in obstacles:
            if self.rect.colliderect(obstacle):
                if direction > 0: self.rect.right = obstacle.left
                elif direction < 0: self.rect.left = obstacle.right
                self.pos.x = self.rect.centerx
    def draw(self, screen, camera):
        state=self.state.lower(); frames=(0,2,3) if state=='idle' else tuple(range(6)); count=len(frames)
        frame=int(self.anim*({'idle':3,'walk':8,'run':11}[state]))%count
        im=image(f'mila/{state}_{frames[frame]}.png',(256,320))
        if self.facing<0: im=pg.transform.flip(im,True,False)
        screen.blit(im,im.get_rect(midbottom=(round(self.pos.x-camera),GROUND)))
