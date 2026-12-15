# Tek zaman kaynağı (video saniyesi). Ses kaydı OFF saniye sonra başlar.
OFF = 0.5
AUDIO_DUR = 90.723
NARR_END = OFF + AUDIO_DUR          # 91.223
FPS = 30
# (kod, başlangıç, bitiş, modül)
SHOTS = [
    ('A', 0.0, 8.0, 'shots.shot_a'),
    ('B', 8.0, 14.4, 'shots.shot_b'),
    ('C', 14.4, 28.3, 'shots.shot_c'),
    ('D', 28.3, 44.9, 'shots.shot_d'),
    ('E', 44.9, 59.9, 'shots.shot_e'),
    ('F1', 59.9, 69.5, 'shots.shot_f1'),
    ('F2', 69.5, 81.7, 'shots.shot_f2'),
    ('G', 81.7, 91.72, 'shots.shot_g'),
]
CLOSE_T0 = 91.72                    # kapanış (fotoğraf + künye)
TOTAL = 97.2
def frame_t(i): return i / FPS
def frame_of(t): return int(round(t * FPS))
