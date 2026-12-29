"""Logotipo inventado do MacLixo: um saco de lixo com um M. Grava dados/maclixo-m.png."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
im = Image.new('RGBA', (1000, 876)); d = ImageDraw.Draw(im)
d.polygon([(420, 190), (340, 40), (450, 90), (500, 20), (550, 90), (660, 40), (580, 190)], fill='#2f7d4f')
d.ellipse((130, 170, 870, 860), fill='#2f7d4f'); d.rounded_rectangle((390, 165, 610, 215), 22, fill='#f2ead2')
d.text((500, 535), 'M', fill='#f2ead2', anchor='mm', font=ImageFont.truetype('DejaVuSans-Bold.ttf', 470))
im.resize((250, 219), Image.Resampling.LANCZOS).save(Path(__file__).resolve().parent/'dados/maclixo-m.png')
