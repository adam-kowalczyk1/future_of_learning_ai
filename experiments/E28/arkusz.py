"""E28: arkusz obrazów sześciu testów i widok obu kamer (po pilot_integracja.py)."""
import sys, json, numpy as np
from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from PIL import Image, ImageDraw, ImageFont
from src.sim.so101_zmysly import Swiat
D=str(Path(__file__).resolve().parents[2] / 'logs/E28/integracja') + '/'
F=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 13)
if __name__ == "__main__":
    w=json.load(open(D+'wynik.json'))['testy']
    nazwy=[("1_kamera_przesunieta","1. Ta sama poza, kamera przesunięta o 3/2/2 cm"),("2_kamera_obrocona","2. Ta sama poza, kamera obrócona o 6°"),("3_poza_zmieniona","3. Ta sama kamera, inna poza (komenda +0,25)"),("4_przedmiot_sie_rusza","4. Robot stoi, czerwony klocek krąży"),("5_oswietlenie","5. Robot stoi, zmienia się światło"),("6_cien","6. Ruch robota i jego cień"),("6_cien_kontrola_bez_lampy","6k. Ten sam ruch, cienie wyłączone (kontrola)")]
    H=24; out=Image.new('RGB',(960,len(nazwy)*(240+H)+22),'white'); dr=ImageDraw.Draw(out)
    dr.text((6,4),"przed  |  po  |  zmienione piksele: żółte na ramieniu, fioletowe poza nim (maska ramienia tylko do oceny, uczeń jej nie dostaje)",fill='black',font=F)
    for i,(f,t) in enumerate(nazwy):
        y=22+i*(240+H); r=w[f]
        dr.text((6,y+5),f"{t}  |  zmienione {r['zmienione_px_pct']}% pikseli, z tego poza ramieniem {r['zmienione_poza_ramieniem_pct_zmian']}%  |  max zmiana enkodera {r['max_zmiana_enkodera']}" + (f"  |  {'ZALICZONY' if r['zaliczony'] else 'NIEZALICZONY'}" if 'zaliczony' in r else ''),fill='black',font=F)
        out.paste(Image.open(D+f+'.png'),(0,y+H))
    out.save(D+'arkusz_testow.png')
    s=Swiat(robot=0, kamery=("front","wrist_cam")); o=s.zmysly.krok(s.zmysly.obserwuj()["komenda"], 30)
    Image.fromarray(np.concatenate(o["rgb"],1)).save(D+'kamery_front_i_nadgarstek.png'); s.zamknij()
    print(out.size, [x.shape for x in o["rgb"]])
