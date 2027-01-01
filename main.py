from ursina import *
import random

app = Ursina()

window.title = "SKY WARRIOR 3D"
window.color = color.rgb(120,180,220)
window.borderless = False
window.fullscreen = False

random.seed(15)

# WORLD
Sky()

ground = Entity(
    model='plane',
    scale=(1200,1,1200),
    position=(0,-10,0),
    color=color.rgb(190,145,85),
    texture='white_cube',
    texture_scale=(100,100),
    collider='box'
)

# Mountains
for i in range(90):
    x=random.randint(-550,550)
    z=random.randint(-550,550)
    h=random.randint(15,65)

    Entity(
        model='cone',
        position=(x,-10,z),
        scale=(random.randint(30,90),h,random.randint(30,90)),
        color=color.rgb(125,100,75)
    )

# Desert rocks
for i in range(160):
    Entity(
        model='sphere',
        position=(
            random.randint(-500,500),
            -8,
            random.randint(-500,500)
        ),
        scale=random.uniform(1,5),
        color=color.rgb(115,90,65)
    )

# PLAYER AIRCRAFT
player = Entity(position=(0,35,0), rotation=(0,0,0))
Entity(parent=player, model='cube', scale=(2,1,10), color=color.rgb(65,75,85))
Entity(parent=player, model='cube', position=(0,0,0), scale=(13,0.3,2.5), color=color.rgb(75,85,95))
Entity(parent=player, model='cube', position=(0,1,-4), scale=(0.4,2,2), color=color.dark_gray)
Entity(parent=player, model='sphere', position=(0,0.8,2), scale=(1.2,0.8,2), color=color.azure)
for x in [-0.7,0.7]:
    Entity(parent=player, model='cylinder', position=(x,-0.4,-4), scale=(0.35,1.2,0.35), color=color.dark_gray)

# Camera
camera.position=(0,45,-35)
camera.fov=90

# Targets
targets=[]
for i in range(25):
    t=Entity(
        model='cube',
        position=(random.randint(-300,300), random.randint(10,100), random.randint(80,500)),
        scale=(8,8,8),
        color=color.red,
        collider='box'
    )
    targets.append(t)

# HUD
score=0
speed=100
laser_cooldown=0
missile_cooldown=0

hud=Text(text='', position=(-0.85,0.45), scale=1.2, color=color.white)
message=Text(text='SKY WARRIOR 3D', position=(-0.15,0.43), scale=1.5, color=color.yellow)

projectiles=[]

def fire_laser():
    global laser_cooldown
    if laser_cooldown>0: return
    laser_cooldown=0.18
    p=Entity(model='sphere', position=player.position+player.forward*6, scale=0.7, color=color.cyan)
    p.velocity=player.forward*450
    p.kind='laser'
    p.life=3
    projectiles.append(p)

def fire_missile():
    global missile_cooldown
    if missile_cooldown>0: return
    missile_cooldown=1.2
    p=Entity(model='cube', position=player.position+player.forward*5, scale=(0.5,0.5,2), color=color.orange)
    p.velocity=player.forward*220
    p.kind='missile'
    p.life=6
    projectiles.append(p)

def input(key):
    if key=='space': fire_laser()
    if key=='f': fire_missile()

def update():
    global speed,score,laser_cooldown,missile_cooldown
    dt=time.dt
    laser_cooldown=max(0,laser_cooldown-dt)
    missile_cooldown=max(0,missile_cooldown-dt)

    if held_keys['w']: player.rotation_x-=45*dt
    if held_keys['s']: player.rotation_x+=45*dt
    if held_keys['a']: player.rotation_y-=65*dt
    if held_keys['d']: player.rotation_y+=65*dt
    if held_keys['q']: speed=max(30,speed-60*dt)
    if held_keys['e']: speed=min(300,speed+60*dt)

    player.position += player.forward*speed*dt
    player.y=max(2,player.y)

    desired=player.position-player.forward*35+Vec3(0,12,0)
    camera.position=lerp(camera.position,desired,dt*3)
    camera.look_at(player.position+player.forward*15)

    for p in projectiles[:]:
        p.position += p.velocity*dt
        p.life-=dt
        for t in targets[:]:
            if distance(p.position,t.position)<8:
                destroy(t)
                targets.remove(t)
                destroy(p)
                projectiles.remove(p)
                score+=100
                break
        if p in projectiles and p.life<=0:
            destroy(p)
            projectiles.remove(p)

    hud.text=f'SPEED: {int(speed)}\nSCORE: {score}\nTARGETS: {len(targets)}\nLASER: SPACE\nMISSILE: F\nFLIGHT: W S A D'

app.run()
