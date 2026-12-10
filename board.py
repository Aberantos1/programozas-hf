import random  # Véletlenszám-generáláshoz (új csempe helye és értéke)


class Board:  # A 4x4-es 2048-as játéktábla és a pontszám logikáját kezelő osztály
    def __init__(self):  # Konstruktor: új táblát hoz létre
        self.grid = []  # Üres lista, ebbe kerülnek majd a sorok
        for row_number in range(4):  # 4 sort hozunk létre (0..3)
            row = [0, 0, 0, 0]  # Egy sor 4 darab 0-val (üres mezőkkel)
            self.grid.append(row)  # Hozzáadjuk a sort a rácshoz
        self.score = 0  # Aktuális pontszám nullázása
        self.add_tile()  # Első kezdő csempe (2 vagy 4) lehelyezése
        self.add_tile()  # Második kezdő csempe lehelyezése

    def reset(self):  # Meglévő Board példány alaphelyzetbe állítása új játékhoz
        self.grid = [[0, 0, 0, 0] for _ in range(4)]  # Új 4x4-es nullás rács
        self.score = 0  # Pontszám nullázása
        self.add_tile()  # Első új kezdő csempe
        self.add_tile()  # Második új kezdő csempe

    def to_dict(self):  # A tábla és a pontszám szótárrá alakítása mentéshez
        return {
            "grid": [row[:] for row in self.grid],  # Rács másolata (hogy ne legyen közös referencia)
            "score": self.score,  # Aktuális pontszám
        }

    @classmethod
    def from_dict(cls, data):  # Board objektum létrehozása mentett szótárból
        board = cls.__new__(cls)  # Példányosítás __init__ futtatása nélkül (ne írja felül a táblát)
        board.grid = [row[:] for row in data["grid"]]  # Mentett rács soronkénti másolása
        board.score = int(data["score"])  # Mentett pontszám egész számmá alakítva
        return board  # Visszaadja a visszaállított Board objektumot

    def add_tile(self):  # Új 2-es vagy 4-es csempét rak egy véletlen üres mezőre
        empty_cells = []  # Üres mezők (sor, oszlop) koordinátáinak listája

        for row in range(4):  # Végigmegyünk a sorokon
            for column in range(4):  # Végigmegyünk az oszlopokon
                if self.grid[row][column] == 0:  # Ha a mező üres (0)
                    empty_cells.append((row, column))  # Felvesszük a jelöltek közé

        if len(empty_cells) > 0:  # Csak akkor rakunk le csempét, ha van szabad hely
            row, column = random.choice(empty_cells)  # Véletlen üres mező kiválasztása
            if random.randint(1, 10) == 1:  # 10% esély (1 a 10-ből), hogy 4-es lesz
                self.grid[row][column] = 4  # 4-es csempe lehelyezése
            else:  # 90% eséllyel 2-es lesz
                self.grid[row][column] = 2  # 2-es csempe lehelyezése

    def move_row_left(self, row):  # Egyetlen sort tol balra és von össze azonos szomszédokat
        numbers = []  # Csak a nem-nulla elemeket gyűjti össze sorrendben
        for number in row:  # Végigmegy a sor elemein
            if number != 0:  # A nullákat kihagyjuk (így „csúsznak” balra a számok)
                numbers.append(number)  # Nem-nulla szám hozzáadása

        merged = []  # Az összevonás és tömörítés utáni sor elemei
        index = 0  # Aktuális pozíció a `numbers` listában
        while index < len(numbers):  # Addig megyünk, amíg van feldolgozatlan szám
            # Ha van jobb oldali szomszéd ÉS a két szomszédos szám egyenlő: összevonjuk
            if index + 1 < len(numbers) and numbers[index] == numbers[index + 1]:
                new_number = numbers[index] * 2  # Két egyenlő szám összevonása (duplázás)
                merged.append(new_number)  # Új összevont csempe felvétele
                self.score = self.score + new_number  # Pontszám növelése az összevont értékkel
                index = index + 2  # Két elemet felhasználtunk, ezért kettőt lépünk előre
            else:  # Ha nem vonható össze az aktuális elem
                merged.append(numbers[index])  # Változatlanul átmásoljuk
                index = index + 1  # Egy elemmel lépünk tovább

        while len(merged) < 4:  # A hiányzó helyeket a sor végén nullákkal töltjük fel
            merged.append(0)  # Üres mező hozzáadása jobb oldalon
        return merged  # Visszaadja az új, 4 elemű sort

    def move_left(self):  # Az egész táblát balra tolja
        changed = False  # Jelzi, változott-e bármelyik sor
        for row_number in range(4):  # Mind a 4 soron végigmegy
            old_row = self.grid[row_number][:]  # Eredeti sor másolata összehasonlításhoz
            self.grid[row_number] = self.move_row_left(old_row)  # Sor balra mozgatása
            if self.grid[row_number] != old_row:  # Ha eltér a régitől, volt mozgás/összevonás
                changed = True  # Jelöljük, hogy történt változás
        return changed  # Igaz, ha legalább egy sor változott

    def move_right(self):  # Az egész táblát jobbra tolja (megfordítva balra tolja, majd visszafordítja)
        changed = False  # Jelzi, változott-e bármelyik sor
        for row_number in range(4):  # Mind a 4 soron végigmegy
            old_row = self.grid[row_number][:]  # Eredeti sor másolata
            reversed_row = old_row[::-1]  # Sor megfordítása (így a jobb oldal lesz „balra”)
            moved_row = self.move_row_left(reversed_row)  # Balra tolás és összevonás
            self.grid[row_number] = moved_row[::-1]  # Visszafordítás eredeti irányba
            if self.grid[row_number] != old_row:  # Ha változott a sor
                changed = True  # Jelöljük a változást
        return changed  # Igaz, ha történt változás

    def move_up(self):  # Az egész táblát felfelé tolja (oszloponként dolgozik)
        changed = False  # Jelzi, változott-e bármelyik oszlop
        for column in range(4):  # Mind a 4 oszlopon végigmegy
            old_column = []  # Eredeti oszlop fentről lefelé
            for row in range(4):  # Kiolvassuk az oszlop elemeit
                old_column.append(self.grid[row][column])  # Következő elem az oszlopból
            new_column = self.move_row_left(old_column)  # „Balra” tolás = felfelé tolás
            for row in range(4):  # Visszaírjuk az új oszlopot a rácsba
                self.grid[row][column] = new_column[row]  # Egy-egy cella frissítése
            if new_column != old_column:  # Ha változott az oszlop
                changed = True  # Jelöljük a változást
        return changed  # Igaz, ha történt változás

    def move_down(self):  # Az egész táblát lefelé tolja (oszlopot megfordítva „balra” tolja)
        changed = False  # Jelzi, változott-e bármelyik oszlop
        for column in range(4):  # Mind a 4 oszlopon végigmegy
            old_column = []  # Eredeti oszlop fentről lefelé
            for row in range(4):  # Oszlop elemeinek kiolvasása
                old_column.append(self.grid[row][column])  # Következő elem az oszlopból
            reversed_column = old_column[::-1]  # Megfordítjuk (így az alja kerül előre)
            moved_column = self.move_row_left(reversed_column)  # Lefelé tolás + összevonás
            new_column = moved_column[::-1]  # Visszafordítjuk fentről lefelé sorrendbe
            for row in range(4):  # Visszaírjuk a rácsba
                self.grid[row][column] = new_column[row]  # Egy-egy cella frissítése
            if new_column != old_column:  # Ha változott az oszlop
                changed = True  # Jelöljük a változást
        return changed  # Igaz, ha történt változás

    def can_move(self):  # Megvizsgálja, van-e még lehetséges lépés a táblán
        for row in range(4):  # Első kör: van-e üres mező?
            for column in range(4):  # Oszlopok ellenőrzése
                if self.grid[row][column] == 0:  # Ha van legalább egy 0
                    return True  # Akkor lehet még lépni

        for row in range(4):  # Második kör: van-e két azonos szomszédos csempe?
            for column in range(4):  # Minden cellát megnézünk
                value = self.grid[row][column]  # Aktuális mező értéke
                if column < 3 and value == self.grid[row][column + 1]:  # Jobb szomszéd egyezik?
                    return True  # Összevonható -> lehet még lépni
                if row < 3 and value == self.grid[row + 1][column]:  # Alsó szomszéd egyezik?
                    return True  # Összevonható -> lehet még lépni
        return False  # Nincs üres mező és nincs összevonható pár -> game over