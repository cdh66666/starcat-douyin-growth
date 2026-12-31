// STARCAT | Automatic door. World units in proportion to the pilot hole radius.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <embree4/rtcore.h>
#include <vector>
using namespace std;
const float pi = M_PI, tau = 2 * pi;
struct V {
  float x = 0, y = 0, z = 0;
  V operator+(V a) const { return {x + a.x, y + a.y, z + a.z}; }
  V operator-(V a) const { return {x - a.x, y - a.y, z - a.z}; }
  V operator*(float f) const { return {x * f, y * f, z * f}; }
  V operator*(V a) const { return {x * a.x, y * a.y, z * a.z}; }
  float dot(V a) const { return x * a.x + y * a.y + z * a.z; }
  V cross(V a) const {
    return {y * a.z - z * a.y, z * a.x - x * a.z, x * a.y - y * a.x};
  }
  V norm() const { return *this * (1 / sqrtf(max(1.e-15f, dot(*this)))); }
  float &operator[](int i) { return (&x)[i]; }
};
const V X{1, 0, 0}, Y{0, 1, 0}, Z{0, 0, 1}, W{1, 1, 1};
float sat(float x) { return clamp(x, 0.f, 1.f); }
float ease(float t, float a, float b) {
  float x = sat((t - a) / (b - a));
  return x * x * (3 - 2 * x);
}
struct Mat {
  V c;
  float metal = .1f, gloss = 40, emit = 0;
};
Mat steel{{.47, .55, .62}, .93, 125}, alloy{{.29, .34, .39}, .82, 70},
    chrome{{.82, .87, .92}, .99, 240}, ink{{.022, .03, .042}, .32, 50},
    rubber{{.008, .012, .018}, .04, 22}, dark{{.068, .097, .125}, .67, 66},
    ivory{{.79, .81, .74}, .11, 55}, amber{{.98, .213, .013}, .14, 80},
    brass{{.95, .46, .084}, .88, 88}, teal{{.032, .31, .38}, .08, 28},
    mint{{.02, .88, .86}, 0, 60, 3}, red{{1, .022, .006}, 0, 35, 4},
    glass{{.004, .013, .024}, .32, 170}, mat{{.024, .046, .068}, 0, 10},
    blue{{.04, .32, .95}, 0, 50, 2};
