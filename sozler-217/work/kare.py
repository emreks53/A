# kare.py SAHNE t1 t2 ... -> kareler/SAHNE_t.png (+ mana yazısı bindirmesiyle)
import sys, time, importlib, numpy as np, cv2, os
import motor
sys.path.insert(0, '.')
mod = importlib.import_module('sahne_' + sys.argv[1].lower())
t = time.time(); sc = mod.build(); print('build', round(time.time() - t, 1), 's', len(sc.layers), 'katman')
os.makedirs('kareler', exist_ok=True)
try:
    import yazi; txt = [yazi.mana_katmani()]
except Exception as e:
    print('yazi yok', e); txt = []
for a in sys.argv[2:]:
    tt = float(a); t = time.time()
    F = motor.render(sc, tt, txt)
    cv2.imwrite(f'kareler/{sys.argv[1]}_{tt:05.2f}.png', cv2.cvtColor(F, cv2.COLOR_RGB2BGR))
    print(tt, 'render', round(time.time() - t, 2), 's')
