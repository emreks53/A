import sys
from PIL import Image
def pafta(adlar, cik, h=1500):
    ims=[Image.open(f'test/{a}.png').convert('RGB') for a in adlar]
    ims=[i.resize((int(i.width*h/i.height),h),Image.LANCZOS) for i in ims]
    o=Image.new('RGB',(sum(i.width for i in ims)+12*(len(ims)-1),h),'white'); x=0
    for i in ims: o.paste(i,(x,0)); x+=i.width+12
    o.save(cik)
pafta(sys.argv[2].split(','), 'test/'+sys.argv[1])
