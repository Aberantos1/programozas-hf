import json  
import os  
import pygame  
from board import Board


SAVE_FILE = "savegame.json"  # A mentett játékállás fájlneve

# Csempeszínek pirostól sárgáig: ((háttér_RGB), (szöveg_RGB))
TILE_STYLES = {
    0:    ((205, 193, 180), (60, 55, 50)),     # Üres mező: halvány szürkés-bézs
    2:    ((235, 75, 75),   (255, 255, 255)),  # 2: piros korall, fehér szöveggel
    4:    ((240, 100, 70),  (255, 255, 255)),  # 4: meleg vöröses-narancs
    8:    ((245, 125, 65),  (255, 255, 255)),  # 8: narancsosabb tónus
    16:   ((248, 150, 60),  (255, 255, 255)),  # 16: világosabb narancs
    32:   ((250, 175, 55),  (255, 255, 255)),  # 32: borostyán / mély sárga
    64:   ((252, 198, 50),  (255, 255, 255)),  # 64: sötét sárga
    128:  ((253, 215, 55),  (50, 45, 35)),     # 128: sárga, sötét szöveggel
    256:  ((254, 226, 70),  (50, 45, 35)),     # 256: világosabb sárga
    512:  ((255, 235, 90),  (50, 45, 35)),     # 512: arany
    1024: ((255, 242, 115), (50, 45, 35)),     # 1024: halvány arany
    2048: ((255, 248, 140), (40, 35, 25)),     # 2048: legsárgábbsárga
}


def get_tile_style(value):  # Visszaadja egy adott csempeértékhez tartozó háttér- és szövegszínt
    if value in TILE_STYLES:  # Ha előre definiált érték
        return TILE_STYLES[value]  # Visszaadjuk a hozzá tartozó színpárt
    if value == 0:  # Biztonsági tartalék üres mezőre
        return ((205, 193, 180), (60, 55, 50))
    return ((255, 250, 170), (40, 35, 25))  # 2048 feletti értékekhez is világos sárga tónus


