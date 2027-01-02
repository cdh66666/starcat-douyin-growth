from act import *
import math
torch.set_num_threads(7)
for layer in G.modules():
    if hasattr(layer,'weight_orig'):torch.nn.utils.remove_spectral_norm(layer)
G.to(memory_format=torch.channels_last)
def ease(t):
    t=min(1,max(0,t))
    return t*t*(3-2*t)
def perform(i):
    rise=1-ease(i/9)
    glance=ease((i-21)/5)
    lower=ease((i-22)/12)
    blink=24.5*math.exp(-((i-16.2)/(1.24 if i<=16 else 1.76))**2)
    smile=-.26+.47*ease((i-4)/10)-.16*lower
    return (3.2*rise-1.8+10.9*lower, -2.2*rise+1.1-4.3*lower,
            2.3*rise-.5*ease(i/14)+1.8*lower,blink,smile, 4*rise+14.5*glance-.4, -2.6*rise+5.8*glance)
Path('takes').mkdir(exist_ok=True)
start=time.monotonic()
with torch.inference_mode(),torch.autocast('cpu',dtype=torch.bfloat16):
    for i in dict.fromkeys([12,16,33,0,25,17,*range(34)]):
        name=Path('takes/%02d.npz'%i)
        if name.exists():continue
        t=time.monotonic()
        with torch.autocast('cpu',enabled=False):
            m=W(f,kp_driving=keys(*perform(i)),kp_source=origin)
        rgb=G(m['out'].contiguous(memory_format=torch.channels_last)).float()
        flow=m['deformation'][0].float().numpy()
        np.savez(name,vol=flow.astype('float16'),rgb=np.asarray(export(rgb)))
        export(rgb).crop((112,0,400,512)).save('takes/%02d.png'%i)
        print(i,round(time.monotonic()-t,2),round(time.monotonic()-start,2),flush=True)
