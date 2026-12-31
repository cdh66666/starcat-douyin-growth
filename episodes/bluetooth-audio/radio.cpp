// Starcat macro-stage. Bluetooth earbud explainer, schematic, not manufacturing geometry.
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

double t,S;
const V X={1,0,0},Y={0,1,0},Z={0,0,1},O={0,0,0};
struct T {
 V p=O,x=X,y=Y,z=Z;
 V v(V a)const{return x*a.x+y*a.y+z*a.z;}
 V operator()(V a)const{return p+v(a);}
 T move(double i,double j=0,double k=0)const{return {p+x*i+y*j+z*k,x,y,z};}
 T scale(double k)const{return {p,x*k,y*k,z*k};}
 T A(double a)const{return {p,x,y*cos(a)+z*sin(a),z*cos(a)-y*sin(a)};}
 T B(double a)const{return {p,x*cos(a)-z*sin(a),y,z*cos(a)+x*sin(a)};}
 T C(double a)const{return {p,x*cos(a)+y*sin(a),y*cos(a)-x*sin(a),z};}
};
enum Mat{BG,Milk,Ice,Rubber,Silver,Graphite,Glass,Cyan,Orange,Lime,Warm,Board,Gold,Copper,Black,White,Blue,Shadow,Ink,Wave,Cell,Film};
struct Pixel{float z=-1000,nx=0,ny=0;int m=BG;};
vector<Pixel>gb;
V screen(V a){return {W*.5+S*a.x,H*.48-S*a.y,a.z};}
void tri(V a,V b,V c,int m,V n=O,V o=O,V r=O){
 V A=screen(a),u=screen(b)-A,v=screen(c)-A;
 double det=u.x*v.y-u.y*v.x;if(abs(det)<1e-7)return;
 int x0=max(0,int(ceil(min({0.,u.x,v.x})+A.x))),x1=min(W-1,int(floor(max({0.,u.x,v.x})+A.x)));
 int y0=max(0,int(ceil(min({0.,u.y,v.y})+A.y))),y1=min(H-1,int(floor(max({0.,u.y,v.y})+A.y)));
 if(x0>x1||y0>y1)return;
 if(n.dot(n)==0)o=r=n=(b-a).cross(c-a).unit();
 double du=v.y/det,dv=-u.y/det;
 for(int y=y0;y<=y1;y++){
 double e=((x0-A.x)*v.y-(y-A.y)*v.x)/det,f=((y-A.y)*u.x-(x0-A.x)*u.y)/det;
 for(int x=x0;x<=x1;x++,e+=du,f+=dv){
 if(e<-.00001||f<-.00001||e+f>1.00001)continue;
 auto &g=gb[x+y*W];double d=A.z+e*u.z+f*v.z;
 if(d>g.z){
 V l=n+(o-n)*e+(r-n)*f;l=l.unit();if(l.z<0)l=l*(-1);
 g={float(d),float(l.x),float(l.y),m};
 }
 }}
}
void quad(V a,V b,V c,V d,int m){tri(a,b,c,m);tri(a,c,d,m);}
struct Pt{double r,z;int m;};
void lat(T f,vector<Pt> p,int N=100,double cut=0){
 V a=f.x,b=f.y; double s=2*(P-cut)/N;
 for(int i=0;i<N;i++){
 double u=cut+s*i;
 V l=a*cos(u)+b*sin(u),k=a*cos(u+s)+b*sin(u+s);
 V v,w;
 for(int j=0;j<int(p.size());j++){
 auto [r,z,m]=p[j];V c=f.p+l*r+f.z*z,d=f.p+k*r+f.z*z;
 if(j){double dz=z-p[j-1].z,dr=r-p[j-1].r;
 V n=l*dz-f.z*dr,o=k*dz-f.z*dr;
 tri(v,w,d,m,n,o,o);tri(v,d,c,m,n,o,n);}
 v=c;w=d;
 }
 }
}
void disc(T f,double r,double h,int m,int N=72){
 double e=min(h*.18,r*.06);
 lat(f,{{0,0,m},{r-e,0,m},{r,e,m},{r,h-e,m},{r-e,h,m},{0,h,m}},N);
}
void ring(T f,double r,double w,int m,int N=96,int K=12){
 vector<Pt>p;
 for(int i=0;i<=K;i++)p.push_back({r+w*cos(2*P*i/K),w*sin(2*P*i/K),m});
 lat(f,p,N);
}
void tile(T f,double w,double h,double z,double r,int m,int n=6){
 double b=min({.045,r*.64,z*.38});r=min(r,min(w,h)*.499);
 V a,c;double q=0;
 for(int j=0;j<=4*(n+1);j++){
 int k=j/(n+1)%4;
 double u=(k+(j%(n+1))*1./n)*P/2;
 V l=f.x*cos(u)+f.y*sin(u);
 V center=f.p+f.x*((k==1||k==2?-1:1)*(.5*w-r))+f.y*((k>1?-1:1)*(.5*h-r));
 V d=center+l*r,e=d-l*b;
 if(j){
 quad(a,d,d+f.z*(z-b),a+f.z*(z-b),m);
 quad(a+f.z*(z-b),d+f.z*(z-b),e+f.z*z,c+f.z*z,m);
 tri(c+f.z*z,e+f.z*z,f.p+f.z*z,m);tri(f.p,a,d,m);
 }
 a=d;c=e;q=u;
 }
}
void bar(T f,double x,double y,double xx,double yy,double z,double w,int m){
 double l=hypot(xx-x,yy-y);
 auto q=f.move((x+xx)*.5,(y+yy)*.5,z).C(atan2(yy-y,xx-x));
 tile(q,l+w,w,w*.24,w*.47,m,3);
}
void rune(T f,int m){
 double v[][2]={{-.36,-.32},{.34,.31},{0,.64},{0,-.64},{.34,-.31},{-.36,.32}};
 for(int j=1;j<6;j++)bar(f,v[j-1][0],v[j-1][1],v[j][0],v[j][1],0,.085,m);
}
double pulse(double u){return exp(-u*u);}
double beat(){return .14+.65*pow(sat(cos(t*9.1)),9)+.55*pulse((t-5.85)*8)+.8*pulse((t-53.36)*6);}
void equalizer(T f,double width,double h,int n,int m){
 for(int i=0;i<n;i++){double x=2.*i/(n-1)-1;
 double k=.07+.86*(.3+.7*cos(x*1.52))*(.36+.64*pow(sin(17*x+9*t+cos(x*11-6*t)),2))*(.72+.55*beat());
 tile(f.move(x*width*.5),width/n*.57,h*k,.035,width/n*.27,m,3);}
}
void phone(T f){
 tile(f.move(0,0,-.36),4.34,8.67,.52,.61,Silver,15);
 tile(f.move(0,0,.14),4.27,8.60,.10,.58,Black,16);
 tile(f.move(0,0,.22),4.07,8.39,.07,.51,Glass,16);
 for(int i=0;i<2;i++)tile(f.move(-2.17,1.6-i*1.18,-.2),.113,.95,.2,.054,Graphite);
 tile(f.move(2.166,1,-.18),.103,1.6,.2,.05,Graphite);
 f=f.move(0,0,.30);tile(f.move(0,3.88),1.38,.29,.05,.142,Black);
 disc(f.move(.49,3.88,.05),.088,.02,Ink);disc(f.move(.47,3.9,.071),.025,.006,Blue);
 rune(f.move(1.62,3.83).scale(.32),Cyan);
 auto a=f.move(0,1.56).C(-t*1.5);
 disc(a,1.59,.014,Ink);
 for(int i=0;i<13;i++)ring(a.move(0,0,.015),1.52-i*.076,.012,i%4?Graphite:Blue,88,5);
 disc(a.move(0,0,.026),.58,.05,Orange);
 disc(a.move(0,0,.08),.116,.017,Black);
 for(int i=0;i<4;i++)disc(a.move(.32*cos(i*.5),.32*sin(i*.5),.08),.038,.02,Warm,20);
 bar(f,1.55,2.87,1.44,1.54,.06,.103,Silver);bar(f,1.44,1.54,1.05,1.01,.061,.105,Silver);
 tile(f.move(1.07,1,.101).C(-.63),.23,.4,.05,.04,Milk);
 equalizer(f.move(0,-.81),3.2,.95,37,Cyan);
 double pos=-1.6+3.2*frac(.15+t*.047);
 bar(f,-1.6,-1.64,1.6,-1.64,.02,.052,Ink);bar(f,-1.6,-1.64,pos,-1.64,.04,.054,White);
 disc(f.move(pos,-1.64,.047),.102,.03,White);
 disc(f.move(0,-2.64),.57,.046,Cyan);
 for(int j:{-1,1}){
 tile(f.move(.118*j,-2.64,.05),.134,.44,.03,.049,Black);
 auto g=f.move(1.22*j,-2.64,.04);
 tri(g({-.2*j,.21,0}),g({-.2*j,-.21,0}),g({.17*j,0,0}),White);
 tile(g.move(.2*j),.073,.44,.021,.026,White);
 }
 bar(f,-.63,-3.94,.63,-3.94,.013,.06,Milk);
}

