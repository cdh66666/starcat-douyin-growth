#include <string>
// CPU preview renderer for the rigid Blender export. Linux x64, Embree 4 C API.
// Use official development headers if installed. ABI declarations below serve the runtime-only cloud image.
#include <vector>
#include <cmath>
#include <cstdlib>
#include <cstdio>
#include <algorithm>
#include <chrono>
using namespace std;
#if __has_include(<embree4/rtcore.h>)
#include <embree4/rtcore.h>
#else
using RTCDevice=void*;using RTCGeometry=void*;using RTCScene=void*;
enum{RTC_GEOMETRY_TYPE_TRIANGLE=0,RTC_BUFFER_TYPE_INDEX=0,RTC_BUFFER_TYPE_VERTEX=1,RTC_FORMAT_FLOAT3=0x9003,RTC_FORMAT_UINT3=0x5003,RTC_BUILD_QUALITY_LOW=0};
struct alignas(16) RTCRay{float org_x,org_y,org_z,tnear,dir_x,dir_y,dir_z,time,tfar;unsigned mask,id,flags;};
struct alignas(16) RTCHit{float Ng_x,Ng_y,Ng_z,u,v;unsigned primID,geomID,spare[12];};
struct RTCRayHit{RTCRay ray;RTCHit hit;};
extern "C"{
 RTCDevice rtcNewDevice(const char*);RTCScene rtcNewScene(RTCDevice);RTCGeometry rtcNewGeometry(RTCDevice,int);
 void* rtcSetNewGeometryBuffer(RTCGeometry,int,unsigned,int,size_t,size_t);
 void rtcCommitGeometry(RTCGeometry);unsigned rtcAttachGeometry(RTCScene,RTCGeometry);
 void rtcReleaseGeometry(RTCGeometry);void rtcSetGeometryMask(RTCGeometry,unsigned);
 void rtcCommitScene(RTCScene);void rtcReleaseScene(RTCScene);
 void rtcSetSceneBuildQuality(RTCScene,int);void rtcSetGeometryBuildQuality(RTCGeometry,int);
 void rtcIntersect1(RTCScene,RTCRayHit*,void*);void rtcOccluded1(RTCScene,RTCRay*,void*);
 unsigned rtcGetDeviceError(RTCDevice);
}
#endif
struct V{float x,y,z;
 V operator+(V a)const{return{x+a.x,y+a.y,z+a.z};} V operator-(V a)const{return{x-a.x,y-a.y,z-a.z};}
 V operator*(float a)const{return{x*a,y*a,z*a};} V operator*(V a)const{return{x*a.x,y*a.y,z*a.z};}
};
float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
V norm(V a){return a*(1/sqrtf(max(dot(a,a),1e-20f)));}
float sat(float x){return max(0.f,min(1.f,x));}
V white{1,1,1};
struct X{V a;float x;V b;float y;V c;float z;
 V dir(V q){return {dot(a,q),dot(b,q),dot(c,q)};}
 V pos(V q){return dir(q)+V{x,y,z};}
};
struct M{V col;float r,metal,led,kind;};
struct Part{int g,m,n;vector<V> vert,nrm;};
struct Pose{int hidden;X xf;};
struct Shot{X cam;vector<Pose> pose;};
struct Surf{V a,b,c;int mat;};
vector<M> mats;vector<Part> parts;vector<Shot> frames;
RTCDevice D;RTCScene scene;vector<Surf> surf[2];X cam;
bool basic;
void load(const char*path){
 FILE*f=fopen(path,"rb");if(!f)exit(2);
 auto read=[&](void*p,size_t n){if(!fread(p,n,1,f))exit(3);};
 int nm,ng,nf;read(&nm,4);read(&ng,4);read(&nf,4);
 mats.resize(nm);read(mats.data(),nm*sizeof(M));
 for(;;){Part p;read(&p.g,4);if(p.g<0)break;read(&p.m,4);read(&p.n,4);
 p.vert.resize(p.n*3);p.nrm.resize(p.n*3);
 read(p.vert.data(),p.n*36);read(p.nrm.data(),p.n*36);parts.push_back(move(p));}
 frames.resize(nf);
 for(auto &fr:frames){read(&fr.cam,sizeof(X));fr.pose.resize(ng);fr.pose[0]={0,{{1,0,0},0,{0,1,0},0,{0,0,1},0}};read(fr.pose.data()+1,(ng-1)*sizeof(Pose));}
 fclose(f);
}
void build(int f){
 auto &fr=frames[f-1];cam=fr.cam;scene=rtcNewScene(D);rtcSetSceneBuildQuality(scene,RTC_BUILD_QUALITY_LOW);
 for(int k=0;k<2;k++){
 int count=0;auto use=[&](Part&p){float m=mats[p.m].kind;return !fr.pose[p.g].hidden && int(m==1||m==2)==k;};
 for(auto &p:parts)if(use(p))count+=p.n;
 auto g=rtcNewGeometry(D,RTC_GEOMETRY_TYPE_TRIANGLE);rtcSetGeometryBuildQuality(g,RTC_BUILD_QUALITY_LOW);
 V* v=(V*)rtcSetNewGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,12,3*count);
 auto *id=(unsigned*)rtcSetNewGeometryBuffer(g,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,12,count);
 if(!v||!id){printf("rtc error %d\n",int(rtcGetDeviceError(D)));exit(6);}
 surf[k].clear();int j=0;
 for(auto &p:parts)if(use(p)){
 X x=fr.pose[p.g].xf;
 for(int i=0;i<p.n*3;i++){v[j]=x.pos(p.vert[i]);id[j]=j;j++;}
 for(int i=0;i<p.n*3;i+=3)surf[k].push_back({norm(x.dir(p.nrm[i])),norm(x.dir(p.nrm[i+1])),norm(x.dir(p.nrm[i+2])),p.m});
 }
 rtcSetGeometryMask(g,1u<<k);rtcCommitGeometry(g);rtcAttachGeometry(scene,g);rtcReleaseGeometry(g);
 }
 rtcCommitScene(scene);
 if(rtcGetDeviceError(D)){printf("RTC error\n");exit(4);}
}
unsigned hash1(unsigned a){a^=a>>16;a*=0x7feb352d;a^=a>>15;a*=0x846ca68b;return a^(a>>16);}
float rand01(unsigned& a){a=hash1(a+15731);return (a>>8)*(1.f/16777216);}
float frac(float a){return a-floorf(a);}
inline bool blocked(V p,V d,float t){
 RTCRay r={p.x,p.y,p.z,.00015f,d.x,d.y,d.z,0,t,1,0,0};rtcOccluded1(scene,&r,nullptr);return r.tfar<0;
}
float sq(float t){return t*t;}
float rect(float x,float y,float w,float h,float r){
 return sat((w-abs(x))/r+.5f)*sat((h-abs(y))/r+.5f);
}
V studio(V p,V d,float r){
 V sky=V{.14,.215,.31}*(.61f+.46f*d.z);
 float u=(d.y<-.001f)?(-4.4f-p.y)/d.y:0;
 if(u>0){
 float x=p.x+d.x*u,z=p.z+d.z*u;
 sky=sky+V{1,.83,.64}*(1.92*rect(x+2.4,z-2.95,.78,1.93,r*4+.01)*(.21+.79*sat((abs(z-2.6f)-.042f)/(r+.023f))))+
 V{.61,.87,1}*(1.71*rect(x-3.02,z-2.0,.61,2.94,r*4+.007))+
 V{1,.79,.57}*(1.48*rect(x-.15,z-4.26,2,.17,r*3+.02));
 }
 return sky;
}
float noise(V p){int i=floorf(p.x),j=floorf(p.y),k=floorf(p.z);unsigned h=unsigned(i)*71879u+unsigned(j)*2719183u+unsigned(k)*143981u;return rand01(h);}
V trace(V org,V d,unsigned&seed,int depth=0){
 RTCRayHit hit{};auto &ray=hit.ray;auto &h=hit.hit;
 ray={org.x,org.y,org.z,.00016f,d.x,d.y,d.z,0,80,depth?1u:3u,0,0};h.geomID=~0u;
 rtcIntersect1(scene,&hit,nullptr);if(h.geomID==~0u)return studio(org,d,.1);
 auto attr=surf[h.geomID][h.primID];M m=mats[attr.mat];
 V p=org+d*ray.tfar,n=norm(attr.a*(1-h.u-h.v)+attr.b*h.u+attr.c*h.v);
 if(dot(n,d)>0)n=n*(-1);
 float nv=-dot(n,d);V ref=d+n*(2*nv);
 if(m.kind==1||m.kind==2){
  V bg=trace(p,d,seed,1);
  if(m.kind==2)return bg*.93+V{.19,.016,.001};
  if(basic)return bg*V{.79,.9,.92};
  return bg*m.col*.925+studio(p,ref,.04)*(.081+.68*powf(1-nv,5))+V{.008,.024,.031};
 }
 if(m.led>0)return m.col*(.69f+m.led*.69f);
 V gn=norm({h.Ng_x,h.Ng_y,h.Ng_z});if(dot(gn,d)>0)gn=gn*(-1);
 V a=p+gn*.00038f;
 float room=sat((p.y-.1f)*.75f),rough=m.r;
 if(!basic){
 float q=noise(p*351)-.5f;
 m.col=m.col*(1+.048f*q);
 if(m.kind==3){m.col=m.col*(.93f+.12f*noise(p*174)+(noise(p*204)>.958?.24:0));}
 if(m.kind==4)m.col=m.col*(.95+.048*sin(239*p.x+4*sin(8*p.z+p.y*17))+.021*sin(850*p.x+24*p.z));
 }
 V ambient=V{.179,.251,.344}*(1-.75f*room)+V{.46,.226,.101}*room;
 V lit{},spec{};
 V f0=white*(.039f*(1-m.metal))+m.col*m.metal;
 float ao=0;
 for(int l=0;l<3;l++){
  float z=rand01(seed)*2-1,az=rand01(seed)*6.283185,r=sqrtf(1-z*z);
  V u=norm(n+V{r*cosf(az),r*sinf(az),z});
  ao+=blocked(a,u,.032f+.38f*sq(rand01(seed)))?.091f:.3333f;
 }
 auto light=[&](V pos,V tint,float power,float w,float height,bool top){
 V v=pos-p;float l2=dot(v,v),l=sqrtf(l2);V u=v*(1/l);
 float nl=dot(n,u);if(nl<-.04)return;
 float dx=(rand01(seed)-.5f)*w,dz=(rand01(seed)-.5f)*height;
 V vv=v+(top?V{dx,dz,0}:V{dx,0,dz});
 float shadow=blocked(a,vv,.997f)?.0f:1.f;
 float k=power/(l2+.38f);
 lit=lit+tint*(k*max(0.f,nl)*shadow);
 float alpha=.48*rough*rough+.21f*max(w,height)/l,co=dot(ref,u);
 float gloss=sq(alpha)/(sq(1.004f-co+sq(alpha))+.000001f);
 spec=spec+tint*(k*.192*gloss*(.6+.4*shadow)*sat(3*nl+.08))*f0;
 };
 light({-3,-4,5.4},{1,.806,.6},26,2.3,3.2,false);
 light({3.6,-2.4,3},{.47,.771,1},10,1.05,3,false);
 light({0,1.7,2.65},{1,.51,.219},6.4,2.4,1.2,true);
 if(!basic){
 light({-1.6,1,1.9},{1,.428,.125},3.2,1,1.4,false);
 light({0,-.362,2.17},{1,.79,.415},1.8,1.64,.078,true);
 light({-.64,2.45,1.99},{1,.55,.21},1.04,1.8,.21,false);
 }
 if(!basic&&p.y>1.76){
 lit=lit*.61;ambient=ambient*.64;spec=spec*.49;
 float row=max(expf(-sq((p.z-1.79f)*3.1f)),expf(-sq((p.z-1.23f)*4.5f)));
 lit=lit+V{1,.48,.19}*(.73f*row);
 }
 V env=studio(p,ref,rough)*(f0+(white-f0)*powf(1-nv,5));
 V col=m.col*(1-.89f*m.metal)*(ambient*ao+lit*(.29f+.71f*ao))+(spec+env)*(.25f+.75f*ao);
 if(!basic && m.kind==3 && depth==0 && n.z>.98){
 V mirror=trace(a,norm(ref+V{.053f*(rand01(seed)-.5f),.067f*(rand01(seed)-.5f),.054f*(rand01(seed)-.5f)}),seed,1);
 float weight=.14f*sq(1-nv)+.065f;
 col=col*(1-weight)+mirror*(weight*ao);
 }
 return col;
}
unsigned char tone(float x){x=max(0.f,x)*.995f;float y=x*(2.51f*x+.03f)/(x*(2.43f*x+.59f)+.14f);return (unsigned char)(255*powf(sat(y),.4545f)+.5f);}
int main(int argc,char**argv){
 if(argc<7){puts("render <scene.bin> <folder> <width> <spp> <start> <end> [step]");return 1;}
 D=rtcNewDevice("threads=8");basic=string(argv[1])=="raw.bin";load(argv[1]);
 int w=atoi(argv[3]),h=w*16/9,sp=atoi(argv[4]);vector<unsigned char> out(w*h*3);
 for(int f=atoi(argv[5]);f<=atoi(argv[6]);f+=argc>7?atoi(argv[7]):1){
 auto start=chrono::steady_clock::now();build(f);
 #pragma omp parallel for schedule(dynamic,4) num_threads(8)
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){
 unsigned seed=hash1(43739u+j*w+i);V rgb{};float u=rand01(seed),v=rand01(seed);
 for(int k=0;k<sp;k++){
 V dir=norm(cam.dir({(i+frac(u+k*.75487766f)-w*.5f)*36/(58*h),(h*.5f-j-frac(v+k*.56984029f))*36/(58*h),-1}));
 rgb=rgb+trace(cam.pos({}),dir,seed);
 }
 rgb=rgb*(1.f/sp);int n=(j*w+i)*3;out[n]=tone(rgb.x);out[n+1]=tone(rgb.y);out[n+2]=tone(rgb.z);
 }
 char path[256];sprintf(path,"%s/%04d.ppm",argv[2],f);FILE*file=fopen(path,"wb");if(!file)return 10;fprintf(file,"P6\n%d %d\n255\n",w,h);fwrite(out.data(),1,out.size(),file);fclose(file);
 rtcReleaseScene(scene);printf("%d %.4f\n",f,chrono::duration<double>(chrono::steady_clock::now()-start).count());fflush(stdout);
 }
}

