// STARCAT | Captured nut. World units in proportion to the pilot hole radius.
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
void screw(V o, float ang) {
  // Milled hex socket with recess and fluted rim
  band(o, 0, -2.29, .194, -2.29, alloy);
  band(o, .194, -2.29, .215, -2.19, steel);
  band(o, .215, -2.19, .215, 0, steel);
  V q;
  float l = 0;
  for (int i = 0; i <= 930; i++) {
    float t = ang + tau * i / 56.f, z = -2.21f + .132f * i / 56;
    V u = polar(t);
    if (i)
      for (float s : {-1.f, 1.f})
        quad(o + q * .211 + Z * (l + s * .053),
             o + u * .211 + Z * (z + s * .053), o + u * .266 + Z * z,
             o + q * .266 + Z * l, chrome, (q + Z * s).norm(),
             (u + Z * s).norm(), (u + Z * s).norm(), (q + Z * s).norm());
    q = u;
    l = z;
  }
  band(o, 0, 0, .441, 0, alloy);
  band(o, .441, 0, .495, .054, chrome);
  band(o, .495, .054, .495, .344, steel);
  band(o, .495, .344, .45, .392, chrome);
  band(o, .499, .064, .499, .338, amber, 6, ang - 1.03, Z, .41);
  band(o, .45, .392, .195, .392, steel);
  band(o, .237, .394, .20, .363, chrome, 6, ang);
  band(o, .20, .363, .20, .26, ink, 6, ang);
  band(o, .2, .26, 0, .26, rubber, 6, ang);
  for (int j = 0; j < 42; j++)
    band(o, .496, .081, .496, .315, j % 7 ? alloy : ink, 1, ang + tau * j / 42,
         Z, .05);
}
// Rectangular plate around a true through bore. Section is a half mesh.
void plate(float x, float off, float top, float bot, float r, Mat col,
           bool cut) {
  V o{x + off, 0, 0};
  float width = 1.8f, depth = 1.17f;
  for (int i = 0; i < (cut ? 32 : 64); i++) {
    auto corners = [&](int j) {
      int a = j / 8;
      float b = (j % 8) / 8.f;
      V edge[] = {{width, 0, 0},      {width, depth, 0},  {0, depth, 0},
                  {-width, depth, 0}, {-width, 0, 0},     {-width, -depth, 0},
                  {0, -depth, 0},     {width, -depth, 0}, {width, 0, 0}};
      V e = X * x + edge[a] * (1 - b) + edge[a + 1] * b;
      return e;
    };
    V a = corners(i), b = corners(i + 1), u = (a - o).norm(),
      v = (b - o).norm(), A = o + u * r, B = o + v * r;
    quad(a + Z * top, b + Z * top, B + v * .043 + Z * top,
         A + u * .043 + Z * top, col);
    quad(A + u * .043 + Z * top, B + v * .043 + Z * top, B + Z * (top - .043),
         A + Z * (top - .043), col, (Z - u).norm(), (Z - v).norm(),
         (Z - v).norm(), (Z - u).norm());
    quad(A + Z * (top - .043), B + Z * (top - .043), B + Z * bot, A + Z * bot,
         col, u, v, v, u);
    quad(A + Z * bot, B + Z * bot, b + Z * bot, a + Z * bot, col);
    quad(a + Z * top, b + Z * top, b + Z * bot, a + Z * bot, col);
    if (cut && (i == 0 || i == 31)) {
      V c = i ? b : a, d = i ? B : A;
      quad(c + Z * top, d + Z * top, d + Z * bot, c + Z * bot, col);
    }
  }
}
void unit(V tip, float phi, float t, bool alert) {
  V o = tip;
  Mat lamp = alert ? red : mint;
  auto part = [&](float z, float r, float len, Mat c, float b = .015,
                  int num = 64,
                  float a = 0) { cyl(o + Z * z, r, len, c, b, num, a); };
  part(.46, .183, .92, alloy, .018, 6, phi);
  part(.84, .264, .25, steel, .022, 12, phi);
  part(1.12, .39, .45, ink, .04, 32, phi);
  part(1.04, .402, .066, brass);
  part(1.44, .55, .32, chrome, .036, 12, phi);
  part(1.88, .61, .58, dark, .04);
  for (int i = 0; i < 9; i++)
    part(1.68 + i * .045, .617, .016, steel, 0);
  part(2.18, .71, .12, steel);
  part(2.29, .72, .092, lamp);
  part(2.56, .79, .425, ink, .046);
  part(2.66, .825, .15, amber);
  for (int i = 0; i < 24; i++) {
    float a = tau * i / 24;
    box(o + polar(a) * .79 + Z * 2.46, {.028, .067, .145}, alloy, 0, a);
  }
  part(2.85, .91, .19, chrome, .035);
  part(3.1, .97, .36, dark, .043);
  V h = o + Z * 4.64f;
  box(h, {3.12, 2.64, 3.1}, amber, .33);
  box(h + Z * 1.16, {3.135, 2.65, .064}, ink, .026);
  box(h + Z * 1.46, {2.72, 2.31, .33}, dark, .13);
  box(h - Y * 1.245, {2.84, .276, 1.68}, ink, .137);
  box(h - Y * 1.359, {2.57, .116, 1.43}, glass, .057);
  for (float s : {-1.f, 1.f}) {
    float eye = .51f - .435f * ease(t, 17.65, 17.74) *
                           (1 - ease(t, 17.88, 18.05)) * (s > 0);
    V centre = h + X * (s * .545f) - Y * 1.43 - Z * .04;
    if (alert) {
      for (int j : {-1, 1})
        line(centre + V{-.18f, 0, j * .19f}, centre + V{.18f, 0, -j * .19f},
             .053, lamp);
    } else
      box(centre, {.178, .09, eye}, lamp, .035);
    for (int i = 0; i < 4; i++)
      box(h + X * (s * 1.56f) + Z * (.41 - i * .27), {.085, 1.37, .14}, ink,
          .039);
    for (float a : {-1.f, 1.f}) {
      V f = h + X * (s * 1.185f) - Y * 1.33 + Z * (a * .974);
      cyl(f, .092, .04, steel, .009, 24, 0, Y);
      cyl(f - Y * .022, .052, .01, ink, 0, 6, .25, Y);
    }
    // Cat ear corner guards
    V A = h + V{.51f * s, -1.03, 1.55}, B = A + V{.89f * s, 0, 0},
      C = B + V{-.07f * s, 0, .88};
    quad(A, B, C, C, amber);
    quad(A, A + Y * .54, C + Y * .54, C, brass);
    quad(B, B + Y * .54, C + Y * .54, C, amber);
    quad(A + Y * .54, B + Y * .54, C + Y * .54, C + Y * .54, amber);
    V D = (A + B + C) * .333f - Y * .009;
    quad(D + (A - D) * .52, D + (B - D) * .52, D + (C - D) * .52,
         D + (C - D) * .52, ink);
  }
  for (int i = -2; i <= 2; i++)
    box(h + X * (i * .147) - Y * 1.326 - Z * 1.096, {.074, .036, .157}, ink);
  // Z carriage and gantry
  float x = tip.x;
  box(h + Y * 1.72, {2.07, 1.25, 2.43}, dark, .09);
  for (float s : {-1.f, 1.f})
    cyl(V{x + .68f * s, 2, 7.38f}, .155, 10.7, chrome, .018);
  box({x, 2.62, 8.72}, {3.35, 2.69, 2.17}, dark, .18);
  box({x, 2.62, 9.86}, {3.11, 2.35, .3}, amber, .083);
  box({0, 4.54, 8.77}, {20, 1.36, 2.5}, ink, .08);
  for (int i : {-1, 1}) {
    box({0, 3.795f, 8.77f + i * .72f}, {20, .18, .31}, steel, .04);
    box({9.51f * i, 4.6f, 2.55}, {1.17, 1.8, 14.74}, dark, .12);
    box({9.51f * i, 3.68f, 2.55}, {.71, .05, 14.37}, alloy);
  }
  V a = h + Z * 1.57;
  for (int i = 1; i <= 38; i++) {
    float k = i / 38.f;
    V b = a;
    b = V{x, 0, h.z + 1.57f} * (1 - k) + V{x, 2.64, 10.f} * k +
        V{2.6f * sinf(pi * k), .1f, 3.3f * sinf(pi * k)};
    line(a, b, .16, ink);
    a = b;
  }
}
struct Camera {
  V focus;
  float azimuth, elevation, width, blur;
};
// Pocket is open on the underside. A separate assembly fixture is assumed.
const float seat=-1.57f, thick=.46f, base=-2.10f;
Mat gold{{.97,.533,.087},.69,95}, edge{{.035,.54,.57},.14,58},
    ivoryMark{{.99,.94,.78},.04,52,.48},lip{{.02,.132,.172},.16,38};
