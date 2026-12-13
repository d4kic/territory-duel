import tkinter as tk
from tkinter import filedialog
import random
import json

# konstante

MIN_N = 2
MAX_N = 30

MIN_K = 2
MAX_K = 15

NEUTRALNO, P1, P2 = 0, 1, 2

COVEK = "covek"
RACUNAR = "racunar"

PROTIV_RACUNARA = "protiv_racunara"
DVA_COVEKA = "dva_coveka"

PALETA_BOJA = [
    "#E96F50", "#F4CA58", "#A7D36A", "#9671C4",
    "#F5A04C", "#3FB6C4", "#4E79C8", "#D96BA5",
    "#8C564B", "#7F7F7F", "#17BECF", "#BCBD22",
    "#E377C2", "#2CA02C", "#1F77B4"
]

# BACKEND

def stanje_igre(n, k):
    clr = [[PALETA_BOJA[random.randrange(k)] for i in range(n)] for i in range(n)]
    if k == 2:
        clr[-1][-1] = clr[0][0]

    for pi, pj in ((0, 0), (n - 1, n - 1)):
        for si, sj in get_susedni(n, pi, pj):
            while clr[si][sj] in (clr[0][0], clr[-1][-1]):
                clr[si][sj] = PALETA_BOJA[random.randrange(k)]
    status_polja = [[NEUTRALNO] * n for i in range(n)]
    status_polja[0][0] = P1
    status_polja[-1][-1] = P2
    return clr, status_polja

def get_susedni(n, i, j):
    res = []
    for di, dj in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if 0 <= i + di < n and 0 <= j + dj < n:
            res.append((i + di, j + dj))
    return res

def get_potezi(clr, status_polja, na_potezu):
    if na_potezu == 0:
        return None

    potezi = set()
    for i in range(len(clr)):
        for j in range(len(clr)):
            if status_polja[i][j] == na_potezu:
                for si, sj in get_susedni(len(clr), i, j):
                    if status_polja[si][sj] != na_potezu:
                        potezi.add(clr[si][sj])
    return potezi

def broj_polja(status_polja, igrac):
    return sum(red.count(igrac) for red in status_polja)

def proveri_kraj(clr, status_polja, na_potezu):
    p1count = broj_polja(status_polja, P1)
    p2count = broj_polja(status_polja, P2)

    if p1count == 0:
        return P2
    if p2count == 0:
        return P1

    if not get_potezi(clr, status_polja, na_potezu):
        if p1count > p2count:
            return P1
        if p2count > p1count:
            return P2
        return None

    return None

def sacuvaj(putanja, clr, status_polja, na_potezu, paleta):
    n = len(clr)
    podaci = {
        "palette": {str(i): boja for i, boja in enumerate(paleta)},
        "board": [[[paleta.index(clr[i][j]), status_polja[i][j]] for j in range(n)] for i in range(n)],
        "current_player": na_potezu,
    }
    with open(putanja, "w") as f:
        json.dump(podaci, f)

def ucitaj(putanja):
    with open(putanja) as f:
        podaci = json.load(f)

    try:
        tabla = podaci["board"]
        na_potezu = podaci["current_player"]
        paleta = []
        for i in range(len(podaci["palette"])):
            paleta.append(podaci["palette"][str(i)])

        n = len(tabla)
        k = len(paleta)
        if not (MIN_N <= n <= MAX_N and MIN_K <= k <= MAX_K and na_potezu in (P1, P2)):
            return None

        clr = []
        status = []
        for red in tabla:
            if len(red) != n:
                return None
            clr_red = []
            status_red = []
            for polje in red:
                boja = polje[0]
                igrac = polje[1]
                if not 0 <= boja < k:
                    return None
                if igrac not in (NEUTRALNO, P1, P2):
                    return None
                clr_red.append(paleta[boja])
                status_red.append(igrac)
            clr.append(clr_red)
            status.append(status_red)
    except (KeyError, TypeError):
        return None

    return paleta, clr, status, na_potezu

# GUI

