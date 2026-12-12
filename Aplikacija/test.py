from main import *

randn, randk = random.randrange(30) + 1, random.randrange(15) + 1
clr, status = stanje_igre(randn, randk)
paleta = PALETA_BOJA[:randk]

sacuvaj("test.json", clr, status, P1, paleta)
paleta2, clr2, status2, igrac2 = ucitaj("test.json")

if clr2 == clr and status2 == status and igrac2 == P1 and paleta2 == paleta:
    print("sacuvano i ucitano isto")