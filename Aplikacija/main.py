import random

NEUTRAL, P1, P2 = 0, 1, 2
BOJE = [
    "#1c376a", "#801172", "#80ad2e", "#e36887", "#c6ab8a",
    "#696f61", "#b8bcf3", "#69b19e", "#661bd5", "#0087b5",
    "#ab8c18", "#e58700", "#9a18d0", "#a41a54", "#0b616f"
]

def stanje_igre(n, k):
    clr = [[BOJE[random.randrange(k)] for i in range(n)] for i in range(n)]
    if k == 2:
        clr[-1][-1] = clr[0][0]

    for pi, pj in ((0, 0), (n - 1, n - 1)):
        for si, sj in get_susedni(n, pi, pj):
            while clr[si][sj] in (clr[0][0], clr[-1][-1]):
                clr[si][sj] = BOJE[random.randrange(k)]
    status_polja = [[NEUTRAL] * n for i in range(n)]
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
    if (na_potezu == 0):
        return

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

    if (p1count == 0):
        return P2
    if (p2count == 0):
        return P1

    if not get_potezi(clr, status_polja, na_potezu):
        if (p1count > p2count):
            return P1
        if (p2count > p1count):
            return P2
        return None

    return None


clr, status = stanje_igre(n=2, k=2)
print("Boje:")
[print(red) for red in clr]
print("Status igre:")
[print(red) for red in status]
print(f"Dostupni potezi za igraca P1: {get_potezi(clr, status, P1)}")
print(f"Dostupni potezi za igraca P2: {get_potezi(clr, status, P2)}")