struct Face {
  int i, j, k;
};
vector<V> p, n;
vector<Face> faces;
vector<Mat> m;
void quad(V a, V b, V c, V d, Mat col, V u = {}, V v = {}, V w = {}, V l = {}) {
  int i = p.size();
  p.insert(p.end(), {a, b, c, d});
  if (u.dot(u) < .01f)
    u = v = w = l = (b - a).cross(d - a).norm();
  n.insert(n.end(), {u, v, w, l});
  faces.push_back({i, i + 1, i + 2});
  faces.push_back({i, i + 2, i + 3});
  m.insert(m.end(), 2, col);
}
V polar(float t) { return {cosf(t), sinf(t), 0}; }
void box(V o, V dim, Mat col, float b = 0, float angle = 0) {
  V e = dim * .5f, h = e - W * b, ax = polar(angle), ay = Z.cross(ax);
  auto rot = [&](V v) { return ax * v.x + ay * v.y + Z * v.z; };
  for (int i = 0; i < 3; i++)
    for (int sign : {-1, 1}) {
      int j = (i + 1) % 3, k = (i + 2) % 3;
      V P[6][6], N[6][6];
      int q = b > 0 ? 6 : 2;
      auto coord = [&](int a, int i) {
        float l[] = {-e[i], -h[i] - b * .5f, -h[i], h[i], h[i] + b * .5f, e[i]};
        return l[a == q - 1 ? 5 : a];
      };
      for (int a = 0; a < q; a++)
        for (int d = 0; d < q; d++) {
          V u;
          u[i] = e[i] * sign;
          u[j] = coord(a, j);
          u[k] = coord(d, k);
          V v = u;
          for (int s = 0; s < 3; s++)
            v[s] = clamp(u[s], -h[s], h[s]);
          V f = (u - v).norm();
          if (!b)
            f[i] = sign;
          P[a][d] = o + rot(v + f * b);
          N[a][d] = rot(f);
          if (a && d)
            quad(P[a - 1][d - 1], P[a][d - 1], P[a][d], P[a - 1][d], col,
                 N[a - 1][d - 1], N[a][d - 1], N[a][d], N[a - 1][d]);
        }
    }
}
// Lathe for the spindle, collets, insert bores and cap screws.
void band(V o, float a, float h, float b, float k, Mat col, int count = 64,
          float start = 0, V axis = Z, float arc = tau) {
  V r = axis.x > .9 ? Y : X, s = axis.cross(r);
  auto v = [&](float t) { return r * cosf(t) + s * sinf(t); };
  V u = v(start);
  for (int i = 1; i <= count; i++) {
    V w = v(start + arc * i / count), A = o + u * a + axis * h,
      B = o + w * a + axis * h, C = o + w * b + axis * k,
      D = o + u * b + axis * k;
    V l = (u * (k - h) - axis * (b - a)).norm(),
      j = (w * (k - h) - axis * (b - a)).norm();
    if (count <= 12)
      l = j = (l + j).norm();
    quad(A, B, C, D, col, l, j, j, l);
    u = w;
  }
}
void cyl(V o, float r, float len, Mat col, float bevel = 0, int count = 48,
         float ang = 0, V axis = Z) {
  float h = len * .5f, b = bevel;
  band(o, r - b, -h, 0, -h, col, count, ang, axis);
  if (b)
    band(o, r - b, -h, r, -h + b, col, count, ang, axis);
  band(o, r, -h + b, r, h - b, col, count, ang, axis);
  if (b)
    band(o, r, h - b, r - b, h, col, count, ang, axis);
  band(o, r - b, h, 0, h, col, count, ang, axis);
}
void line(V a, V b, float r, Mat c) {
  V d = b - a;
  d = d.norm();
  V u = d.cross(fabsf(d.z) < .9 ? Z : X).norm(), v = d.cross(u);
  V f = u * r;
  for (int i = 1; i <= 10; i++) {
    V g = (u * cosf(i * tau / 10) + v * sinf(i * tau / 10)) * r;
    quad(a + f, a + g, b + g, b + f, c, f.norm(), g.norm(), g.norm(), f.norm());
    f = g;
  }
}
struct Camera { V focus; float azimuth,elevation,width,blur; };
Mat ice{{.585,.726,.811},.27,73}, ceramic{{.859,.898,.935},.22,92},
    navy{{.024,.075,.115},.43,48}, trim{{.039,.282,.39},.54,88},
    sky{{.04,.323,.48},.36,83},gold{{1,.332,.033},.34,74},
    pink{{.993,.214,.084},.12,34},led{{1,.308,.031},.04,65,2.25},
    cyan{{.01,.697,.912},.04,40,2.31},goldlight{{1,.74,.436},0,10,2.5},
    fog{{.451,.58,.61},.14,58};
