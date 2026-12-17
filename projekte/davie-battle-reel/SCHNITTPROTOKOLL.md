# Davie Battle – Instagram Reel

**Datei:** `davie_battle_reel_1080x1920.mp4` (1080×1920, 24 fps, 51,6 s, H.264 + AAC 256 kbit/s)

## Ton
- Tonspur = CapCut-Mix **unverändert** (Rap + Musik, 134 BPM), nur Lautstärke +3,2 dB auf −14,3 LUFS / −1,1 dBTP.
  Kein Kompressor, kein Limiter, kein Time-Stretch. Geprüft: Korrelation zum CapCut-Mix ≥ 0,9998 in jedem 1-s-Fenster, 0 Samples Versatz.
- Musik läuft durchgehend und endet vor „Kevin, ich scheiß drauf …“ – die letzte Line kommt trocken.

## Bild
- Komplett neu aus der Original-Bildschirmaufnahme aufgebaut, bildgenau synchron zum CapCut-Ton:
  | CapCut-Zeit | Original-Zeit |
  |---|---|
  | 0,00–5,21 s | 6,45–11,66 s |
  | 5,21–36,09 s | 19,67–50,55 s (Publikums-Unterbrechung raus) |
  | 36,09–51,58 s | 50,74–66,24 s |
- Jeder Ausschnitt 540×720 → **exakt 2× skaliert** (gleiche Schärfe in Nah- und Weitaufnahmen), schwarze Balken oben/unten.
- Gesichtsverfolgung (Davie rechts, Kevin links, Host Mitte); Schnitte zwischen Gesichtern auf den Beats, kleine Fokuswechsel als weiche Schwenks.
- Der 0,19-s-Sprung im Ton bei 36,09 s wird durch einen harten Bildschnitt verdeckt.

## Untertitel
- Wortgenau (Whisper large-v3 + Lautstärke-Feinkorrektur), aktuelles Wort gold, Inter Display Black.
- Platzierung x 136–942 / y 1259–1357: frei von Instagrams Button-Leiste und Caption-Bereich.
- Korrigiert: „auf sympathisch“, „heucheln“, „20:15“.

## Skripte (`scripts/`)
`transcribe.py` → `track.py` → `plan.py` (Schnittplan) → `subs.py` → `render.py`.
Pfade zeigen auf das Arbeitsverzeichnis der Session und müssen bei erneuter Nutzung angepasst werden.
