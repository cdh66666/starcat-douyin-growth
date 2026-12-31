// Starcat macro-stage. Dimensionless section model, not manufacturing geometry.
#include <bits/stdc++.h>
using namespace std;
const double P=M_PI;
double sat(double x){return max(0.,min(1.,x));}
double sm(double a,double b,double t){double x=sat((t-a)/(b-a));return x*x*(3-2*x);}
double frac(double x){return x-floor(x);}
struct V{
 double x=0,y=0,z=0;
 V operator+(V a)const{return {x+a.x,y+a.y,z+a.z};}
 V operator-(V a)const{return {x-a.x,y-a.y,z-a.z};}
 V operator*(double a)const{return {x*a,y*a,z*a};}
 double dot(V a)const{return x*a.x+y*a.y+z*a.z;}
 V cross(V a)const{return {y*a.z-z*a.y,z*a.x-x*a.z,x*a.y-y*a.x};}
 V unit()const{return *this*(1./sqrt(dot(*this)+1e-20));}
};
V mix(V a,V b,double t){return a+(b-a)*t;}
V cyl(double a,double r,double z){return {sin(a)*r,-cos(a)*r,z};}
const V up={0,0,1};
int W,H,frame;
double t,pitch,angle,S,zoom,zero,xshift;
V view,rightv,above;
enum Mat{sky,plastic,edge,inner,steel,shadow,bronze,dark,gold,orange,cut,edge2};
struct Pixel{float z=-1e4,x=0,y=0,h=0;unsigned char mat=0;};
vector<Pixel>gb;
void camera(double width,double z,double elev,double az,double shift=0){
 pitch=elev*P/180;angle=az*P/180;zero=z;xshift=shift;S=W/width;
 view=cyl(angle,cos(pitch),sin(pitch));rightv=cyl(angle+P/2,1,0);above=view.cross(rightv);
}
V project(V p){V q=p-up*zero;return {W*.5+S*(q.dot(rightv)-xshift),H*.485-S*q.dot(above),q.dot(view)};}
void tri(V a,V b,V c,int m){
 V n=(b-a).cross(c-a).unit();
 if(n.dot(view)<0)n=n*(-1);
 double nx=n.dot(rightv),ny=n.dot(above);
 V A=project(a),B=project(b),C=project(c);
 V U=B-A,L=C-A;double det=U.x*L.y-U.y*L.x;
 if(abs(det)<1e-6)return;
 int x0=max(0,int(ceil(min({A.x,B.x,C.x})))),x1=min(W-1,int(floor(max({A.x,B.x,C.x}))));
 int y0=max(0,int(ceil(min({A.y,B.y,C.y})))),y1=min(H-1,int(floor(max({A.y,B.y,C.y}))));
 for(int y=y0;y<=y1;y++){
  double v=(y-A.y)/det,u=(x0-A.x)/det;
  double e=u*L.y-v*L.x,f=v*U.x-u*U.y;
  for(int x=x0;x<=x1;x++,e+=L.y/det,f-=U.y/det){
   if(e<-.000001||f<-.000001||e+f>1.000001)continue;
   auto &p=gb[x+W*y];float d=A.z+e*U.z+f*L.z;
   if(d>p.z){p={d,float(nx),float(ny),float(a.z+e*(b.z-a.z)+f*(c.z-a.z)),(unsigned char)m};}
  }
 }
}
void quad(V a,V b,V c,V d,int m){tri(a,b,c,m);tri(a,c,d,m);}
double X=0;
V vtx(double a,double r,double z){return cyl(a,r,z)+V{X,0,0};}
double hexagon(double a){return 1./cos((frac(a/(P/3)+.5)-.5)*P/3);}
struct Pt{double r,z;int m=steel;bool hex=false;};
void turn(vector<Pt> l,double rot=0,double cutout=0,int N=168){
 for(int j=0;j<N;j++){
  double a=cutout+(2*P-2*cutout)*j/N+rot,b=a+(2*P-2*cutout)/N;
  V pa,pb;
  for(int i=0;i<(int)l.size();i++){
   auto q=l[i];
   V c=vtx(a,q.r*(q.hex?hexagon(a-rot):1.),q.z),d=vtx(b,q.r*(q.hex?hexagon(b-rot):1.),q.z);
   if(i)quad(pa,pb,d,c,q.m);
   pa=c;pb=d;
  }
 }
}
double ridge(double u){return sat(1.25-3.12*abs(frac(u)-.5));}
void makeThread(double z,double bot,double rot,bool tap=false){
 double step=.52;int N=128;
 for(int i=0;i<N;i++){
  double a=i*2*P/N,b=a+2*P/N;
  for(int j=-3;j<(z-bot)/step+3;j++){
   V last,other;
   for(double k:{.09,.39,.61,.91,1.09}){
    auto point=[&](double ang){
     double h=min(z,max(bot,z+step*(ang/(2*P)-j-k)));
     double r=(tap?1.51:1.47)-.258*(1-ridge((z-h)/step+ang/(2*P)));
     if(tap){r-=.22*sat(cos(ang*3)*2.6);r-=.28*sat(1-(h-bot)/1.4);}
     else r-=.18*sat(1-(h-bot)/.34);
     return vtx(ang+rot,r,h);
    };
    V u=point(a),v=point(b);
    if(k>.1)quad(last,other,v,u,tap?dark:steel);
    last=u;other=v;
   }
  }
 }
 turn({{0.,bot},{tap?.94:1.08,bot,dark},{tap?.94:1.08,z,dark}},rot);
}
void screw(double z,double len,double rot){
 makeThread(z,z-len,rot);
 turn({{0,z},{2.37,z,shadow},{2.52,z+.085},{2.575,z+.20},{2.575,z+1.88},{2.54,z+1.97},{2.415,z+2.07},{2.32,z+2.09},{1.25,z+2.09,steel,true},{1.15,z+1.99,steel,true},{1.15,z+.73,dark,true},{0,z+.73,shadow}},rot);
 for(int i=0;i<90;i++){
  double a=rot+i*2*P/90;
  quad(vtx(a,2.58,z+.36),vtx(a+.015,2.58,z+.36),vtx(a+.015,2.58,z+1.7),vtx(a,2.58,z+1.7),dark);
 }
}
double jag(double z){return (.18*sin(z*3.5)+.095*sin(8*z)+.045*sin(17*z)+.029*sin(28*z));}
void body(double r,double R,double top,double low,double cutang,double fracture=0,int type=0,double mach=0){
 int Nz=int((top-low)*18+2);double d=min(.17,(R-r)*.19);
 auto shape=[&](double z,int i){
   double bevel=d-sqrt(max(0.,d*d-pow(max(0.,d-min(top-z,z-low)),2.)));
   if(i)return R-bevel;
   return r+bevel+(type==1?.238*ridge(-z/.52+mach)*sat((z-mach+1)*2):0);
 };
 auto point=[&](int i,int j,double u){
  double z=top+(low-top)*j/Nz;
  double split=fracture*sm(low,top+.7,z);
  double a=cutang+(2*P-2*cutang)*u;
  if(fracture>0)a+=jag(z)*.38+split*(1-2*u)*.16;
  double rad=shape(z,i);
  if(!i&&type==1)rad=r+(rad-r)*.06+.26*ridge(-z/.52+a/(2*P))*sm(mach-.15,mach+.12,z);
  return vtx(a,rad+split*.06,z);
 };
 int N=fracture>0?130:94;
 for(int i=0;i<N;i++){
  double u=1.*i/N,v=1.*(i+1)/N;
  V oa=point(1,0,u),ob=point(1,0,v),ia=point(0,0,u),ib=point(0,0,v);
  quad(oa,ob,ib,ia,type==2?edge2:plastic);
  for(int j=1;j<=Nz;j++){
   V c=point(1,j,u),d=point(1,j,v),e=point(0,j,u),f=point(0,j,v);
   quad(oa,ob,d,c,type==2?edge2:plastic);quad(ia,ib,f,e,type==2?edge2:inner);
   if((fracture>0||cutang>0)&&i==0)quad(oa,c,e,ia,fracture?orange:cut);
   if((fracture>0||cutang>0)&&i==N-1)quad(ob,d,f,ib,fracture?orange:cut);
   oa=c;ob=d;ia=e;ib=f;
  }
  quad(oa,ob,ib,ia,inner);
 }
}
void insert(double z,double heat){
 turn({{1.30,z-4.75},{1.96,z-4.75,bronze},{2.08,z-4.55,bronze},{2.08,z-.12,bronze},{2.02,z,bronze},{1.48,z,gold},{1.30,z-.18,bronze},{1.30,z-4.75,bronze}});
 for(int j=0;j<2;j++){
  double h=z-j*2.18-.18;
  turn({{2.05,h},{2.23,h,gold},{2.23,h-.11,bronze},{2.05,h-.11,bronze}});
  for(int i=0;i<48;i++){
   double a=i*2*P/48,b=a+2*P/48;
   auto point=[&](double u,double v){return vtx(a+u*(b-a)+v*.39*(1-2*j),2.09+.222*(1-abs(2*u-1))*sm(0,.10,v)*sm(1,.90,v),h-.11-v*1.69);};
   for(int k=0;k<10;k++)for(int l=0;l<2;l++)quad(point(l*.5,k*.1),point(l*.5+.5,k*.1),point(l*.5+.5,k*.1+.1),point(l*.5,k*.1+.1),heat>.5?gold:bronze);
  }
 }
}
void nut(double z,double a){
 turn({{1.30,z},{2.42,z,steel,true},{2.75,z-.25,steel,true},{2.75,z-2.12,steel,true},{2.46,z-2.37,steel,true},{1.6,z-2.37,steel},{1.3,z-2.13,dark},{1.30,z,dark}},a);
}
void washer(double z){
 turn({{1.64,z},{3.58,z},{3.65,z-.07},{3.65,z-.36},{3.55,z-.46},{1.64,z-.46},{1.64,z,dark}});
}
void tap(double bot,double rot){
 makeThread(bot+7.4,bot,rot,true);
 turn({{1.05,bot+7.39},{1.20,bot+7.62,dark},{1.2,bot+9.21,dark},{1.49,bot+9.5},{1.49,bot+16.8}});
}
void heatTip(double z){
 turn({{0,z-.45},{1.05,z-.45,dark},{1.05,z,steel},{2.01,z,steel},{2.01,z+.44,bronze},{1.69,z+.82,bronze},{1.69,z+1.6,bronze},{2.59,z+3.27,dark},{2.66,z+3.36,steel},{2.66,z+3.62,steel},{2.52,z+3.72,dark},{2.52,z+8,dark}});
}