float hexR(float ang,float r){
 return r*.8660254f/cosf(remainderf(ang-pi/6,pi/3));
}
void pocket(float dx,bool hex,bool cut,float accent){
 V o{dx,0,0};
 auto span=[&](float a,float rr,float z,int type){
   V v=polar(a);
   float rad=type==2?min(1.72f/max(.0001f,abs(v.x)),1.29f/max(.0001f,abs(v.y)))-rr:type==1&&hex?hexR(a,rr):rr;
   return o+v*rad+Z*z;
 };
 const int N=192;
 float R=hex?.657f:.787f;
 for(int i=0;i<(cut?N/2:N);i++){
   float a=i*tau/N,b=(i+1)*tau/N;
   auto row=[&](float r,float z,int k,float s,float h,int l,Mat mat){
     V A=span(a,r,z,k),B=span(b,r,z,k),C=span(b,s,h,l),D=span(a,s,h,l);
     quad(A,B,C,D,mat);
   };
   row(.29,-1,0,.29,seat,0,lip);
   row(.29,seat,0,R,seat,1,lip);
   row(R,seat,1,R,base+.038,1,teal);
   row(R,base+.038,1,R+.05,base,1,edge);
   row(R+.05,base,1,R+.08,base,1,accent>.3?mint:lip);
   row(R+.08,base,1,.048,base,2,teal);
   row(.048,base,2,0,base+.046,2,edge);
   row(0,base+.046,2,0,-1.047,2,teal);
   row(0,-1.047,2,.048,-1,2,edge);
   row(.048,-1,2,.29,-1,0,teal);
 }
 if(cut)for(int sign:{-1,1}){
   float r=sign*R;
   V a{o.x+.29f*sign,0,-1},b{o.x+1.72f*sign,0,-1},c{o.x+r,0,seat};
   quad(a,b,b-Z*.57,a-Z*.57,teal);
   quad(c,b-Z*.57,b+Z*(base+1),c+Z*(base-seat),teal);
 }
 if(!cut)for(int s:{-1,1})for(int j:{-1,1}){
   V pos{o.x+s*1.41f,j*.99f,base-.014f};
   cyl(pos,.129,.043,dark,.012,36);cyl(pos-Z*.018,.067,.024,ink,0,6,.24);
 }
 for(int s:{-1,1}){
  box({o.x+s*1.56f,.133f,-1.50f},{.31,.294,.102},dark,.021);
  box({o.x+s*1.56f,.133f,-1.50f},{.13,.317,.058},accent>.3f?mint:steel,.011);
 }
}
void nut(float top,float ang,bool locked){
 V o{0,0,top};
 for(int i=0;i<120;i++){
  float a=ang+tau*i/120,b=ang+tau*(i+1)/120;
  auto pos=[&](float u,float r,float z){
    return polar(u)*(r>.4?hexR(u-ang,r):r)+Z*z+o;
  };
  auto row=[&](float r,float z,float s,float h,Mat mat){
    quad(pos(a,r,z),pos(b,r,z),pos(b,s,h),pos(a,s,h),mat);
  };
  row(.28,0,.586,0,gold);row(.586,0,.635,-.054,brass);
  row(.635,-.054,.635,-.397,gold);
  row(.635,-.397,.574,-thick,brass);row(.574,-thick,.28,-thick,gold);
  row(.28,-thick,.232,-thick+.046,brass);
  row(.232,-thick+.046,.232,-.041,alloy);row(.232,-.041,.28,0,brass);
  if(i%20>2&&i%20<17){
    row(.636,-.078,.636,-.101,brass);
    row(.636,-.362,.636,-.383,brass);
  }
 }
 // A black enamel witness stripe wraps over one flat.
 V u=polar(ang+pi/6),v=Z.cross(u);
 auto paint=[&](float w,float e,Mat c){
 V A=o+u*(.551f+e),B=o+u*.326f-Z*(thick+e+.001),C=o+u*.5f-Z*(thick+e+.001);
 quad(B-v*w,C-v*w,C+v*w,B+v*w,c);
 quad(C-v*w,A-v*w-Z*.396,A+v*w-Z*.396,C+v*w,c);
 quad(A-v*w-Z*.396,A-v*w-Z*.048,A+v*w-Z*.048,A+v*w-Z*.396,c);
 };
 paint(.106,.002,ink);paint(.059,.006,locked?mint:ivoryMark);
 for(int j=0;j<3;j++)band(o,.235,-.10-j*.132,.211,-.065-j*.132,brass,84);
}
void top(float z,bool cut){
 plate(0,0,z,z-.5,.293,amber,cut);
 for(int s:{1,-1}){
 box({s*1.43f,.526f,z+.011f},{.41,1.07,.047},ink,.018);
 for(int j=0;j<6;j++)box({s*1.43f,.12f+j*.159f,z+.034f},{.34,.064,.043},alloy,.012);
 if(!cut){
  box({s*1.38f,-1.172f,z-.222f},{.46,.03,.058},ink,.01);
  box({s*1.38f,-1.193f,z-.222f},{.26,.019,.027},steel,.009);
 }
 }
}
Camera stage(float t){
 p.clear();n.clear();faces.clear();m.clear();
 bool cover=t>=18.f;
 if(cover)t=7.18f;
 bool fail=t<4.25,change=t>=4.25&&t<9.25,cut=t<2.22||(t>=11.25&&t<15.29);
 float q=ease(t,10.36,14.67);
 float lock=ease(t,10.34,10.58);
 float spin=-tau*(1.25f*t+.064f*sinf(t*6.7f));
 float nutPhi=fail?spin: -tau/3-lock*.06f;
 float phi=fail?spin-tau/3:-tau*4*q-.06*lock;
 float z=.028f-.528f*q;
 if(change){
  float s=ease(t,5.82,6.72);
  if(s<1)pocket(-4.3*s,false,false,0);
  if(s>0)pocket(4.3*(1-s),true,false,ease(t,6.7,6.99)*(1-ease(t,7.34,7.64)));
  float u=ease(t,4.44,5.49),v=ease(t,7.92,8.96);
  float h=seat-(cover?1.52f:1.06f)*(u-v)-.016f*fabsf(sinf((t-8.96f)*37))*ease(t,8.96,9.0)*(1-ease(t,9,9.2));
  nut(h,-tau/3-.34f*(1-ease(t,7.25,7.86)),false);
 }else{
  pocket(0,!fail,cut,ease(t,10.49,10.57)*(1-ease(t,11.04,11.32)));
  float gap=fail?0:1.02f*(1-ease(t,9.25,10.32));
  top(z,cut);
  screw({0,0,z+gap},phi);
  nut(seat,nutPhi,!fail&&t>=10.53);
  // Contrasting paint line on the end of the bolt.
  V a=polar(phi),p=V{0,0,z+gap-2.297f};
  box(p,{.307,.066,.013},rubber,.004,phi);box(p+a*.087f-Z*.006,{.109,.035,.014},ivoryMark,.004,phi);
  if(cut){
   for(int k:{-1,1}) {
   float x=k*1.024f;
   box({x,.027f,z-.416f},{.41,.064,.069},ink,.012);
   box({x,-.012f,z-.416f},{.31,.024,.029},t<4.25?red:mint,.005);
   box({x,.027f,-1.076f},{.41,.064,.069},ink,.012);
   box({x,-.012f,-1.076f},{.31,.024,.029},t<4.25?red:mint,.005);
   }
  }
  unit({0,0,z+gap+.26f+2.54f*ease(t,15.34,16.18)},phi,t,fail);
 }
 if(!change)for(int j:{-1,1}){
   box({j*2.22f,.28,-1.518},{.99,1.72,.87},dark,.095);
   for(int i=0;i<4;i++)box({j*2.22f,-.55f,-1.267f-i*.15f},{.76,.15,.052},steel,.016);
 }
// workshop set
  box({0, 19, 6}, {110, 1, 55}, ink);
  for (int i = -10; i <= 10; i++) {
    float a = i * 4;
    box({a, 18, 5}, {.34, 1.3, 30}, dark);
    if (i % 3 == 0)
      box({a, 17, 7}, {.15, .46, 19}, i % 2 ? mint : ivory);
    for (int j = -1; j < 5; j++) {
      V f{a + 2, 16.96f, j * 4.f};
      box(f, {3.5, 2, 3.61}, (i + j) % 4 ? dark : teal);
      box(f - Y * 1.12, {1.84, .3, .29}, rubber);
      box(f - Y * 1.12 + Z * .77, {.98, .24, .37}, (i + j) % 2 ? alloy : amber);
    }
  }
  for (int i : {-1, 1}) {
    box({i * 43.f, 2, 4}, {.5, 60, 35}, ink);
    for (int j = -6; j <= 6; j++)
      box({i * 42.57f, 3.74f * j, 6}, {.38, .25, 23}, j % 3 ? steel : mint);
  }

  
 if(cover)return {{0,0,-2.58},-.14,-.53,2.75,5};
 if(t<2.22)return {{0,0,-.88f},.11f-.18f*ease(t,0,2.22),.006f,2.85f-.43f*ease(t,0,1.96),5};
 if(t<4.25)return {{0,0,-2.06f},-.26f+.23f*ease(t,2.22,4.25),-.69f-.76f*ease(t,2.22,3.67),2.49f-.41f*ease(t,2.22,4.24),5};
 if(t<9.25){
 float k=ease(t,4.25,5.47)-ease(t,7.94,9.22);
 return {{.56f*k,0,-2.1f-.4f*k},-.09f-.17f*k,-1.36f+.81f*k,2.23f+1.27f*k,3};
 }
 if(t<11.25)return {{0,0,-2.04f},.12f-.18f*ease(t,9.25,11.25),-1.39f+.32f*ease(t,10.43,11.25),2.09f-.32f*ease(t,9.25,11.25),4};
 if(t<15.29)return {{0,0,-1.18f+.22f*ease(t,11.25,14)},-.18f+.23f*ease(t,11.25,14.67),-.033f,2.94f-.52f*ease(t,11.25,14.72),4};
 return {{0,-.12f,-.74f+.41f*ease(t,15.35,16.52)},-.56f+.31f*ease(t,15.29,18),.15f+.42f*ease(t,15.29,17.93),3.66f+1.37f*ease(t,15.32,17.93),5};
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