class IgraGUI:

    RAZMAK = 6
    SIRINA_BOJE = 40
    VISINA_BOJE = 30
    POMERAJ = 3

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Borba za teritoriju")
        self.root.resizable(False, False)

        self.n = 10
        self.k = 8

        # polje je [boja, vlasnik], vlasnik: 0 - neutralno, 1 - P1, 2 - P2
        self.clr = []
        self.vlasnici = []
        self.paleta = []

        self.na_potezu = P1
        self.tipovi = {}

        # boje koje se mogu izabrati, None znaci sve
        self.dozvoljene = None

        self.trenutna_boja_P1 = None
        self.trenutna_boja_P2 = None

        self.vel = 30

        self._ekran_parametara()

    #pokretanje

    def pokreni(self):
        self.root.mainloop()

    #pomocne metode za gui

    def _ocisti(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    #ekran za podesavanje

    def _ekran_parametara(self):
        self._ocisti()

        okvir = tk.Frame(self.root, padx=24, pady=20)
        okvir.pack()

        tk.Label(
            okvir,
            text="Borba za teritoriju",
            font=("Arial", 16, "bold")
        ).grid(row=0, column=0, columnspan=3, pady=(0, 15))

        # Dimenzija table

        self.n_var = tk.StringVar(value="10")

        tk.Label(
            okvir,
            text=f"Dimenzija table N ({MIN_N}-{MAX_N}):"
        ).grid(row=1, column=0, sticky="w", pady=4)

        tk.Spinbox(
            okvir, from_=MIN_N, to=MAX_N,
            textvariable=self.n_var, width=5
        ).grid(row=1, column=1, columnspan=2, sticky="w")

        # Broj boja

        self.k_var = tk.StringVar(value="8")

        tk.Label(
            okvir,
            text=f"Broj boja K ({MIN_K}-{MAX_K}):"
        ).grid(row=2, column=0, sticky="w", pady=4)

        tk.Spinbox(
            okvir, from_=MIN_K, to=MAX_K,
            textvariable=self.k_var, width=5
        ).grid(row=2, column=1, columnspan=2, sticky="w")

        # Rezim igre

        self.rezim_var = tk.StringVar(value=PROTIV_RACUNARA)

        tk.Label(okvir, text="Rezim:").grid(
            row=3, column=0, sticky="w", pady=(10, 0)
        )

        tk.Radiobutton(
            okvir, text="Protiv racunara",
            variable=self.rezim_var, value=PROTIV_RACUNARA,
            command=self._osvezi_izbor_tipa
        ).grid(row=3, column=1, sticky="w", pady=(10, 0))

        tk.Radiobutton(
            okvir, text="Dva coveka",
            variable=self.rezim_var, value=DVA_COVEKA,
            command=self._osvezi_izbor_tipa
        ).grid(row=3, column=2, sticky="w", pady=(10, 0))

        # Prvi igrac

        self.prvi_var = tk.IntVar(value=P1)

        tk.Label(okvir, text="Prvi na potezu:").grid(
            row=4, column=0, sticky="w"
        )

        tk.Radiobutton(
            okvir, text="P1 (crni)", variable=self.prvi_var, value=P1
        ).grid(row=4, column=1, sticky="w")

        tk.Radiobutton(
            okvir, text="P2 (beli)", variable=self.prvi_var, value=P2
        ).grid(row=4, column=2, sticky="w")

        # Tip prvog igraca

        self.tip_var = tk.StringVar(value=COVEK)

        tk.Label(okvir, text="Prvi igra:").grid(
            row=5, column=0, sticky="w"
        )

        self.rb_covek = tk.Radiobutton(
            okvir, text="Covek", variable=self.tip_var, value=COVEK
        )
        self.rb_covek.grid(row=5, column=1, sticky="w")

        self.rb_racunar = tk.Radiobutton(
            okvir, text="Racunar", variable=self.tip_var, value=RACUNAR
        )
        self.rb_racunar.grid(row=5, column=2, sticky="w")

        # Poruka o gresci

        self.greska = tk.Label(okvir, text="", fg="red")
        self.greska.grid(row=6, column=0, columnspan=3, pady=(8, 0))

        # Start dugme

        tk.Button(
            okvir, text="Start", width=12, command=self._start
        ).grid(row=7, column=0, columnspan=3, pady=(10, 0))

        #dugme za ucitavanje stare igre
        tk.Button(
            okvir, text="Ucitaj igru", width=12, command=self._ucitaj_igru
        ).grid(row=8, column=0, columnspan=3, pady=(5, 0))

    def _osvezi_izbor_tipa(self):
        stanje = "disabled" if self.rezim_var.get() == DVA_COVEKA else "normal"
        self.rb_covek.config(state=stanje)
        self.rb_racunar.config(state=stanje)

    #pocetak

    def _start(self):

        try:
            n = int(self.n_var.get())
            k = int(self.k_var.get())
        except ValueError:
            self.greska.config(text="N i K moraju biti celi brojevi.")
            return

        if not MIN_N <= n <= MAX_N:
            self.greska.config(text=f"N mora biti izmedju {MIN_N} i {MAX_N}.")
            return

        if not MIN_K <= k <= MAX_K:
            self.greska.config(text=f"K mora biti izmedju {MIN_K} i {MAX_K}.")
            return

        self.n = n
        self.k = k

        prvi = self.prvi_var.get()
        self._postavi_tipove()

        self.na_potezu = prvi
        self.paleta = PALETA_BOJA[:k]

        self.clr, self.vlasnici = stanje_igre(n, k)
        self.dozvoljene = get_potezi(self.clr, self.vlasnici, self.na_potezu)

        #ove vrednosti za trenutne boje se trebaju prebace u UCITAJ funkciju i da se ocitaju iz json fajl jana
        self.trenutna_boja_P1 = self.clr[0][0]
        self.trenutna_boja_P2 = self.clr[n - 1][n - 1]

        self._ekran_igre()

    def _postavi_tipove(self):
        prvi = self.prvi_var.get()
        drugi = P2 if prvi == P1 else P1

        if self.rezim_var.get() == DVA_COVEKA:
            self.tipovi = {P1: COVEK, P2: COVEK}
        else:
            prvi_tip = self.tip_var.get()
            drugi_tip = RACUNAR if prvi_tip == COVEK else COVEK
            self.tipovi = {prvi: prvi_tip, drugi: drugi_tip}

    #ucitavanje i cuvanje

    def _ucitaj_igru(self):
        putanja = filedialog.askopenfilename(filetypes=[("JSON", "*.json")])
        if not putanja:
            return

        try:
            rezultat = ucitaj(putanja)
        except (OSError, json.JSONDecodeError):
            rezultat = None

        if rezultat is None:
            self.greska.config(text="Neispravan fajl.")
            return

        self.paleta, self.clr, self.vlasnici, self.na_potezu = rezultat
        self.n = len(self.clr)
        self.k = len(self.paleta)

        self._postavi_tipove()
        self.dozvoljene = get_potezi(self.clr, self.vlasnici, self.na_potezu)

        self._ekran_igre()

    def _sacuvaj_igru(self):
        putanja = filedialog.asksaveasfilename(
            defaultextension=".json", filetypes=[("JSON", "*.json")]
        )
        if not putanja:
            return

        sacuvaj(putanja, self.clr, self.vlasnici, self.na_potezu, self.paleta)
        self.poruka.config(text="Igra sacuvana.")

    #main ekran

    def _ekran_igre(self):
        self._ocisti()

        self.vel = max(18, min(52, 660 // self.n))

        # Informacije o igracima

        self.status = tk.Label(self.root, font=("Arial", 11))
        self.status.pack(pady=(10, 0))

        self.rezultat = tk.Label(self.root, font=("Arial", 10), fg="#555")
        self.rezultat.pack(pady=(0, 5))

        # Tabla

        self.tabla_canvas = tk.Canvas(
            self.root,
            width=self.n * self.vel,
            height=self.n * self.vel,
            highlightthickness=0
        )
        self.tabla_canvas.pack(padx=12)

        # Paleta boja

        sirina_palete = self.k * (self.SIRINA_BOJE + self.RAZMAK) + self.POMERAJ

        self.paleta_canvas = tk.Canvas(
            self.root,
            width=sirina_palete,
            height=self.VISINA_BOJE + 2 * self.POMERAJ,
            highlightthickness=0
        )
        self.paleta_canvas.pack(pady=10)
        self.paleta_canvas.bind("<Button-1>", self._klik_paleta)

        # Poruke

        self.poruka = tk.Label(self.root, text="", fg="#333")
        self.poruka.pack(pady=3)

        # Nova igra

        tk.Button(
            self.root, text="Nova igra", command=self._ekran_parametara
        ).pack(pady=(5, 0))

        # Sacuvaj igru

        tk.Button(
            self.root, text="Sacuvaj", command=self._sacuvaj_igru
        ).pack(pady=(5, 10))

        self.prikazi()

    #prikaz stanja

    def prikazi(self):
        self._crtaj_tablu()
        self._crtaj_paletu()

        vel_p1 = broj_polja(self.vlasnici, P1)
        vel_p2 = broj_polja(self.vlasnici, P2)

        self.rezultat.config(
            text=f"P1 (crni): {vel_p1} polja   |   P2 (beli): {vel_p2} polja"
        )

        tip = self.tipovi[self.na_potezu]
        self.status.config(text=f"Na potezu: P{self.na_potezu} ({tip})")

        if tip == RACUNAR:
            self.poruka.config(text="Racunar je na potezu.")
        else:
            self.poruka.config(text="Izaberite boju iz palete.")

    #crtanje table

    def _crtaj_tablu(self):
        cv = self.tabla_canvas
        cv.delete("all")

        v = self.vel
        rad = max(3, v * 0.15)

        for r in range(self.n):
            for c in range(self.n):

                boja = self.clr[r][c]
                vlasnik = self.vlasnici[r][c]

                x = c * v
                y = r * v

                cv.create_rectangle(
                    x + 1, y + 1, x + v - 1, y + v - 1,
                    fill=boja,
                    outline=""
                )

                # tackice za vlasnika
                if vlasnik != NEUTRALNO:
                    cx = x + v / 2
                    cy = y + v / 2
                    ispuna = "black" if vlasnik == P1 else "white"
                    cv.create_oval(
                        cx - rad, cy - rad, cx + rad, cy + rad,
                        fill=ispuna,
                        outline="black"
                    )

    #crtanje palete

    def _crtaj_paletu(self):
        cv = self.paleta_canvas
        cv.delete("all")

        for i in range(self.k):

            x = i * (self.SIRINA_BOJE + self.RAZMAK) + self.POMERAJ
            y = self.POMERAJ

            dozvoljena = self.dozvoljene is None or self.paleta[i] in self.dozvoljene

            cv.create_rectangle(
                x, y,
                x + self.SIRINA_BOJE, y + self.VISINA_BOJE,
                fill=self.paleta[i],
                outline="black" if dozvoljena else "#bbb",
                width=2 if dozvoljena else 1,
                stipple="" if dozvoljena else "gray50"
            )

            # precrtana boja koja nije dozvoljena
            if not dozvoljena:
                cv.create_line(
                    x, y, x + self.SIRINA_BOJE, y + self.VISINA_BOJE,
                    fill="#666", width=2
                )
                cv.create_line(
                    x + self.SIRINA_BOJE, y, x, y + self.VISINA_BOJE,
                    fill="#666", width=2
                )

    #klik na boju

    def _klik_paleta(self, event):
        korak = self.SIRINA_BOJE + self.RAZMAK
        x = event.x - self.POMERAJ

        if x < 0:
            return

        i = x // korak

        # klik u razmak
        if x % korak >= self.SIRINA_BOJE or not 0 <= i < self.k:
            return

        self._unos_poteza(i)

    def _unos_poteza(self, boja):
        if self.tipovi[self.na_potezu] != COVEK:
            self.poruka.config(text="Sada nije potez coveka.")
            return

        if self.dozvoljene is not None and self.paleta[boja] not in self.dozvoljene:
            self.poruka.config(text=f"Boja {boja} nije dozvoljena.")
            return
        # ovde ide primena poteza kad bude gotovo
        izabrana_boja = self.paleta[boja]
        if self.na_potezu == P1:
            self.trenutna_boja_P1 = izabrana_boja
        else:
            self.trenutna_boja_P2 = izabrana_boja

        red = []
        for i in range(self.n):
            for j in range(self.n):
                if self.vlasnici[i][j] == self.na_potezu:
                    self.clr[i][j] = izabrana_boja
                    red.append((i,j))

        while red:
            r,c = red.pop(0)
            for si,sj in get_susedni(self.n,r,c):
                #ovde verovatno treba da se stavi priorizacija ako je vlasnik drugi igrac(za AI)
                if self.vlasnici[si][sj] != self.na_potezu and self.clr[si][sj] == izabrana_boja:
                    self.vlasnici[si][sj] = self.na_potezu
                    red.append((si,sj))

        self.na_potezu = P2 if self.na_potezu == P1 else P1
        self.dozvoljene = get_potezi(self.clr, self.vlasnici, self.na_potezu)

        self.prikazi()

        pobednik = proveri_kraj(self.clr, self.vlasnici, self.na_potezu)
        if pobednik is not None:
            self.poruka.config(text=f"Kraj igre! Pobednik je P{pobednik}!")
            self.dozvoljene = []  # Zakljucavam paletu(kraj)
            self._crtaj_paletu()
            return
        self.poruka.config(text=f"Izabrana je boja {boja}.")

def main():
    aplikacija = IgraGUI()
    aplikacija.pokreni()


if __name__ == "__main__":
    main()
