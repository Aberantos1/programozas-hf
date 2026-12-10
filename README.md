# Programozás HF - 2048

# Kedves Tesztelő!
A játékot 2026/2027/1 félév Programozás Tantárgy beadandójára írtam. 
A játék a 2048 játék újraírása. A szabályok megegyeznek az OG-val. Színes lapokat kell csúsztatni egy 4x4-es táblán, nyerés ha eléred a 2048-at

# Játék futtatása:
- A játékot a main.py futtatásával lehet elindítani
- A játékot az ablak bezárásával lehet leállítani (ezokból windowed only)

# Controls:
- arrows : Tálca döntése
- S : save (mentés)
- l : open saved game
- r : new game

# AI-használata: 
A játék az órai anyagok felhasználával készült, r/pygame posztok, valamin yt-n nézett tips & tricks videókból. Főleg hibák javítrására, oktatási célra, valamint önellenőrzés célal lett használva. A kód 90%-át én írtam, korábbi órai projektekből merítve.
AI által javasolt kódjavítási elemek:

AI javasolt elem  ->  mit javított  <- amit eredetileg használtam

- @classmethod  ->  példányt hoz létre __init__ nélkül, hogy ne kerüljön véletlen csempe a betöltött táblára  <-  b = Board(), majd b.grid = ..., b.score = ... felülírással
- os.replace + .tmp  ->  atomi mentés: ha írás közben áll le, a régi mentés ép marad  <-  sima open(SAVE_FILE, "w")
- json.load / json.dump  ->  szótár <-> szöveg  <-  soronként kiírt számok
- isinstance  ->  típusellenőrzés  <-  type(x) == int
- [::-1], row[:]  ->  megfordítás, másolás  <-  for ciklus
- pygame.SRCALPHA, border_radius  ->  áttetsző réteg, lekerekített sarok

# Known bugs:
- A nyílak random spammelésétől kicrashel a játék, de nem okoz törött mentést
- A játék indítás parancsikonról nem lehetséges a jelenlegi állapotban