void grille(T f,double r){
 disc(f,r,.03,Black);
 for(int j=0;j<6;j++){
 double d=r*(j+1)*.14;
 for(int i=0;i<6*(j+1);i++){
  double a=2*P*i/(6*(j+1));
  disc(f.move(d*sin(a),d*cos(a),.031),r*.042,.012,Graphite,6);
 }
 }
}
void ear(T f,double split=0,double lift=0,bool active=true){
 T b=f.move(0,0,-split);
 lat(b.move(0,0,-.24).A(P*.5),{{0,.33,Milk},{.469,.33,Milk},{.469,3.54,Milk},{.453,3.68,Silver},{.426,3.779,Milk},{.348,3.87,Milk},{.237,3.934,Milk},{.121,3.966,Milk},{0,3.979,Milk}},72);
 ring(b.move(0,-3.57,-.24).A(P*.5),.448,.031,Silver,64,7);
 for(int i:{-1,1})disc(b.move(.212*i,-3.31,.142),.082,.021,Gold,32);
 tile(b.B(P).move(0,-1.96,.692),.235,.83,.05,.117,Graphite);
 disc(b.B(P).move(0,-2.73,.713),.085,.015,Cyan);
 lat(b,{{0,-1.04,Milk},{.62,-1.04,Milk},{.82,-1,Milk},{.96,-.936,Milk},{1.09,-.81,Milk},{1.2,-.61,Milk},{1.27,-.38,Milk},{1.29,-.15,Milk},{1.29,.06,Milk},{1.27,.106,Ice},{1.22,.118,Graphite},{1.11,.1,Black},{1.02,.046,Silver},{.87,-.09,Graphite},{0,-.11,Black}});
 ring(b.move(0,0,.033),1.29,.022,Silver);
 auto back=b.B(P).move(0,0,1.04);
 disc(back,.608,.035,Silver);disc(back.move(0,0,.034),.55,.037,Ink);
 rune(back.move(0,0,.073).scale(.637),Cyan);
 tile(b.B(1.59).move(0,.11,1.247),.25,.66,.062,.12,Graphite);
 auto a=f.move(0,0,split+lift);
 lat(a,{{0,.106,Black},{1.25,.106,Silver},{1.287,.152,Ice},{1.261,.338,Milk},{1.189,.508,Milk},{1.04,.685,Milk},{.82,.854,Milk},{.636,.946,Milk},{.57,.974,Silver},{.57,1.272,Graphite},{0,1.272,Black}});
 lat(a,{{.53,1.02,Graphite},{.894,.906,Graphite},{.96,.919,Rubber},{1,.98,Rubber},{1.009,1.103,Rubber},{.965,1.351,Rubber},{.884,1.499,Rubber},{.77,1.605,Rubber},{.622,1.682,Rubber},{.53,1.696,Rubber},{.489,1.666,Graphite},{.479,1.53,Black}});
 grille(a.move(0,0,1.526),.481);
 if(active&&(t<10.5||t>51.94)){
 for(int i=0;i<3;i++){
  double u=frac(t*.96+i/3.);
  ring(a.move(0,0,1.76+1.15*u),.37+u*.716,.036*sm(1,.73,u),Warm,76,6);
 }
 }
}
void driver(T f,double d,double offset){
 T mag=f.move(0,0,-d);
 lat(mag,{{0,-.58,Graphite},{.88,-.58,Graphite},{1,-.49,Silver},{1,-.22,Ink},{1,-.10,Silver},{.84,-.1,Silver},{.84,-.48,Ink},{.608,-.48,Black},{.608,-.10,Graphite},{.57,-.056,Silver},{0,-.056,Silver}});
 ring(mag.move(0,0,-.295),.994,.026,Gold);
 T coil=f.move(0,0,offset);
 for(int i=0;i<14;i++)ring(coil.move(0,0,-.33+i*.041),.723,.0225,Copper,100,8);
 T m=f.move(0,0,.23+d);
 T cap=m.move(0,0,offset);
 lat(cap,{{0,.28,Film},{.205,.269,Film},{.382,.235,Film},{.592,.156,Film},{.704,.071,Film},{.754,.008,Film},{.84,.008,Blue}},112);
 vector<Pt>p;
 for(int i=0;i<=18;i++){
 double v=i/18.;
 p.push_back({.836+.346*v,offset*(1-v)+.11*sin(P*v),Rubber});
 }
 lat(m,p);
 ring(m.move(0,0,0),1.194,.054,Silver);
 ring(cap.move(0,0,.028),.754,.023,Gold);
}
void board(T f){
 tile(f.move(0,0,-.28),5.9,5.9,.243,.44,Board);
 for(int j=0;j<4;j++){
 auto g=f.C(P*j/2);
 for(int i=-6;i<=6;i++){
 double x=i*.173,s=x*1.6;
 bar(g,x,1.2,x,1.72,-.019,.037,Gold);
 bar(g,x,1.72,s,2.26,-.019,.037,Gold);
 bar(g,s,2.26,s,2.74,-.019,.037,Gold);
 disc(g.move(s,2.74,-.004),.082,.045,Gold,18);
 disc(g.move(s,2.74,.04),.043,.03,Black,16);
 tile(g.move(x,1.374),.106,.40,.133,.026,Silver);
 double v=frac(t*.95+i*.061);
 disc(g.move(x+(s-x)*sm(.2,.74,v),2.74-1.22*(1-v),.106),.048,.024,Cyan,13);
 }
 for(int i=-2;i<=2;i++)tile(g.move(2.04,1.5+i*.195),.36,.136,.18,.025,i%2?Silver:Graphite);
 disc(g.move(2.54,2.51),.172,.083,Gold);disc(g.move(2.54,2.51,.079),.121,.04,Ink);
 }
 tile(f,2.63,2.63,.321,.132,Graphite);
 tile(f.move(0,0,.311),2.39,2.39,.05,.096,Glass);
 disc(f.move(-1.01,1.017,.365),.061,.013,Gold);
 rune(f.move(0,0,.38).scale(1.26),Cyan);
}
void packet(T f,int id){
 tile(f,1.39,.79,.198,.142,Blue);tile(f.move(0,0,.198),1.27,.675,.029,.114,Ink);
 for(int k=0;k<6;k++){
 int bit=(id*39+11)>>(k%5)&1;
 if(bit)tile(f.move(-.481+k*.189,0,.229),.061,.322,.04,.03,Cyan);
 else{auto g=f.move(-.481+k*.189,0,.229);tile(g,.135,.302,.04,.061,White);tile(g.move(0,0,.04),.055,.202,.02,.025,Ink);}
 }
}
void scene(){
 T q;
 double w=10;
 S=W/w;
 if(t<4.1||t>=49){
 double a=t<4.1?t:t-49, p=sm(0,3.9,a);
 phone(q.move(-2.26+.45*p,.31+.3*sin(t*1.2),-1).C(.132+.08*p).B(.39-.46*p).scale(.955));
 ear(q.move(2.13+.16*cos(1.52*t),1.29+.26*sin(t*2),1.3).C(-.24-.1*p).B(t>=49?.14+.57*sm(1.8,4.97,a):1.02-.83*p+.18*sin(t)).scale(1.29));
 
 }else if(t<6.6){
 double u=sm(4.1,6.5,t);
 ear(q.move(-.69,-.19+.17*sin(3*t)).C(-.49).B(.48+.75*u).scale(2.16+.09*beat()));
 }else if(t<10.5||t>=17.6&&t<21.1){
 double a=t<10.5?t-6.6:t-17.6, u=sm(0,3.7,a);
 phone(q.move(-3.93+.46*u,-.72).C(.1).B(.67+.42*u).scale(1.14));
 ear(q.move(3.27-.45*u,1.15+.18*sin(t*2.4)).C(-.13).B(2.6+.31*u).scale(1.02),0,0,false);
 if(t<10.5){
 for(int i=0;i<4;i++)ring(q.move(-2+frac(.65*t+i*.25)*2,.36).B(1.28),.5+frac(.65*t+i*.25)*.77,.041,Warm,66,7);
 double a=.5*sm(6.77,7.13,t);
 if(a>0)for(int j:{1,-1})bar(q,-a,-a*j,a,a*j,3,.15,Orange);
 }else {
 for(int i=0;i<4;i++){
 double u=frac(i/4.+t*.53);ring(q.move(-2.6+u*5.15,.44).B(1.37),.53+u*.84,.034,Cyan,68,7);}
 }
 }else if(t<17.6||t>=30.1&&t<33.9){
 bool decode=t>30;
 double a=decode?t-30.1:t-10.5;
 double step=decode?-1:1;
 T f=q.C(.15*sin(.81*t)).B(.15*sin(.67*t));
 board(f.move(0,.02).C(.036).scale(.635+.054*sin(1.73*t)));
 double lift=decode?-2.99:2.99;
 equalizer(f.move(0,lift,.25),6.56,2.12,36,Warm);
 for(int i=0;i<4;i++){
  double p=frac(t*1.09+.25*i);
  disc(f.move(0,(1.32+1.58*(decode?p:1-p))*step,.44),.091,.056,Warm);
 }
 for(int i=0;i<5;i++){
  double x=(i-2)*1.68;
  double a=frac((t*.493+i*.193));
  double u=decode?1-a:a;
  auto g=f.move(x*sm(.1,.8,u),-step*(.87+u*2.65),.6+u*.34);
  packet(g.B(.34*cos(t+i)).scale(.18+.92*sm(.1,.77,u)),i+7);
 }
 }else if(t<25.45){
 double a=t-21.1;
 phone(q.move(-4.9,-.6).B(1.185).scale(1.07));
 ear(q.move(4.62,.85).B(2.78).scale(1.21),0,0,false);
 for(int i=0;i<128;i++){
 auto wave=[](double x){double u=x-4.31*t;return .68*sin(7.14*u+1.59*sin(u*2.84));};
 double x=-3.96+i*7.93/128;
 bar(q,x,wave(x),x+.063,wave(x+.063),.1,.092,Cyan);
 }
 for(int i=0;i<5;i++){
 double u=frac(.344*t+i*.2);packet(q.move(-3.66+7.33*u,1.99+.08*sin(t*3+i),1).B(-.33).scale(.91),i*3);}
 }else if(t<30.1){
 double a=t-25.45,u=sm(.63,3.5,a);
 ear(q.move(-.12-5.86*u,1.12+2.33*u,-1.4).B(2.72+.46*u).scale(1.6),0,0,false);
 T b=q.move(-.12+.04*u,.91-.85*u,2).C(-.36+.61*u).A(-.34).B(.4*u).scale(.001+1.25*u);
 board(b);
 for(int j=0;j<3;j++){double v=frac(t*.88+j/3.);
 ring(q.move(-4+v*3.03,.68,-.5).B(1.29),1+.54*v,.033*(1-u),Cyan,60,6);}
 }else if(t<37.3){
 double a=t-33.9;
 ear(q.move(.07,1.315+.15*sin(t*2)).C(-.29).B(2.68-2.06*sm(.1,3.74,a)).scale(1.75),0,0,false);
 }else{
 double a=t-37.3,u=sm(.13,3.28,a),sep=sm(.0,2.2,a),v=sm(2.53,5.21,a);
 double s=sm(6.1,9.6,a),z=1.49+1.12*u-.68*s;
 T f=q.move(-1.35*s,(1-u)*1.18+.28*s).C(.13-.27*s).B(.628+.49*u+.305*v-.22*s).scale(z);
 if(a<4.38)ear(f,2.79*sep+1.26*u,0,false);
 if(a>.125){
 double d=(.76-.65*v)*sm(.13,2.16,a)-.11*v;
 double amp=(.079+.054*beat())*sm(4.27,5.65,a);
 double off=amp*sin(22.67*t);
 driver(f,max(0.,d),off);
 if(a>7.19)for(int i=0;i<6;i++){
  double p=frac(.883*t+i/6.);
  ring(f.move(0,0,.63+1.91*p+off*.24),.622+.59*p,.021*sm(1,.77,p),Warm,64,8);
 }
 }
 }
}