void oval(V o,V r,Mat c,int N=36,int M=22){
 for(int i=0;i<N;i++){
 V a=polar(tau*i/N),b=polar(tau*(i+1)/N);
 V a0,b0;
 for(int j=0;j<=M;j++){
  float t=pi*(float(j)/M-.5f); V u=a*cosf(t)+Z*sinf(t),v=b*cosf(t)+Z*sinf(t);
  auto norm=[&](V p){return V{p.x/r.x,p.y/r.y,p.z/r.z}.norm();};
  if(j)quad(o+r*a0,o+r*b0,o+r*v,o+r*u,c,norm(a0),norm(b0),norm(v),norm(u));
  a0=u;b0=v;
 }
 }
}
float now,cy,gap,show,alarm,go;
V sensor={0,.46,4.56};
void bot(float y,float t,float speed,float travel){
 float w=travel*5.47f,bob=.049f*speed*sinf(2*w);
 V b{.025f*sinf(t*2.9f),y,.941f+bob};
 box(b,{1.027,.86,1.095},ice,.365);
 box(b-Y*.322f,{.817,.269,.825},ceramic,.134);
 cyl(b-Y*.463f,.168,.031,navy,.014,40,0,Y);
 cyl(b-Y*.488f,.12,.033,gold,.009,36,0,Y);
 cyl(b-Y*.511f,.062,.023,goldlight,.009,5,.31,Y);
 cyl(b+Z*.473,.446,.17,ink,.024);
 cyl(b+Z*.48,.456,.078,gold,.015);
 V h=b+Z*.999f+Y*(.055f*cosf(t*3.9f)); 
 box(h,{1.534,1.147,1.193},ice,.487);
 box(h-Y*.166f,{1.552,1.074,1.138},ceramic,.49);
 box(h-Y*.486f,{1.42,.584,.94},navy,.285);
 box(h-Y*.555f,{1.368,.484,.865},glass,.240);
 float blink=1;
 for(float f:{.91f,3.24f,8.066f,12.44f,15.34f})blink-=.921f*ease(t,f,f+.073f)*(1-ease(t,f+.085f,f+.179f));
 for(float sg:{-1.f,1.f}){
 V e=h+X*(sg*.281f)-Y*.801f+Z*(.042f+.065f*alarm);
 box(e,{.142,.041,.32f*blink},mint,min(.02f,.146f*blink));
 oval(e+V{-.024,-.026,.089f*blink},{.028,.011,.031f*blink},ivory,14,8);
 box(h+V{.466f*sg,-.779,-.128},{.121,.029,.047},led,.014);
 V a=h+V{sg*.14f,-.254,.397},c=h+V{sg*.759f,-.258,.298},d=h+V{sg*.627f,-.25,.989};
 V f=(a+c+d)*.33333f;
 quad(a,c,d,d,ice);quad(a,a+Y*.393,d+Y*.393,d,alloy);
 quad(c,c+Y*.393,d+Y*.393,d,ice);quad(a+Y*.393,c+Y*.393,d+Y*.393,d+Y*.393,ceramic);
 line(a,d,.039,ceramic);line(c,d,.039,ceramic);oval(d,{.043,.043,.043},ceramic,12,9);
 auto inside=[&](V v,float k){return f+(v-f)*k-Y*.018;};
 quad(inside(a,.734),inside(c,.734),inside(d,.734),inside(d,.734),navy);
 quad(inside(a,.524)-Y*.01,inside(c,.524)-Y*.01,inside(d,.524)-Y*.01,inside(d,.524)-Y*.01,pink);
 float swing=sg*speed*sinf(w),lift=speed*.13f*max(0.f,sg*cosf(w));
 V paw={sg*.308f,y-.067f-.274f*swing,.165f+lift};
 line(b+X*(sg*.291f)-Z*.19,paw,.125,alloy);
 box(paw,{.481,.673,.277},ceramic,.135);box(paw-Z*.094,{.478,.674,.136},navy,.064);
 for(float j:{-.084f,.084f})box(paw+V{j,-.314,.01},{.02,.047,.115},dark,.009);
 V arm=b+V{sg*.575f,.223f*swing,-.083f};
 oval(arm,{.167,.247,.347},ceramic,20,14);
 cyl(arm+X*(sg*.144f),.09,.046,navy,.01,24,0,X);
 line(h-Y*.801f-Z*.119,h+V{sg*.077f,-.798,-.177f},.019,mint);
 line(h+V{sg*.077f,-.798,-.177f},h+V{sg*.158f,-.795,-.115f},.02,mint);
 }
 V a=b+Y*.31;
 for(int j=1;j<=15;j++){
 float u=j/15.f;V c=b+V{.802f*sinf(1.89*u),.32f+.461f*u,.32f*u-.44f*sinf(3.51*u)+.113f*u*sinf(4*t)};
 line(a,c,.109,j<12?ice:gold);a=c;
 }
 oval(a,{.112,.112,.112},gold,18,10);
}
void arrow(V a,float direction, Mat c){
 for(float s:{1.f,-1.f})line(a,a+V{-.127f*direction,0,s*.135f},.033,c);
}
void doors(float t,float g,Mat lamp,int action){
 for(float s:{-1.f,1.f}){
  float x=s*(g+1.2375f);
  box({x,0,2.18},{2.475,.21,4.32},steel,.038);
  box({x,-.052,2.18},{2.399,.163,4.25},trim,.037);
  box({x,-.113,2.294},{2.266,.068,3.87},sky,.032);
  for(int i=0;i<3;i++)box({x+.689f-.085f*i,-.15,2.318},{.033,.014,3.70},trim,.003);
  box({x,-.141,2.189},{2.30,.107,.447},navy,.035);
  box({x,-.125,.341},{2.344,.107,.253},alloy,.038);
  for(float k:{-.884f,.884f})cyl({x+k,-.181,.323},.048,.022,steel,.005,16,0,Y);
  box({s*(g+.053f),-.115,2.229},{.109,.169,4.22},ink,.023);
  box({s*(g+.086f),-.206,2.186},{.045,.017,4.102},lamp,.008);
  for(int j=0;j<3;j++){
   V a={s*(g+.383f+j*.329f),-.226f,2.19f};
   if(action)arrow(a,s*action,lamp);
   else if(j<2)box(a,{.081,.039,.24},lamp,.015);
  }
  for(int j=0;j<8;j++)box({s*(g+.32f+j*.24f),-.174,1.68},{.117,.043,.038},ice,.012);
  box({s*2.687f,-.272,2.293},{.493,.768,4.586},dark,.079);
  box({s*2.509f,-.667,2.29},{.081,.048,4.489},steel,.013);
  box({s*2.715f,-.675,2.29},{.057,.027,4.489},lamp,.01);
  box({s*3.85f,-.05,2.166},{1.98,.398,4.56},navy,.067);
  box({s*3.85f,-.311,2.193},{1.90,.166,4.31},teal,.051);
 }
 box({0,0,4.808},{8.41,1.34,.95},navy,.11);
 box({0,-.645,4.77},{7.62,.139,.678},steel,.066);
 box({0,-.702,4.80},{7.72,.099,.534},ink,.048);
 for(int k:{-1,1}){
 box({1.833f*k,-.765,4.81},{1.25,.039,.068},lamp,.018);
 for(int j=0;j<4;j++)box({k*(.811f+.082f*j),-.769,4.8},{.04,.035,.231},alloy,.016);
 }
 box({0,-.744,4.693},{1.293,.56,.747},dark,.18);
 box({0,-.921,4.66},{1.192,.278,.592},rubber,.126);
 for(float k:{-1.f,1.f}){
 V a{k*.319f,-1.023f,4.67f};
 cyl(a,.191,.184,chrome,.025,48,0,Y);
 cyl(a-Y*.093,.166,.029,navy,.008,48,0,Y);
 cyl(a-Y*.109,.135,.024,glass,.006,48,0,Y);
 cyl(a-Y*.134,.071,.032,lamp,.011,32,0,Y);
 oval(a-Y*.161+V{-.029f,0,.044f},{.03,.02,.03},ceramic,14,8);
 }
 box({0,-1.081,4.667},{.069,.058,.265},lamp,.028);
}

