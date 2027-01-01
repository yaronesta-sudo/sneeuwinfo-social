# Hulpmiddelen voor posts

- `trendcards.py nl|fr <map>`: schermafbeelding van "Tendens dag 8–15" op /expert, gesneden in matrix.png, detail.png en bron.png. FR via de Franse versie van sneeuw.info (pushState naar /fr/expert, geen netwerkverzoek naar infoneige.be).
- `compose.py`: zet logo, titel, bron en voetregel rond matrix en detail (2496 px breed).
- `reel.py nl|fr <map> <uit.mp4>`: Reel 1080x1920, ±13 s, met bronvermelding. De cijfers in scène 3 (FAM) moeten bij elke run worden aangepast.
- `depthmap.py nl|fr <model> <t UTC> <view> <uit.png> [plaatsen]`: PNG-export van /weerkaarten (Ardennen · Eifel) met waarden op de kaart, bv. view `depth` (verwacht sneeuwdek) of `snowSum`. FR via pushState naar /fr/cartes-meteo.
- `radar.py nl|fr <regio of -> <uit.png>`: PNG-export ("Beeld downloaden") van /radar, met logo, tijd, legende en bron. Regio = begin van de knoptekst (NL: Benelux, Hoge Venen, Ardennen, Eifel, Sauerland; FR: Benelux, Hautes Fagnes, Ardenne, Eifel, Sauerland; `-` = Benelux). FR via pushState naar /fr/radar op sneeuw.info. Let op: het NL-adres is /radar, /sneeuwradar geeft een 404.
- `snowmap.py nl|fr <regio> <uit.png>`: PNG-export ("Beeld downloaden" → "Downloaden <regio>") van de sneeuwkaart, tab Sneeuwhoogte (ligt er nu), met logo, tijd, legende en bron. Regio NL: Benelux, Hoge Venen, Ardennen, Eifel, Sauerland; FR: Benelux, Hautes Fagnes, Ardenne, Eifel, Sauerland. FR via pushState naar /fr/carte-neige (infoneige-logo). Werkt in de cloud, getest 1 jan 2027.
- `assets/`: logo's en Space Grotesk (OFL).

Vereist: Python 3 met Playwright en Pillow, Google Chrome op /usr/bin/google-chrome, ffmpeg.
