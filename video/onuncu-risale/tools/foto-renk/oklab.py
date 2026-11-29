import numpy as np
def srgb2lin(c):
    c = np.asarray(c, np.float64)
    return np.where(c <= 0.04045, c/12.92, ((c+0.055)/1.055)**2.4)
def lin2srgb(c):
    c = np.clip(c, 0, None)
    return np.where(c <= 0.0031308, c*12.92, 1.055*np.power(c, 1/2.4)-0.055)
M1 = np.array([[0.4122214708,0.5363325363,0.0514459929],[0.2119034982,0.6806995451,0.1073969566],[0.0883024619,0.2817188376,0.6299787005]])
M2 = np.array([[0.2104542553,0.7936177850,-0.0040720468],[1.9779984951,-2.4285922050,0.4505937099],[0.0259040371,0.7827717662,-0.8086757660]])
M1i = np.linalg.inv(M1); M2i = np.linalg.inv(M2)
def lin2lab(rgb):
    lms = rgb @ M1.T
    lms = np.cbrt(lms)
    return lms @ M2.T
def lab2lin(lab):
    lms = lab @ M2i.T
    return (lms**3) @ M1i.T
def srgb2lab(c): return lin2lab(srgb2lin(c))
def lab2srgb(l): return lin2srgb(lab2lin(l))
def lab2lch(lab):
    L,a,b = lab[...,0],lab[...,1],lab[...,2]
    return np.stack([L, np.hypot(a,b), np.degrees(np.arctan2(b,a))%360],-1)
def lch2lab(lch):
    L,C,h = lch[...,0],lch[...,1],np.radians(lch[...,2])
    return np.stack([L, C*np.cos(h), C*np.sin(h)],-1)
def hex2rgb(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16) for i in (0,2,4)])/255.
def rgb2hex(c): c=np.clip(np.round(np.asarray(c)*255),0,255).astype(int); return '#%02X%02X%02X'%tuple(c)
def hsv(c):
    import colorsys; return colorsys.rgb_to_hsv(*c)
