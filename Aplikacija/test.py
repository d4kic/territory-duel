from main import *

clr, status = stanje_igre(5, 4)
paleta = PALETA_BOJA[:4]

sacuvaj("test.json", clr, status, P1, paleta)
paleta2, clr2, status2, igrac2 = ucitaj("test.json")

assert clr2 == clr and status2 == status and igrac2 == P1 and paleta2 == paleta
print("sacuvano i ucitano isto")