double bell(double x){return 1/(1+x*x);}
double hh(unsigned a){a^=a>>16;a*=0x7feb352d;a^=a>>15;a*=0x846ca68b;a^=a>>16;return a/4294967296.;}
V swatch(int x,int y){
 int i=x+y*W;
 auto g=gb[i];double a=x*1./W-.5,b=y*1./H-.46;
 if(!g.m){
 double l=bell(4*(a+.39+.05*sin(t)))*bell(6*(b+.16));
 double p=bell(4*(a-.38))*bell(5*(b-.13));
 double arc=bell(24*(a+1.57*b-.21+.12*cos(t*.65)));
 double halo=bell(2.47*a)*bell(4.42*b);
 return V{6,10,23}+V{15,71,112}*l+V{56,28,81}*p+V{22,31,57}*halo+V{6,9,17}*arc;
 }
 auto m=g.m;
 if(m==Cyan)return {54,237,255};
 if(m==Warm)return {255,190,83};
 if(m==White)return {246,254,255};
 if(m==Orange)return {255,92,30};
 V n={g.nx,g.ny,sqrt(max(.0,1.-g.nx*g.nx-g.ny*g.ny))};
 V r=n*(2*n.z)-Z;
 double diff=.24+.69*sat(n.dot({-.54,.704,.49}))+.19*sat(n.dot({.77,.27,.56}));
 V c={.97,.986,1.};
 double s=.28,e=.0;
 if(m==Ice)c={.65,.746,.82};
 if(m==Black)c={.017,.023,.039},s=.041;
 if(m==Rubber)c={.129,.155,.193},s=.078;
 if(m==Graphite)c={.22,.25,.303},s=.47,e=.73;
 if(m==Glass)c={.038,.076,.146},s=.116;
 if(m==Ink)c={.072,.143,.223},s=.089;
 if(m==Silver)c={.655,.711,.79},s=.72,e=1;
 if(m==Copper)c={1.079,.482,.184},s=.83,e=1;
 if(m==Gold)c={1,.717,.281},s=.7,e=1;
 if(m==Blue)c={.084,.544,.93},s=.34,e=.24;
 if(m==Board)c={.052,.292,.302},s=.12;
 if(m==Film)c={.11,.574,.846},s=.723,e=.57;
 double occ=0;
 for(double k:{.071,.31,.69})for(auto v:{V{.42,.91},V{.98,.12},V{.5,-.86},V{-.54,-.84},V{-.99,.17},V{-.32,.94}}){
 int dx=round(k*S*v.x),dy=round(k*S*v.y);
 if(x+dx<0||y+dy<0||x+dx>=W||y+dy>=H)continue;
 double h=gb[i+dx+W*dy].z-g.z;
 if(abs(h)<k*3.81+.8){V u={k*v.x,-k*v.y,h};occ+=max(0.,n.dot(u.unit())-.063);}
 }
 double ao=exp(-.166*occ);
 double u=r.x+.31*a-.18*b,v=r.y-.21*b;
 V cool={.44,.835,1.},warm={1,.699,.33};
 double fres=pow(1-n.z,3.);
 double ref=.38+.25*v+.71*bell(4*(u+.54))+.43*bell(7*(v-.31))-.24*bell(5*(u-.2));
 V spec=V{1,1,.985}*(bell(12*(u+.47-.17*v))+.74*bell(14*(v-.59+.075*u)))+cool*(.98*bell(14*(u-.78)))+warm*(.484*bell(11*(u-.53-.14*v)));
 if(m==Copper||m==Gold)spec.y*=.79,spec.z*=.49;
 return ((c*((1-e)*diff+ref*e)+spec*s+cool*(.314*fres))*ao+cool*(.014+.059*sat(-n.y)))*226+V{3,5,9};
}
int main(int argc,char**argv){
 W=atoi(argv[1]);H=W*16/9;gb.resize(W*H);
 vector<unsigned char>out(3*W*H);
 for(int k=2;k<argc;k++){
 frame=atoi(argv[k]);t=frame/24.;
 fill(gb.begin(),gb.end(),Pixel{});
 scene();
 #pragma omp parallel for schedule(dynamic,16)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
   V rgb=swatch(x,y);int i=(y*W+x)*3;
   double grain=(hh(i)-.5)*1.8;
   for(double c:{rgb.x,rgb.y,rgb.z})out[i++]=clamp(c+grain,0.,255.);
 }
 fwrite(out.data(),1,out.size(),stdout);
 }
}


