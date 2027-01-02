import numpy as np,subprocess as sp
from PIL import Image
a=np.memmap('build/test.rgb',mode='r',dtype='uint8',shape=(408,480,270,3))
p=sp.Popen('ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 270x480 -r 24 -i - -an -pix_fmt yuv420p build/test.mp4'.split(),stdin=sp.PIPE)
sheet=Image.new('RGB',(5*162,4*288))
for j,i in enumerate(range(0,360,4)):
 im=Image.fromarray(a[i])
 if i<30 or 270<=i<288:
  b=Image.new('RGB',im.size,'#101421')
  b.paste(Image.fromarray(a[360+i if i<30 else i+120]).resize((135,240)),(0,120))
  b.paste(im.resize((135,240)),(135,120))
  im=b
 if j%5==0:sheet.paste(im.resize((162,288)),((j//5%5)*162,j//25*288))
 p.stdin.write(im.tobytes())
p.stdin.close()
assert p.wait()==0
sheet.save('build/test.jpg')