void joint(int j,double gap,double z,double length=5.65){
 double R=4.05;
 body(j==0?1.235:j==1?2.21:1.68,R,0,j==2?-2.55:-5.75,gap,0,j==0,-7);
 if(j==1)insert(-.07,0);
 body(1.68,R+.35,1.0,0,gap,0,2);
 screw(z,length,(z-1)*2*P/.52);
 if(j==2){washer(-2.55);nut(-3.01,.1);}
}
void stage(){
 double time=t;X=0;
 if(t<3.2){
  double f=sm(.41,.64,t),p=sm(0,.59,t),pull=sm(.65,3.3,t);
  camera(7.1+pull*2.8,.05-1.28*pull,34-19*pull,9-14*pull, .05*sin(185*t)*f*(1-pull)*exp(-max(0.,t-.61)*14));
  body(1.05,2.02,0,-5.4,0,f);body(.98,4.21,-5.4,-6.35,0);
  screw(1.08-.69*p+.08*f,4.76,3.-8.3*p);
 }else if(t<10){
  double u=t-3.2,open=sm(.25,1.9,u),in=sm(3,5.35,u),f=sm(5.05,5.51,u);
  camera(8.9-2.5*in,-.65-.35*open,61-48*open+7*f,19-26*sm(0,6.8,u),.44*in);
  body(1.02,2.13,0,-5.4,open*1.26,f*.73);
  body(1.02,4.3,-5.4,-6.55,open*1.26);
  screw(8.2-6.4*in,4.7,-31*in);
 }else if(t<14.8){
  double u=t-10,w=sm(0,3.65,u);
  camera(11.62-3.86*w,-1.69+1.2*w,19-14*w,-16+27*w);
  joint(0,1.48,4.75-3.75*w);
 }else if(t<18.5){
  double u=t-14.8,s=sm(.76,2.66,u)-sm(2.68,3.64,u),b=1.05-6.54*s;
  camera(8.4,-1.89,18-12*sm(.3,2.6,u),12-18*sm(0,3.7,u));
  body(1.235,3.28,0,-5.15,1.52,0,1,1.27-6.54*sm(.76,2.66,u));
  tap(b,b*2*P/.52);
 }else if(t<23.2){
  double u=t-18.5,open=sm(0,1.73,u),v=sm(.2,2.07,u)-sm(2.35,4.45,u);
  camera(10.98-3.75*open,-1.1,27-23*open,-18+32*u/4.7);
  joint(1,1.55,1+4.64*v);
 }else if(t<31.5){
  double u=t-23.2,k=sm(0,3.1,u),d=sm(3.33,5.14,u),r=sm(5.17,6.15,u);
  double z=6.28-1.58*k-4.78*d;
  camera(10.87-3.3*sm(2,5.35,u)+2.2*r,2.52-4.18*sm(1,5.58,u),26-20*k+12*r,26-32*sm(0,6.8,u));
  body(2.21,4.05,0,-5.75,1.52*sm(.2,2.2,u));
  insert(z,sm(2.97,3.45,u)-sm(5.17,6,u));
  heatTip(z+.03+5*(1-sm(1.6,3.2,u))+9*r);
  if(u>6.16){
    double w=sm(6.17,8.1,u);
    body(1.68,4.4,1+9*(1-sm(6.17,6.92,u)),9*(1-sm(6.17,6.92,u)),1.52,0,2);
    screw(1+16*(1-w),5.65,(-2*P/.52)*min(5.2,16*w-10.8));
  }
 }else if(t<39.6){
  double u=t-31.5,q=sm(.2,2.9,u),w=sm(2.94,4.28,u),a=sm(3.77,6.15,u),b=sm(2.5,6.98,u);
  camera(12.9-4.1*b,.78-3.85*sm(.1,4.37,u),16-42*b,-16+42*u/8.1);
  body(1.68,4.05,0,-2.55,1.55);
  body(1.68,4.37,1,0,1.55,0,2);
  screw(1+7.83*(1-q),7.56,0);
  washer(-2.55-7.24*(1-w));
  double h=-3.01-9.6*(1-a);
  nut(h,.2+max(0.,h+6.58)*2*P/.52);
 }else{
  int j=min(2,int((t-39.6)/2.1));double u=t-39.6-j*2.1;
  camera(12.6-.93*sm(0,2.3,u),-1.45,(j==2?-12:13)+5*u,-10+8*u);
  joint(j,1.51,1+(1-sm(.05,1.44,u))*1.74,j==2?7.56:5.65);
 }
}
double bell(double v){return 1/(1+v*v);}
double hh(unsigned a){a^=a>>16;a*=0x7feb352d;a^=a>>15;a*=0x846ca68b;a^=a>>16;return a/4294967296.;}
V swatch(int x,int y){
 auto &p=gb[x+W*y];
 double u=(x-W*.47)/W,v=(y-H*.42)/H;
 double lum=bell(3*(u+.3))*bell(3*(v+.12));
 if(p.mat==sky){
  double line=bell((v-.24*u-.23)*30);
  return V{11,18,28}+V{28,49,61}*lum+V{14,21,26}*line+V{32,17,8}*(bell(6*(u-.38))*bell(7*(v-.25)));
 }
 double nz=sqrt(max(0.,1.-p.x*p.x-p.y*p.y));
 V n={p.x,p.y,nz};
 V pos=rightv*((x-W*.5)/S+xshift)+above*((H*.485-y)/S)+view*p.z+up*zero;
 double noise=hh(251*int((pos.x+50)*80)+int((pos.y+50)*110)*65535+int((p.h+100)*100))-.5;
 bool poly=p.mat==inner||p.mat==plastic||p.mat==cut||p.mat==edge2;
 V zaxis={0,cos(pitch),sin(pitch)};
 double stripe=0;
 if(poly){
  double h=p.h*2*P/.162,mag=1-abs(n.dot(zaxis));
  stripe=(.05*cos(h)-.095*pow(.5+.5*sin(h),4))*mag;
  n=(n+zaxis*(mag*(.084*cos(h)+noise*.026))).unit();
 }
 int I=x+W*y;
 double ao=0, occ=0;
 static const V disk[]={{.28,.81,0},{-.32,.88,0},{-.92,.38,0},{-.91,-.21,0},{-.57,-.71,0},{.09,-.96,0},{.78,-.63,0},{.99,.18,0}};
 for(double l:{.058,.19,.59,1.47}){
  for(auto a:disk){
   int dx=round(a.x*l*S),dy=round(a.y*l*S);
   if(x+dx<0||x+dx>=W||y+dy<0||y+dy>=H)continue;
   double h=gb[I+dx+dy*W].z-p.z;
   if(abs(h)>l*4+1.5)continue;
   V dir={dx/S,-dy/S,h};
   double w=max(0.,n.dot(dir.unit())-.055);
   ao+=w;
   if(dx<0&&dy<0&&h>l*.36)occ+=w;
  }
 }
 double shade=max(.17,exp(-ao*.107-occ*.11));
 V base={.57,.627,.69};double metal=1;
 switch(p.mat){
 case plastic:base={.032,.495,.615};metal=.14;break;
 case cut:base={.19,.805,.856};metal=.05;break;
 case edge2:base={.106,.158,.216};metal=.28;break;
 case inner:base={.021,.34,.43};metal=.14;break;
 case bronze:base={1.,.622,.219};break;
 case gold:base={1.16,.729,.275};break;
 case dark:base={.25,.295,.35};break;
 case shadow:base={.13,.18,.24};break;
 case orange:base={1.,.256,.039};metal=.23;break;
 }
 V r=n*(2*n.z)-V{0,0,1};
 double diffuse=.3+.63*sat(n.dot({-.51,.68,.52}))+.17*sat(n.dot({.68,.33,.63}));
 double refl=.36+.19*r.y+.68*bell((r.x+.64+.09*r.y)*3.8)+.61*bell((r.y-.75)*7)+.61*bell((r.x-.84)*10)-.24*bell((r.x-.33)*8);
 V key={1.,.996,.945},rim={.45,.81,1.},warm={1.,.647,.35};
 double s1=bell((r.x+.59+.14*r.y)*11)*sat(1.47+r.z)*.79;
 double s2=bell((r.x-.73)*17)*.89;
 double s3=bell((r.y-.7-.05*r.x)*19)*.74;
 double fres=pow(1-nz,3.);
 V col=base*((1-metal)*diffuse+metal*refl);
 V spec=key*(s1+s3)+rim*s2+warm*(.9*bell((r.x-.89+r.y*.1)*11));
 if(p.mat==gold||p.mat==bronze)spec={spec.x,spec.y*.77,spec.z*.43};
 col=(col+spec*(.12+.62*metal)+rim*(.32*fres))*(shade*(1+stripe+noise*(poly?.089:.037)));
 if(p.mat==orange)col=col+V{.58,.108,.005};
 if(p.mat==bronze&&t>26.2&&t<29.4)col=col+V{.5,.106,.012}*(sm(26.2,26.8,t)*sm(29.4,28.7,t));
 return col*236+V{4,7,11};
}
int main(int argc,char**argv){
 W=atoi(argv[1]);H=W*16/9;gb.resize(W*H);
 vector<unsigned char>out(3*W*H);
 for(int k=2;k<argc;k++){
 frame=atoi(argv[k]);t=frame/24.;
 fill(gb.begin(),gb.end(),Pixel{});
 stage();
 #pragma omp parallel for schedule(dynamic,16)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
   V rgb=swatch(x,y);int i=(y*W+x)*3;
   double grain=(hh(i)-.5)*3.3;
   for(double c:{rgb.x,rgb.y,rgb.z})out[i++]=clamp(c+grain,0.,255.);
 }
 fwrite(out.data(),1,out.size(),stdout);
 }
}

