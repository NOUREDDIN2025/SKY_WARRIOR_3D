import math, os, wave, struct
from PIL import Image, ImageDraw

os.makedirs("assets", exist_ok=True)

def make_tone(path, freq_start, freq_end, duration=0.14, volume=0.45):
    sr = 22050
    n = int(sr * duration)
    with wave.open(path, "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        frames = bytearray()
        phase = 0.0
        for i in range(n):
            t = i / n
            freq = freq_start + (freq_end - freq_start) * t
            phase += 2.0 * math.pi * freq / sr
            env = (1.0 - t) ** 1.6
            val = int(max(-1.0, min(1.0, math.sin(phase) * env * volume)) * 32767)
            frames += struct.pack("<h", val)
        w.writeframes(frames)

make_tone("assets/laser.wav", 1450, 320, 0.12, 0.45)
make_tone("assets/missile.wav", 420, 110, 0.32, 0.55)
make_tone("assets/explosion.wav", 160, 38, 0.45, 0.70)

# علم الجزائر (أخضر / أبيض + هلال ونجمة حمراء)
w, h = 512, 340
flag = Image.new("RGBA", (w, h), (255, 255, 255, 255))
draw = ImageDraw.Draw(flag)
draw.rectangle([0, 0, w // 2, h], fill=(0, 114, 41, 255))
cx, cy = w // 2, h // 2
r_out, r_in = 86, 68
draw.ellipse([cx - r_out, cy - r_out, cx + r_out, cy + r_out], fill=(210, 16, 52, 255))
draw.ellipse([cx - r_in + 16, cy - r_in, cx + r_in + 16, cy + r_in], fill=(255, 255, 255, 255))
# إعادة تغطية النصف الأيسر للهلال والنجوم باللون الأخضر
green_mask = Image.new("RGBA", (w, h), (0, 0, 0, 0))
gm = ImageDraw.Draw(green_mask)
gm.rectangle([0, 0, w // 2, h], fill=(0, 114, 41, 255))
flag = Image.alpha_composite(flag, green_mask)
draw = ImageDraw.Draw(flag)
# نجمة حمراء بسيطة
star = []
for k in range(10):
    ang = -math.pi / 2 + k * math.pi / 5
    rad = 34 if k % 2 == 0 else 14
    star.append((cx + 18 + rad * math.cos(ang), cy + rad * math.sin(ang)))
draw.polygon(star, fill=(210, 16, 52, 255))
flag.save("assets/algeria_flag.png")

# أيقونة افتراضية احتياطية (يمكن استبدالها بأيقونة النانو بنانا المولّدة)
icon = Image.new("RGBA", (256, 256), (12, 24, 38, 255))
idraw = ImageDraw.Draw(icon)
idraw.polygon([(128, 26), (218, 198), (128, 168), (38, 198)], fill=(0, 114, 41, 255))
idraw.ellipse([96, 96, 160, 160], fill=(210, 16, 52, 255))
icon.save("assets/app_icon.ico", sizes=[(256, 256), (64, 64), (32, 32), (16, 16)])
print("Assets generated.")
