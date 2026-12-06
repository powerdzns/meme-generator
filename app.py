import base64
import os
import socket
import textwrap
from io import BytesIO
from pathlib import Path

from flask import Flask, render_template, request
from PIL import Image, ImageDraw, ImageFont, ImageOps, UnidentifiedImageError

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024
font_path = Path(__file__).parent / 'fonts' / 'Anton-Regular.ttf'
formats = {'JPEG', 'PNG', 'WEBP'}

def prikazi_nazaj(napaka=None, meme=None):
    return render_template('index.html', napaka=napaka, meme=meme, ime_kontejnerja=socket.gethostname())

def narisi_tekst(slika, besedilo, zgoraj):
    if not besedilo.strip():
        return
    risanje = ImageDraw.Draw(slika)
    meja = int(slika.width * 0.94)
    velikost = max(14, min(72, slika.width // 8))
    while True:
        pisava = ImageFont.truetype(str(font_path), velikost)
        sirina_znaka = max(1, int(velikost * 0.62))
        vrstice = textwrap.wrap(besedilo.upper(), width=max(1, meja // sirina_znaka), break_long_words=True)
        obroba = max(2, velikost // 12)
        okvirji = [risanje.textbbox((0, 0), vrstica, font=pisava, stroke_width=obroba) for vrstica in vrstice]
        if max((b[2] - b[0] for b in okvirji), default=0) <= meja or velikost <= 14:
            break
        velikost -= 2
    visine = [b[3] - b[1] for b in okvirji]
    skupaj = sum(visine) + 2 * max(0, len(vrstice) - 1)
    y = 12 if zgoraj else slika.height - 12 - skupaj
    for vrstica, okvir, visina in zip(vrstice, okvirji, visine):
        x = (slika.width - (okvir[2] - okvir[0])) // 2 - okvir[0]
        risanje.text((x, y - okvir[1]), vrstica, font=pisava, fill='white', stroke_width=obroba, stroke_fill='black')
        y += visina + 2

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'GET':
        return prikazi_nazaj()
    datoteka = request.files.get('slika')
    if datoteka is None or not datoteka.filename:
        return prikazi_nazaj('Najprej izberi sliko.'), 400
    try:
        with Image.open(datoteka.stream) as izvirnik:
            if izvirnik.format not in formats:
                return prikazi_nazaj('Uporabi JPG, PNG ali WebP sliko.'), 400
            slika = ImageOps.exif_transpose(izvirnik).convert('RGB')
    except (UnidentifiedImageError, OSError):
        return prikazi_nazaj('Datoteka ni veljavna slika.'), 400
    narisi_tekst(slika, request.form.get('zgornji_tekst', ''), True)
    narisi_tekst(slika, request.form.get('spodnji_tekst', ''), False)
    izhod = BytesIO()
    slika.save(izhod, format='PNG')
    meme = base64.b64encode(izhod.getvalue()).decode('ascii')
    return prikazi_nazaj(meme=meme)

@app.errorhandler(413)
def prevelika_datoteka(_napaka):
    return prikazi_nazaj('Slika je prevelika. Omejitev je 5 MB.'), 413


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
