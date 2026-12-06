# Meme Generator

To je majhna spletna aplikacija za izdelavo memov. Naložim sliko, napišem dve vrstici in dobim novo PNG sliko.

## Uporabljene tehnologije

Uporabil sem Python 3.12, Flask in Pillow. Docker zažene aplikacijo v kontejnerju.

## Datoteke

- `app.py` vsebuje obdelavo slike in zahtevek.
- `templates/index.html` vsebuje obrazec in rezultat.
- `static/style.css` uredi videz strani.
- `fonts/Anton-Regular.ttf` je pisava za tekst na memu.
- `Dockerfile` in `docker-compose.yml` sta za Docker.

## Zagon

V mapi projekta zgradi sliko:

```bash
docker build -t meme-generator .
```

Zaženi aplikacijo:

```bash
docker run -p 5000:5000 meme-generator
```

Odpri `http://localhost:5000` v brskalniku. Zagon ustaviš s `Ctrl+C`.

Lahko uporabiš tudi Compose:

```bash
docker compose up
```

`requirements.txt` namesti Flask in Pillow. Datoteka `.github/workflows/docker.yml` ob pushu zgradi Docker sliko.