class Game:  # A játékablakot, eseményeket, mentést és kirajzolást irányító osztály
    def __init__(self):  # Konstruktor: inicializálja a Pygame-et és a játékállapotot
        pygame.init()  # Pygame alrendszerek indítása
        self.cell_size = 100  # Egy csempe szélessége és magassága pixelben
        self.gap = 8  # Hézag a csempék és a szél között pixelben
        self.top_height = 80  # Felső sáv magassága a pontoknak és súgónak
        self.width = self.cell_size * 4 + self.gap * 5  # Teljes ablakszélesség
        self.height = self.top_height + self.cell_size * 4 + self.gap * 5  # Teljes ablakmagasság
        self.screen = pygame.display.set_mode((self.width, self.height))  # Ablak létrehozása
        pygame.display.set_caption("2048")  # Ablak címsora
        self.title_font = pygame.font.SysFont(None, 54)  # Nagyobb címsor betűtípus a kezdő képernyőhöz
        self.font = pygame.font.SysFont(None, 42)  # Csempék számaihoz és főbb feliratokhoz használt betűtípus
        self.small_font = pygame.font.SysFont(None, 24)  # Kisebb betűtípus a fejléchez és üzenetekhez
        self.clock = pygame.time.Clock()  # Időzítő a fix képkockasebességhez (FPS)
        self.running = True  # Főciklus futását vezérlő logikai változó
        self.show_start_screen = True  # Induláskor először a kezdő üdvözlő képernyő jelenik meg
        self.high_score = self.load_high_score()  # Rekordpontszám betöltése fájlból
        self.board = self.load_game()  # Mentett játékállás betöltése (vagy új tábla létrehozása)
        self.game_over = not self.board.can_move()  # Igaz, ha a betöltött táblán már nincs lépés
        self.status_message = ""  # Rövid visszajelző szöveg (pl. "Mentve (S)")
        self.status_timer = 0  # Hány képkockáig (frame-ig) látszódjon a visszajelző szöveg

    def show_status(self, text, duration_frames=45):  # Rövid ideig megjelenő státuszüzenet beállítása
        self.status_message = text  # Kiírandó szöveg
        self.status_timer = duration_frames  # Visszaszámláló beállítása (30 FPS mellett ~1,5 mp)

    def load_high_score(self):  # Rekordpontszám beolvasása a highscore.txt fájlból
        try:
            with open("highscore.txt", "r") as file:  # Fájl megnyitása olvasásra
                return int(file.read())  # Szöveg egész számmá alakítása
        except (FileNotFoundError, ValueError):  # Ha nincs fájl vagy hibás a tartalma
            return 0  # Alapértelmezett rekord: 0

    def save_high_score(self):  # Rekordpontszám kiírása a highscore.txt fájlba
        with open("highscore.txt", "w") as file:  # Fájl megnyitása írásra (felülírja)
            file.write(str(self.high_score))  # Rekord kiírása szövegként

    def is_valid_grid(self, grid):  # Ellenőrzi, hogy a betöltött rács tényleg érvényes 4x4-es egész-e
        if not isinstance(grid, list) or len(grid) != 4:  # Kell hogy lista legyen, 4 sorral
            return False
        for row in grid:  # Minden sort megvizsgálunk
            if not isinstance(row, list) or len(row) != 4:  # Minden sornak 4 elemű listának kell lennie
                return False
            for cell in row:  # Minden mezőt megvizsgálunk
                # Pythonban a bool az int alosztálya, ezért kiszűrjük a True/False értékeket és a negatív számokat
                if not isinstance(cell, int) or isinstance(cell, bool) or cell < 0:
                    return False
        return True  # Minden ellenőrzés sikeres

    def load_game(self):  # Mentett játékállás betöltése a savegame.json fájlból
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as file:  # JSON fájl megnyitása
                data = json.load(file)  # JSON beolvasása Python szótárrá

            grid = data.get("grid")  # Rács kiolvasása
            score = data.get("score")  # Pontszám kiolvasása

            if not self.is_valid_grid(grid):  # Ha a rács sérült/érvénytelen
                return Board()  # Új táblával indulunk
            if not isinstance(score, int) or isinstance(score, bool) or score < 0:  # Ha a pontszám érvénytelen
                return Board()  # Új táblával indulunk

            board = Board.from_dict({"grid": grid, "score": score})  # Board visszaállítása a mentett adatokból
            if board.score > self.high_score:  # Ha a mentett pontszám magasabb, mint a rekord
                self.high_score = board.score  # Rekord frissítése
                self.save_high_score()  # Rekord mentése fájlba
            return board  # Visszatér a betöltött táblával
        except (FileNotFoundError, json.JSONDecodeError, KeyError, TypeError, ValueError, AttributeError):  # Bármilyen hiba esetén
            return Board()  # Biztonságosan új játékot indítunk kivétel helyett

    def save_game(self, notify=False):  # Játékállás mentése atomi fájlcserével
        payload = self.board.to_dict()  # Mentendő adatok (grid + score) lekérése
        tmp_file = SAVE_FILE + ".tmp"  # Ideiglenes fájlnév
        with open(tmp_file, "w", encoding="utf-8") as file:  # Először ideiglenes fájlba írunk
            json.dump(payload, file, indent=2)  # Szépen formázott JSON kiírása
        os.replace(tmp_file, SAVE_FILE)  # Egy mozdulattal felülírjuk a végleges mentésfájlt
        if notify:  # Ha kézi mentés történt (S gomb)
            self.show_status("Mentve (S)")  # Visszajelzés megjelenítése

    def clear_save_game(self):  # Mentésfájl törlése (pl. game over vagy új játék esetén)
        try:
            os.remove(SAVE_FILE)  # Fájl eltávolítása
        except FileNotFoundError:  # Ha már nem létezett a fájl
            pass  # Nem okoz hibát

    def reload_saved_game(self):  # Mentett állás kézi visszatöltése (L gomb)
        if not os.path.exists(SAVE_FILE):  # Ha nincs mentésfájl a lemezen
            self.show_status("Nincs mentes")  # Értesítjük a játékost
            return
        self.board = self.load_game()  # Visszatöltjük a mentett táblát
        self.game_over = not self.board.can_move()  # Frissítjük a game_over állapotot
        self.show_status("Betoltve (L)")  # Visszajelzés a sikeres betöltésről

    def restart_game(self):  # Új játék indítása (R gomb)
        self.board.reset()  # Tábla és pontszám nullázása + 2 új kezdő csempe
        self.game_over = False  # Game over állapot törlése
        self.clear_save_game()  # Előző aktív mentés törlése
        self.show_status("Uj jatek (R)")  # Visszajelzés az új játékról

    def handle_key(self, key):  # Billentyűleütések kezelése játék közben
        if key == pygame.K_s:  # 'S' billentyű: kézi mentés
            self.save_game(notify=True)
            return
        if key == pygame.K_l:  # 'L' billentyű: mentés visszatöltése
            self.reload_saved_game()
            return
        if key == pygame.K_r:  # 'R' billentyű: új játék indítása
            self.restart_game()
            return

        if self.game_over:  # Ha vége a játéknak, nyilakkal már nem lépünk
            return

        changed = False  # Jelzi, hogy az adott irányba történt-e elmozdulás/összevonás
        if key == pygame.K_LEFT:  # Bal nyíl
            changed = self.board.move_left()
        elif key == pygame.K_RIGHT:  # Jobb nyíl
            changed = self.board.move_right()
        elif key == pygame.K_UP:  # Fel nyíl
            changed = self.board.move_up()
        elif key == pygame.K_DOWN:  # Le nyíl
            changed = self.board.move_down()

        if changed:  # Csak akkor jön új csempe és pontfrissítés, ha tényleg változott a tábla
            self.board.add_tile()  # Új 2-es vagy 4-es csempe lehelyezése
            if self.board.score > self.high_score:  # Új rekord ellenőrzése
                self.high_score = self.board.score  # Rekord frissítése
                self.save_high_score()  # Rekord kiírása fájlba
            if not self.board.can_move():  # Ha a lépés után már nincs több lehetséges lépés
                self.game_over = True  # Játék vége állapot
                self.clear_save_game()  # Elfogyott parti mentésének törlése
            else:
                self.save_game(notify=False)  # Automatikus mentés a következő folytatáshoz

    def draw_start_screen(self):  # Üdvözlő kezdő képernyő kirajzolása
        self.screen.fill((250, 248, 239))  # Világos krémszínű háttér

        # Dekoratív díszítő csempék a kezdő képernyő tetején
        preview_values = [2, 8, 64, 2048]  # Példa értékek a színátmenet bemutatásához
        preview_size = 64  # Kis előnézeti csempe mérete
        preview_gap = 10  # Hézag a díszítő csempék között
        total_preview_w = preview_size * 4 + preview_gap * 3  # Teljes sáv szélessége
        start_x = (self.width - total_preview_w) // 2  # Vízszintes középre igazítás
        preview_y = 65  # Függőleges pozíció felül

        for idx, val in enumerate(preview_values):  # 4 előnézeti csempe kirajzolása
            x = start_x + idx * (preview_size + preview_gap)  # Csempe X koordinátája
            bg_color, fg_color = get_tile_style(val)  # Csempe és szám színe
            pygame.draw.rect(  # Lekerekített csempe rajzolása
                self.screen,
                bg_color,
                (x, preview_y, preview_size, preview_size),
                border_radius=6,
            )
            num_surf = self.small_font.render(str(val), True, fg_color)  # Szám renderelése
            num_rect = num_surf.get_rect(center=(x + preview_size // 2, preview_y + preview_size // 2))  # Középre
            self.screen.blit(num_surf, num_rect)  # Szám kirajzolása

        title_surf = self.title_font.render("2048", True, (180, 50, 45))  # Nagy játékcím pirosas árnyalattal
        title_rect = title_surf.get_rect(center=(self.width // 2, 175))  # Cím középre igazítása
        self.screen.blit(title_surf, title_rect)  # Cím kirajzolása

        welcome_surf = self.font.render("Udvozollek a jatekomban!", True, (50, 45, 40))  # Üdvözlő főszöveg
        welcome_rect = welcome_surf.get_rect(center=(self.width // 2, 235))  # Üdvözlő szöveg középre
        self.screen.blit(welcome_surf, welcome_rect)  # Üdvözlő szöveg kirajzolása

        subtitle_surf = self.small_font.render(  # Rövid leírás a célról
            "Huzd ossze a szamokat a 2048-as csempeig!", True, (100, 95, 85)
        )
        subtitle_rect = subtitle_surf.get_rect(center=(self.width // 2, 280))  # Leírás középre igazítása
        self.screen.blit(subtitle_surf, subtitle_rect)  # Leírás kirajzolása

        start_hint_surf = self.font.render("Nyomj egy gombot a kezdéshez", True, (210, 120, 35))  # Indítási felhívás
        start_hint_rect = start_hint_surf.get_rect(center=(self.width // 2, 355))  # Felhívás középre
        self.screen.blit(start_hint_surf, start_hint_rect)  # Felhívás kirajzolása

        controls_surf = self.small_font.render(  # Hasznos billentyűk felsorolása alul
            "Nyilak: Lepes   S: Mentes   L: Betoltes   R: Uj", True, (110, 105, 100)
        )
        controls_rect = controls_surf.get_rect(center=(self.width // 2, 420))  # Alsó súgó középre
        self.screen.blit(controls_surf, controls_rect)  # Alsó súgó kirajzolása

        pygame.display.flip()  # Kezdő képernyő megjelenítése

    def draw(self):  # A játékteret kirajzoló metódus
        if self.show_start_screen:  # Ha még a kezdő képernyőn vagyunk
            self.draw_start_screen()  # Kezdő képernyő kirajzolása
            return  # Ilyenkor még nem rajzoljuk ki a táblát

        self.screen.fill((250, 248, 239))  # Háttér kitöltése világos krémszínnel
        score_text = self.small_font.render(  # Aktuális pontszám és rekord szövegének renderelése
            "Pont: " + str(self.board.score) + "   Rekord: " + str(self.high_score),
            True, (50, 50, 50)
        )
        self.screen.blit(score_text, (self.gap, 16))  # Pontszám kirajzolása a bal felső sarokba

        hint_text = self.small_font.render(  # Rövid billentyűsúgó renderelése
            "S: Mentes   L: Betoltes   R: Uj",
            True, (110, 105, 100)
        )
        self.screen.blit(hint_text, (self.gap, 44))  # Súgó kirajzolása a pontszám alá

        if self.status_timer > 0:  # Ha van aktív státuszüzenet
            status_surf = self.small_font.render(self.status_message, True, (40, 120, 60))  # Zöldes visszajelzés
            status_rect = status_surf.get_rect(topright=(self.width - self.gap, 16))  # Jobb felső igazítás
            self.screen.blit(status_surf, status_rect)  # Üzenet kirajzolása
            self.status_timer -= 1  # Hátralévő megjelenítési idő csökkentése

        for row in range(4):  # 4x4-es rács csempéinek kirajzolása
            for column in range(4):
                x = self.gap + column * (self.cell_size + self.gap)  # Csempe bal felső X koordinátája
                y = self.top_height + self.gap + row * (self.cell_size + self.gap)  # Csempe bal felső Y koordinátája
                value = self.board.grid[row][column]  # Aktuális mező értéke
                bg_color, fg_color = get_tile_style(value)  # Csempe és szám színe az érték alapján

                pygame.draw.rect(  # Lekerekített sarkú csempe kirajzolása
                    self.screen,
                    bg_color,
                    (x, y, self.cell_size, self.cell_size),
                    border_radius=6,
                )

                if value != 0:  # Üres (0) mezőre nem írunk számot
                    number_text = self.font.render(str(value), True, fg_color)  # Szám renderelése
                    text_rect = number_text.get_rect(  # Középre igazítjuk a csempén belül
                        center=(x + self.cell_size // 2,
                                y + self.cell_size // 2)
                    )
                    self.screen.blit(number_text, text_rect)  # Szám kirajzolása

        if self.game_over:  # Game over réteg kirajzolása, ha vége a játéknak
            overlay = pygame.Surface((self.width, self.height - self.top_height), pygame.SRCALPHA)  # Áttetsző réteg
            overlay.fill((250, 248, 239, 190))  # Halvány fátyol a tábla fölé
            self.screen.blit(overlay, (0, self.top_height))  # Réteg ráhelyezése a táblára

            message = self.font.render("Vege a jateknak!", True, (180, 40, 40))  # Piros figyelmeztető felirat
            msg_rect = message.get_rect(  # Középre igazítás a tábla területén
                center=(self.width // 2, self.top_height + (self.height - self.top_height) // 2 - 15)
            )
            self.screen.blit(message, msg_rect)  # Felirat kirajzolása

            sub_msg = self.small_font.render("Nyomj R-t az ujrainditashoz", True, (60, 55, 50))  # Újraindítási tipp
            sub_rect = sub_msg.get_rect(  # Középre igazítás a fő felirat alatt
                center=(self.width // 2, self.top_height + (self.height - self.top_height) // 2 + 22)
            )
            self.screen.blit(sub_msg, sub_rect)  # Tipp kirajzolása

        pygame.display.flip()  # Az elkészült képkocka megjelenítése az ablakban

    def run(self):  # A játék főciklusa
        while self.running:  # Addig fut, amíg be nem zárják az ablakot
            for event in pygame.event.get():  # Eseménysor feldolgozása
                if event.type == pygame.QUIT:  # Ablak bezárása (X gomb)
                    self.running = False  # Kilépés a főciklusból
                elif event.type == pygame.KEYDOWN:  # Bármely billentyű lenyomása
                    if self.show_start_screen:  # Ha a kezdő képernyőn vagyunk
                        self.show_start_screen = False  # Bármilyen gombra átvált a játékra
                    else:
                        self.handle_key(event.key)  # Játék közbeni billentyű kezelése

            self.draw()  # Aktuális képernyő (kezdő vagy játék) kirajzolása
            self.clock.tick(30)  # Legfeljebb 30 FPS-re korlátozza a ciklust

        self.save_high_score()  # Kilépés előtt biztosan elmentjük a rekordot
        pygame.quit()  # Pygame bezárása és erőforrások felszabadítása


Game().run()  # A játék példányosítása és elindítása
