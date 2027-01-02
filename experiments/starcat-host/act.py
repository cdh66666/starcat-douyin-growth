"""Offline animation. Place LivePortrait-main and four base checkpoints under weights/. No detector, external images or driving footage."""
import sys,time,yaml,torch,numpy as np
from pathlib import Path
from PIL import Image
sys.path.insert(0,'LivePortrait-main')
from src.modules.appearance_feature_extractor import AppearanceFeatureExtractor
from src.modules.motion_extractor import MotionExtractor
from src.modules.warping_network import WarpingNetwork
from src.modules.spade_generator import SPADEDecoder
from src.utils.camera import headpose_pred_to_degree as deg,get_rotation_matrix as rot
torch.set_num_threads(7)
torch.set_grad_enabled(False)
config=yaml.safe_load(Path('LivePortrait-main/src/config/models.yaml').read_text())['model_params']
def net(code,cls):
    n=cls(**config[code+'_params'])
    w=torch.load('weights/'+code+'.pth',map_location='cpu',weights_only=True)
    n.load_state_dict({k.removeprefix('module.'):v for k,v in w.items()})
    return n.eval()
F=net('appearance_feature_extractor',AppearanceFeatureExtractor)
M=net('motion_extractor',MotionExtractor)
W=net('warping_module',WarpingNetwork)
G=net('spade_generator',SPADEDecoder)
source=Image.open('identity.png').convert('RGB')
side=1280
l=(side-source.width)//2
square=np.pad(np.asarray(source)[:side],((0,0),(l,side-l-source.width),(0,0)),mode='edge')
src=torch.from_numpy(square.transpose(2,0,1).copy()).float()[None]/255
input0=torch.nn.functional.interpolate(src,(256,256),mode='bicubic',antialias=True)
f=F(input0)
d=M(input0)
angles=[deg(d[a]) for a in ('pitch','yaw','roll')]
print('pose',*[a.item() for a in angles])
def keys(p=0,y=0,r=0,blink=0,smile=0,gaze=0,x=0):
    R=rot(*[a+t for a,t in zip(angles,[p,y,r])])
    e=d['exp'].view(1,21,3).clone()
    for j,k in [(11,13),(15,16)]:
        e[:,j,0]+=x*.00082
        e[:,j,1]+=.001*blink+.00050*gaze
        e[:,k,1]-=.0003*blink+.00015*gaze+.00275*smile
    for i,w in {20:-.01,14:-.02,17:.0065,3:-.0035,7:-.0035}.items():
        e[:,i,1]+=w*smile
    e[:,17,2]+=smile*.003
    q=d['scale'].view(-1,1,1)*(d['kp'].view(1,21,3)@R+e)
    q[:,:,:2]+=d['t'][:,None,:2]
    return q
origin=keys()
def render(*args):
    m=W(f,kp_driving=keys(*args),kp_source=origin)
    return G(m['out'])
def export(rgb):
    return Image.fromarray(np.uint8((rgb[0].permute(1,2,0).clamp(0,1)*255+.5).numpy()))
if __name__=='__main__':
    for i,a in enumerate([(),(0,0,0,24),(7,4,1,0,-.22,10,4),(-6,-2,1,0,.24,6,0),(0,0,0,15)]):
        t=time.perf_counter()
        export(render(*a)).crop((112,0,400,512)).save('check%d.png'%i)
        print(i,time.perf_counter()-t)

