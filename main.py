from ursina import *
import random, os

def main():
    app = Ursina()

    window.title = "SKY WARRIOR 3D - DZ Edition"
    window.borderless = False
    window.fullscreen = False
    window.vsync = True
    window.exit_button.visible = False

    icon_path = os.path.join("assets", "app_icon.ico")
    if os.path.exists(icon_path):
        try:
            window.icon = icon_path
        except Exception:
            pass

    flag_tex = "assets/algeria_flag.png" if os.path.exists("assets/algeria_flag.png") else None

    # أصوات إطلاق النار والانفجار (مع حماية إن لم توجد)
    def load_snd(name):
        p = os.path.join("assets", name)
        return Audio(p, autoplay=False) if os.path.exists(p) else None

    snd_laser = load_snd("laser.wav")
    snd_missile = load_snd("missile.wav")
    snd_explode = load_snd("explosion.wav")

    # إعدادات المراحل الثلاث (كل مرحلة أسرع وأكثر أهدافاً ومناورات)
    STAGES = [
        {"name": "STAGE 1: SAHARA PATROL",  "targets": 12, "enemy_speed": 10, "sky": color.rgb(110, 175, 220), "ground": color.rgb(195, 150, 90)},
        {"name": "STAGE 2: ATLAS INTERCEPT", "targets": 18, "enemy_speed": 22, "sky": color.rgb(215, 130, 75),  "ground": color.rgb(155, 105, 65)},
        {"name": "STAGE 3: NIGHT STORM",     "targets": 24, "enemy_speed": 36, "sky": color.rgb(18, 28, 48),    "ground": color.rgb(45, 55, 65)},
    ]

    random.seed(15)
    Sky(color=STAGES[0]["sky"])

    # تقليل الكثافة لتفادي بطء سطح المكتب (بدلاً من 250 كياناً منفرداً)
    ground = Entity(
        model='plane', scale=(1400, 1, 1400), position=(0, -10, 0),
        color=STAGES[0]["ground"], texture='white_cube', texture_scale=(80, 80)
    )

    env_entities = []
    for _ in range(36):
        env_entities.append(Entity(
            model='cone',
            position=(random.randint(-550, 550), -10, random.randint(-550, 550)),
            scale=(random.randint(35, 95), random.randint(18, 65), random.randint(35, 95)),
            color=color.rgb(120, 95, 70)
        ))

    # طائرة اللاعب + علم الجزائر على الذيل
    player = Entity(position=(0, 35, 0), rotation=(0, 0, 0))
    Entity(parent=player, model='cube', scale=(2.2, 1.1, 10.5), color=color.rgb(55, 68, 82))
    Entity(parent=player, model='cube', position=(0, 0, 0), scale=(13.5, 0.32, 2.6), color=color.rgb(75, 90, 105))
    Entity(parent=player, model='cube', position=(0, 1.2, -4.1), scale=(0.35, 2.4, 2.2),
           texture=flag_tex if flag_tex else None, color=color.white if flag_tex else color.green)
    Entity(parent=player, model='sphere', position=(0, 0.85, 2.2), scale=(1.2, 0.8, 2.2), color=color.azure)
    for x in (-0.75, 0.75):
        Entity(parent=player, model='cylinder', position=(x, -0.35, -4.2), scale=(0.38, 1.2, 0.38), color=color.dark_gray)

    camera.fov = 85

    state = {"stage": 0, "score": 0, "speed": 110.0, "laser_cd": 0.0, "missile_cd": 0.0, "cleared": False}
    targets = []
    projectiles = []

    def spawn_stage(idx):
        for t in targets:
            destroy(t)
        targets.clear()
        cfg = STAGES[idx]
        ground.color = cfg["ground"]
        window.color = cfg["sky"]
        for _ in range(cfg["targets"]):
            t = Entity(
                model='cube',
                position=(random.randint(-320, 320), random.randint(15, 110), player.z + random.randint(140, 520)),
                scale=(8, 5, 10),
                color=color.red if idx == 0 else (color.orange if idx == 1 else color.magenta)
            )
            t.drift = random.choice([-1, 1]) * cfg["enemy_speed"]
            targets.append(t)
        banner.text = cfg["name"]
        banner.color = color.yellow
        invoke(setattr, banner, 'text', '', delay=3.0)

    hud = Text(text='', position=(-0.86, 0.46), scale=1.15, color=color.white)
    banner = Text(text='', position=(-0.35, 0.25), scale=2.0, color=color.yellow)

    spawn_stage(0)

    def fire_laser():
        if state["laser_cd"] > 0:
            return
        state["laser_cd"] = 0.16
        if snd_laser:
            snd_laser.play()
        p = Entity(model='sphere', position=player.position + player.forward * 6.5, scale=0.8, color=color.cyan)
        p.velocity = player.forward * 480
        p.kind = 'laser'
        p.life = 2.2
        projectiles.append(p)

    def fire_missile():
        if state["missile_cd"] > 0:
            return
        state["missile_cd"] = 1.0
        if snd_missile:
            snd_missile.play()
        p = Entity(model='cube', position=player.position + player.forward * 5.5, scale=(0.55, 0.55, 2.4), color=color.orange)
        p.velocity = player.forward * 250
        p.kind = 'missile'
        p.life = 4.5
        projectiles.append(p)

    def input(key):
        if key == 'space':
            fire_laser()
        elif key == 'f':
            fire_missile()
        elif key == 'escape':
            application.quit()

    def update():
        dt = min(time.dt, 0.05)  # يمنع القفزات والتعليق بعد تجمّد الإطار
        state["laser_cd"] = max(0.0, state["laser_cd"] - dt)
        state["missile_cd"] = max(0.0, state["missile_cd"] - dt)

        if held_keys['w']: player.rotation_x -= 48 * dt
        if held_keys['s']: player.rotation_x += 48 * dt
        if held_keys['a']: player.rotation_y -= 70 * dt
        if held_keys['d']: player.rotation_y += 70 * dt
        if held_keys['q']: state["speed"] = max(40.0, state["speed"] - 70 * dt)
        if held_keys['e']: state["speed"] = min(320.0, state["speed"] + 70 * dt)

        player.position += player.forward * state["speed"] * dt
        player.y = max(3.0, player.y)

        # إعادة تدوير الجبال حول اللاعب للحفاظ على ثبات الأداء
        for e in env_entities:
            if e.z < player.z - 450:
                e.z = player.z + random.randint(450, 750)
                e.x = player.x + random.randint(-550, 550)

        desired = player.position - player.forward * 34 + Vec3(0, 11, 0)
        camera.position = lerp(camera.position, desired, min(1.0, dt * 5))
        camera.look_at(player.position + player.forward * 16)

        for t in targets:
            t.x += t.drift * dt
            if abs(t.x - player.x) > 380:
                t.drift *= -1

        for p in projectiles[:]:
            p.position += p.velocity * dt
            p.life -= dt
            hit = False
            for t in targets[:]:
                if distance(p.position, t.position) < 9.5:
                    if snd_explode:
                        snd_explode.play()
                    destroy(t)
                    targets.remove(t)
                    state["score"] += 100 * (state["stage"] + 1)
                    hit = True
                    break
            if hit or p.life <= 0:
                destroy(p)
                projectiles.remove(p)

        if not targets and not state["cleared"]:
            if state["stage"] + 1 < len(STAGES):
                state["stage"] += 1
                spawn_stage(state["stage"])
            else:
                state["cleared"] = True
                banner.text = "MISSION COMPLETE - DZ!"
                banner.color = color.lime

        hud.text = (
            f"STAGE: {state['stage']+1}/3   SCORE: {state['score']}\n"
            f"SPEED: {int(state['speed'])}   TARGETS: {len(targets)}\n"
            f"SPACE: LASER | F: MISSILE | WASD: FLY | Q/E: SPEED"
        )

    app.run()

if __name__ == "__main__":
    main()
