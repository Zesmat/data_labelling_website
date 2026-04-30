import os
from PIL import Image, ImageDraw

dirs = ['images', 'labeled_images/eye_contact', 'labeled_images/looking_away', 'labeled_images/i_dont_know']
for d in dirs:
    os.makedirs(d, exist_ok=True)

for i in range(1, 11):
    img = Image.new('RGB', (400, 300), color = (73 + i*10, 109, 137))
    d = ImageDraw.Draw(img)
    d.text((150,150), f"Placeholder {i}", fill=(255,255,0))
    ext = '.jpg' if i % 2 == 0 else '.png'
    img.save(f"images/placeholder_{i}{ext}")

print("Directories and placeholder images created successfully.")