void lobby(){
 box({0,0,-.204},{30,32,.4},mat);
 for(int i=-4;i<=4;i++)for(int j=-5;j<6;j++){
 box({i*1.417f,j*1.416f,-.043},{1.395,1.391,.088},(i+j)%2?Mat{{.124,.185,.213},.16,33}:Mat{{.141,.205,.235},.17,47},.025);
 }
 for(float y:{-.14f,.14f})box({0,y,.017},{5.53,.069,.032},steel,.008);
 for(float sg:{1.f,-1.f}){
  box({sg*2.978f,6.91,3.123},{.467,13,6.28},navy,.016);
  for(int j=0;j<6;j++){
   box({sg*2.591f,1.431f+j*1.557f,2.57},{.33,.87,4.9},dark,.06);
   box({sg*2.409f,1.431f+j*1.557f,2.57},{.09,.098,4.54},Mat{{.62,.48,.26},0,20,.91},.035);
  }
 }
 box({0,9,3},{12,1,12},navy);
 for(int j=-3;j<=3;j++){
  box({j*1.03f,8.46,3.1},{.965,.27,6.73},(j%2?teal:trim),.074);
  box({j*1.03f,8.24,3.1},{.048,.018,5.62},(j%2?goldlight:cyan));
 }
 for(int j=0;j<5;j++)box({0,1.73f*j+2.31f,5.47},{5.7,.29,.17},goldlight,.06);
 box({0,.58,7.38},{17,1.6,4.26},navy,.032);
}
void footprint(float t,Mat m){
 for(float y:{-1.78f,-.18f}){
 box({0,y,.026},{4.481,.048,.018},m,.006);
 }
 for(float s:{-1.f,1.f})box({2.218f*s,-.98,.026},{.046,1.60,.018},m,.005);
 for(int j=-6;j<=6;j++)for(int i=0;i<3;i++){
   float x=j*.319f,y=-.38f-i*.58f;
   cyl({x,y,.03},.038,.02,m,0,12);
 }
}
Camera stage(float t){
 p.clear();n.clear();faces.clear();m.clear();
 bool cover=t>=17.f;if(cover)t=8.56f;
 now=t;
 bool replay=t>=3.67f;
 
 float start=replay?6.24f:0;
 float hit=replay?7.92f:1.04f,stop=hit+(replay?.48f:.224f),reverse=stop+(replay?.84f:.44f),end=reverse+(replay?1.68f:1.38f);
 float k=ease(t,start,stop);
 float a=ease(t,reverse,end);
 float depart=ease(t,11.64,14.91);
 float c=ease(t,14.442,16.61);
 gap=2.332f-(replay?1.31f:1.249f)*k+1.31f*a-2.33f*c;
 if(!replay)gap-=.69f*(1-k);
 float entry=ease(t,replay?6.25f:-.26f,replay?8.58f:1.38f);
 cy=(replay?3.83f:2.91f)*(1-entry)-.451f-4.09f*depart;
 float speed=ease(entry,0,.22)*(1-ease(entry,.86,1))+ease(depart,0,.19)*(1-ease(depart,.83,1));
 float travel=entry*(replay?3.83f:2.91f)+depart*4.489f;
 float trigger=replay?7.92f:.96f;
 alarm=ease(t,trigger,trigger+.06)*(1-ease(t,13.36,13.47));
 bool closing=t<stop||t>=14.442;
 int action=closing?-1:(t>=reverse&&t<end?1:0);
 Mat lamp=(t>=trigger&&t<reverse)?red:closing?led:mint;
 if(t>16.61){action=0;lamp=trim;}
 show=t>4.72&&t<13.84;
 lobby();doors(t,gap,lamp,action);
 bot(cy,t,speed,travel);
 if(show){
  Mat m=alarm>.5?led:cyan;
  footprint(t,m);
  if(t<11.66){
   for(int j=-3;j<=3;j++){
    V v={j*.665f,-.97f,.057f};V o={.06f*j,-1.125f,4.51f};
    if(abs(j)<=1&&t>=7.92){
     if(!j)v={0,-.77,2.388};
     else v={.481f*j,-.46,2.587};
    }
    if(abs(j)==3||t<7.92||!j){
     line(o,v,.009,m);
     float u=fmodf(t*1.60f+.1*j,1.f);V q=o*(1-u)+v*u;
     oval(q,{.026,.026,.046},m,12,6);
    }
   }
  }
 }
 if(cover)return {{0,0,2.57},.073,.232,4.58,3};
 if(t<3.67)return {{0,-.04f,1.625f+.18f*a},-.09f+.164f*ease(t,0,3.67),.076f+.034f*k,4.44f-.55f*k+1.8f*a,3.6};
 if(t<6.25){
  float u=ease(t,4.55,6.25);
  return {{0,-.85f,4.65f-2.261f*u},-.293f+.74f*u,-.074f+.513f*u,2.31f+2.87f*u,3};
 }
 if(t<11.68){
 float u=ease(t,6.25,9.03),v=ease(t,9.45,11.68);
 return {{0,-.85f+.68f*u,2.389f-.119f*u},.447f-.28f*u-.243f*v,.439f-.22f*u-.10f*v,5.18f-1.241f*u+.751f*v,2.13};
 }
 float p=ease(t,11.68,14.65),q=ease(t,14.61,16.97);
 return {{0,-.17f-p*3.04f,2.27f-p*.78f+.082f*q},-.076f-.32f*p-.17f*q,.119f+.07f*p,.01f+4.68f+.094f*p+.311f*q,2.5};
}
RTCDevice device;
RTCScene scene;
void build() {
  scene = rtcNewScene(device);
  rtcSetSceneBuildQuality(scene, RTC_BUILD_QUALITY_LOW);
  auto geom = rtcNewGeometry(device, RTC_GEOMETRY_TYPE_TRIANGLE);
  rtcSetSharedGeometryBuffer(geom, RTC_BUFFER_TYPE_VERTEX, 0, RTC_FORMAT_FLOAT3,
                             p.data(), 0, sizeof(V), p.size());
  rtcSetSharedGeometryBuffer(geom, RTC_BUFFER_TYPE_INDEX, 0, RTC_FORMAT_UINT3,
                             faces.data(), 0, sizeof(Face), faces.size());
  rtcCommitGeometry(geom);
  rtcAttachGeometry(scene, geom);
  rtcReleaseGeometry(geom);
  rtcCommitScene(scene);
}
unsigned hash32(unsigned a) {
  a ^= a >> 16;
  a *= 0x7feb352d;
  a ^= a >> 15;
  a *= 0x846ca68b;
  a ^= a >> 16;
  return a;
}
float rnd(unsigned &s) {
  s = hash32(s);
  return s * 2.3283064e-10f;
}
float sq(float x) { return x * x; }
float pw(float v, int k) {
  for (int i = 0; i < k; i++)
    v *= v;
  return v;
}
V sun = V{-.56, -.43, .84}.norm();
struct Sample {
  V col;
  float z;
  float ao;
  V key;
  float vis;
};
#ifdef RIVER
#include "reach/lens.h"
#endif
#ifdef FOUNDRY
#include "city/finish.h"
#endif
Sample trace(V eye, V d, unsigned &seed) {
  RTCRayHit q{};
  q.ray = {eye.x, eye.y, eye.z, .001f, d.x, d.y, d.z, 0, 160, ~0u, 0, 0};
  q.hit.geomID = RTC_INVALID_GEOMETRY_ID;
#ifdef RIVER
  q.ray.tfar=680;
#endif
  rtcIntersect1(scene, &q);
  if (q.hit.geomID == RTC_INVALID_GEOMETRY_ID)
#ifdef RIVER
    return coast(d,eye);
#else
    return {{.008, .018, .026}, 95, 1};
#endif
  float dep = q.ray.tfar;
  int id = q.hit.primID;
  auto f = faces[id];
  auto M = m[id];
  V a = eye + d * dep;
  float u = q.hit.u, v = q.hit.v;
  V N = (n[f.i] * (1 - u - v) + n[f.j] * u + n[f.k] * v).norm();
  if (N.dot(d) > 0)
    N = N * (-1);
#ifdef RIVER
  if(M.emit<0) {
    float row=a.z*.322f,col=a.x*.33f+a.y*.33f;
    bool window=row-floorf(row)>.32f && col-floorf(col)>.23f;
    if(window){
      M.c=V{.055,.106,.174};
      M.metal=.57f;
      if(hash32(int(floorf(row)*337+floorf(col)))%11==0) { M.c={1,.61,.28}; M.emit=1.48f; }
    }
    M.emit=max(0.f,M.emit);
  }
  V O = a + N * .00067f;
#else
  V O = a + N * .002;
#endif
  auto occ = [&](V w, float far) {
    RTCRay r{O.x, O.y, O.z, .0006f, w.x, w.y, w.z, 0, far, ~0u, 0, 0};
    rtcOccluded1(scene, &r);
    return r.tfar < 0;
  };
  float co = rnd(seed) * 2 - 1, phi = tau * rnd(seed);
  V R = polar(phi) * sqrtf(1 - co * co) + Z * co;
  float ao = occ((N + R).norm(), .19f + sq(rnd(seed)) * 2.45f) ? .16f : 1.f;
  float key = sat(N.dot(sun));
#ifdef RIVER
  float vis=key>.001 && occ(sun+R*.028,120)?.056f:1.f;
#else
  float vis = key > .001 && occ(sun + R * .145, 16) ? .14f : 1.f;
#endif
  V ref = d - N * (2 * d.dot(N));
  float fr = pw(1 + N.dot(d), 2);
  // Reflections from the studio softboxes and the cutting mat.
  float bright = .075f + .25f * sat(ref.z);
  float e = M.gloss >= 120 ? 7 : 5;
  V spec = W * bright;
  spec = spec + V{1, .97, .88} *
                    (2.9 * pw(sat((ref.x * -.77f + ref.z * .638f)), e - 1) +
                     1.25 * pw(sat(ref.dot(sun)), e));
  spec = spec +
         V{.42, .79, 1} * (2.87 * pw(sat(.79 * ref.x + .61 * ref.z), e - 1) +
                           .56 * pw(sat(ref.x), 5));
  spec = spec + V{1, .6, .29} * (2.76 * pw(sat(.96 * ref.y + .28 * ref.z), 5));
  spec = spec + V{.44, .67, .91} * (.66 * pw(sat(-ref.y), 6));
  if (M.metal > .6) {
    spec =
        spec + V{1, .93, .81} * (1.15 * pw(sat(1 - 1.72 * sq(ref.z - .28)), 6) +
                                 .65 * pw(sat(1 - 1.72 * sq(ref.z + .52)), 6));
  }
  V dif = V{.154, .193, .248} + V{.18, .49, .7} * sat(N.dot({.86, .39, .34})) +
          V{.78, .32, .11} * sat(N.dot({-.24, .96, .08}));
  V color = M.c * dif * (1 - .86 * M.metal) +
            spec * (M.c * (M.metal * .87) + W * (.046 + .38 * fr)) +
            M.c * M.emit;
  if (M.c.x == amber.c.x || M.c.y == teal.c.y)
    color =
        color * (1 - .076 * powf(.5 + .5 * cosf(a.z * 134), 4) * sat(1 - N.z));
#ifdef FOUNDRY
  color=surface(a,N,d,ref,O,dep,M,color);
  if (!M.emit && (M.metal>.3f||N.z>.65f)) {
    // Short contact occlusion complements the long-range ambient term.
    ao*=occ((N+R.cross(N)*.95f).norm(),.088f)?.52f:1.f;
  }
#endif
  if(show&&a.z<.05f&&a.z>-.01f&&a.y>=-1.78&&a.y<=-.18&&fabsf(a.x)<2.23f)
    color=color+(alarm>.5?V{.67,.157,.011}:V{.017,.279,.478})*.496;
  if (M.emit)
    ao = 1;
#ifdef RIVER
  float fog=1-1/(1+dep*.0028f);
  V sunlit=M.c*V{1.72,1.14,.65}*(key*(1-.83*M.metal));
#ifdef FOUNDRY
  sunlit=sunlit*(outside?V{1.01,1.02,1.08}:V{1.175,1.14,1.073});
  if(!outside) fog*=.58f;
#endif
  return {color*(1-fog)+hazeColor*fog,dep,ao*(1-fog)+fog,sunlit*(1-fog),vis};
#endif
  return {color, dep, ao, M.c * V{1.06, .99, .92} * (key * (1 - .86 * M.metal)),
          vis};
}
V tone(V a, float v) {
  for (int i = 0; i < 3; i++) {
    float x = a[i] * v;
    a[i] =
        255 * sqrtf(sat((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14)));
  }
  return a;
}
#ifdef SHORT_STAGE
#include "shorts/common.h"
#include SHORT_STAGE
#endif
void render(float t, int w, int samples) {
#ifdef SHORT_STAGE
  p.clear(); n.clear(); faces.clear(); m.clear();
  auto cam = episode(t);
#else
  auto cam = stage(t);
#endif
#ifdef RIVER
  if(!coordsOnly)build();
#else
  build();
#endif
#ifdef FOUNDRY
  if(samples==1)samples=2;
#endif
  int h = w * 16 / 9;
#ifdef RIVER
  float dist=cam.width*focal;
#else
  float dist = cam.width * 2.68;
#endif
  V right = polar(cam.azimuth),
    dir = Z.cross(right) * cosf(cam.elevation) - Z * sinf(cam.elevation),
    up = right.cross(dir);
  V eye = cam.focus - dir * dist;
#ifdef RIVER
  survey(cam,eye,right,up,dir,dist,t);
  if(coordsOnly)return;
#endif
  vector<Sample> buf(w * h);
  vector<V> shade(w * h), linear(w * h);
  vector<unsigned char> bytes(w * h * 3);
#pragma omp parallel for schedule(dynamic, 4)
  for (int y = 0; y < h; y++)
    for (int x = 0; x < w; x++) {
      int j = x + y * w;
      unsigned seed = hash32(j + 1423);
      Sample b{};
      for (int s = 0; s < samples; s++) {
        V ray = dir * dist +
                (right * (x + .5 - w * .5 +
                          (samples == 1 ? 0 : (s % 2 - .5) * .51)) +
                 up * (h * .5 - y - .5 +
                       (samples == 1 ? 0 : ((s / 2 + s) % 2 - .5) * .51))) *
                    (cam.width / w);
        auto r = trace(eye, ray.norm(), seed);
        b.col = b.col + r.col;
        b.z += r.z;
        b.ao += r.ao;
        b.key = b.key + r.key;
        b.vis += r.vis;
      }
      buf[j] = {b.col * (1.f / samples), b.z / samples, b.ao / samples,
                b.key * (1.f / samples), b.vis / samples};
    }
#pragma omp parallel for schedule(dynamic, 8)
  for (int y = 0; y < h; y++)
    for (int x = 0; x < w; x++) {
      int j = x + y * w;
      Sample b = buf[j];
      float accum = 0, ws = 0, light = 0;
#ifdef RIVER
      constexpr int radius=2;
#else
      constexpr int radius=3;
#endif
      for (int dy = -radius; dy <= radius; dy++)
        for (int dx = -radius; dx <= radius; dx++) {
          auto &a = buf[clamp(y + dy, 0, h - 1) * w + clamp(x + dx, 0, w - 1)];
          float k = 1 / (1 + sq((a.z - b.z) * 19) + .18f * (dx * dx + dy * dy));
          accum += a.ao * k;
          light += a.vis * k;
          ws += k;
        }
      float ao = accum / ws;
      float vign = 1 - .25 * sq(2.f * x / w - 1) - .34 * sq(2.f * y / h - 1);
      linear[j] = (b.col + b.key * (light / ws)) * ((.16 + .84 * ao) * vign);
    }
  // Screen-space depth of field, using the actual hit depth.
  for (int axis = 0; axis < 2; axis++) {
#pragma omp parallel for schedule(dynamic, 6)
    for (int y = 0; y < h; y++)
      for (int x = 0; x < w; x++) {
        int j = x + y * w;
        float z = buf[j].z, r = min(1.42f, fabsf((z - dist) / z) * 2.65f) *
                                cam.blur * w / 720;
        V c = linear[j];
        float weight = 1;
        if (r > .46)
          for (int k = 1; k <= min(27, int(r * 1.68f + .4)); k++)
            for (int s : {-k, k}) {
              int idx = axis ? clamp(y + s, 0, h - 1) * w + x
                             : y * w + clamp(x + s, 0, w - 1);
              float a = 1.f / (1 + sq(k / r) * 1.95f);
              if (buf[idx].z < z - .75f)
                a *= .3;
              c = c + linear[idx] * a;
              weight += a;
            }
        shade[j] = c * (1.f / weight);
      }
    shade.swap(linear);
  }
#pragma omp parallel for
  for (int j = 0; j < w * h; j++) {
    V c = tone(linear[j], .92f);
    unsigned seed = hash32(j + 324);
    float noise = (rnd(seed) - .5) * 3;
    for (int i = 0; i < 3; i++)
      bytes[3 * j + i] = clamp(c[i] + noise, 0.f, 255.f);
  }
  fwrite(bytes.data(), 1, bytes.size(), stdout);
  rtcReleaseScene(scene);
}
int main(int argc, char **argv) {
  if (argc < 5)
    return 2;
  device = rtcNewDevice("threads=4");
  int w = atoi(argv[1]), s = atoi(argv[2]);
  for (int i=atoi(argv[3]);i<atoi(argv[4]);i+=argc>5?atoi(argv[5]):1) {
    render(i / 24.f, w, s);
    if (i % 12 == 0)
      fprintf(stderr, "frame %i\n", i);
  }
  rtcReleaseDevice(device);
}


