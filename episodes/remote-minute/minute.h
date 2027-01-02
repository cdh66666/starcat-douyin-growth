Mat orange{{1,.218,.018},.24,70},azure{{.02,.43,.81},.31,78},wave{{.01,.55,1},0,48,2.6};
void floorSet(){
 box({0,0,-.105},{35,35,.21},Mat{{.044,.075,.102},.07,30});
 for(int s:{-1,1})for(int j=-2;j<13;j++){
  box({s*1.86f,j*.79f,.003},{.056,.43,.006},steel);
  box({s*2.03f,j*.79f,.003},{.018,.77,.006},alloy);
 }
}
void wheel(V o,float angle,float phase,int sign){
 V ax=polar(angle),side=Z.cross(ax);
 auto disc=[&](float offset,float r,float len,Mat col,float b){cyl(o+ax*(offset*sign),r,len,col,b,40,0,ax);};
 disc(0,.415,.35,rubber,.064);disc(.17,.305,.042,graphite,.014);
 disc(.194,.241,.026,alloy,.009);disc(.21,.144,.035,orange,.009);disc(.23,.067,.038,chrome,.008);
 for(int j=0;j<18;j++){
  float a=j*tau/18+phase;
  V r=side*cosf(a)+Z*sinf(a);
  line(o+r*.405-ax*.126,o+r*.405+ax*.126,.024,ink);
  if(j%3==0)line(o+r*.076+ax*(.222f*sign),o+r*.264+ax*(.212f*sign),.033,j==0?shell:dark);
 }
}
void car(float y,float steer,float phase,float hood,float pack,float servo,float motor,bool rig){
 V c{0,y,rig?.69f:.429f};
 if(rig)box({0,y,.258},{1.08,1.54,.512},teal,.08);
 box(c-Z*.042,{1.48,2.96,.245},graphite,.099);
 for(int k:{-1,1}){
  V axle=c+Y*(k*.985f);
  cyl(axle,.063,1.932,steel,.009,24,0,X);
  for(int s:{-1,1}){
   wheel(axle+X*(s*.98),k>0?steer:0,phase,s);
   box(c+V{s*.621f,k*1.425f,.153f},{.24,.106,.126},k>0?ice:red,.04);
  }
  box(c+Y*(k*1.47),{1.67,.146,.16},dark,.07);
  box(c+V{k*.739f,0,.022f},{.087,1.01,.147},orange,.036);
 }
 // Steering linkage and servo
 V a=c+V{0,.79,.235};
 box(a,{.721,.486,.322},servo>.5?azure:ink,.041);
 cyl(a+Z*.20,.141,.124,alloy,.021);
 V tip=a+V{.36f*sinf(steer),.36f*cosf(steer),.281f};
 line(a+Z*.281,tip,.048,shell);
 for(int s:{-1,1})line(tip,c+V{.79f*s+.17f*sinf(steer),1.18f,.117},.026,chrome);
 // Drive motor, battery, radio module
 V b=c+V{0,-1.016,.298};
 cyl(b,.212,.844,steel,.037,48,0,X);
 for(int s:{-1,1})cyl(b+X*(s*.399),.22,.097,motor>.5?hot:brass,.021,40,0,X);
 for(int i=-3;i<=3;i++)cyl(b+X*(i*.078),.218,.027,dark,.006,32,0,X);
 for(int s:{-1,1}){
  V q=c+V{-.37f-pack*.57f,s*.183f-.045f,.293f+pack*.93f};
  cyl(q,.169,.756,s==1?orange:amber,.014,36,0,X);
  cyl(q+X*.312,.17,.093,ink,.006,36,0,X);
  cyl(q+X*.377,.089,.042,chrome,.011,36,0,X);
  box(c+V{-.386f,s*.183f-.045f,.117f},{.731,.313,.05},rubber,.012);
 }
 box(c+V{.384f,0,.244f},{.59,1.10,.245},pcb,.043);
 box(c+V{.368f,0,.407f},{.31,.346,.102},(servo+motor)>.3?wave:ink,.017);
 for(int j=-3;j<=3;j++)for(int s:{-1,1})
 box(c+V{.368f+s*.192f,j*.052f,.389f},{.09,.026,.041},chrome);
 line(c+V{.61,.4,.29},c+V{.63,.43,.96},.021,ink);
 for(int s:{-1,1}){
  line(c+V{.516f,.471f*s,.373f},c+V{.52f,.77f*s,.439f},.027,s>0?azure:coral);
  line(c+V{.52f,.77f*s,.439f},c+V{.281f,.93f*s,.422f},.027,s>0?azure:coral);
 }
 if(hood<1){
  V h=c+V{-hood*3.85f,0,.385f+hood*.95f};
  box(h,{1.42,2.8,.36},orange,.158);
  box(h+Z*.21,{1.24,1.57,.45},glass,.209);
  box(h+V{0,-.126,.431},{1.02,.88,.095},orange,.046);
  for(int s:{-1,1}){
    box(h+V{s*.251f,1.056,.183},{.123,.456,.012},ink,.005);
    box(h+V{s*.251f,-.126,.481},{.123,.825,.007},ink);
  }
  for(int i=0;i<4;i++)box(h+V{0,-.895f-.103f*i,.187},{.9,.046,.021},dark,.01);
 }
}
void transmitter(float throttle,float steering){
 box({0,-1.36,.251},{2.96,1.68,.502},ink,.239);
 box({0,-1.36,.491},{2.85,1.58,.156},dark,.075);
 for(int s:{-1,1}){
  box({1.216f*s,-1.93,.309},{.616,1.68,.61},graphite,.287,.183*s);
  V o{.713f*s,-1.33,.569};
  cyl(o,.552,.09,steel,.021);
  cyl(o+Z*.051,.498,.09,rubber,.03);
  V end=o+V{s==1?steering*.343f:0,s==-1?throttle*.347f:0,.343f};
  line(o,end,.093,chrome);
  cyl(end,.238,.164,s>0?azure:orange,.063);
  cyl(end+Z*.083,.163,.022,ink,.008);
  for(int i=-2;i<=2;i++)box(end+V{0,i*.049f,.102f},{.22,.017,.017},alloy,.008);
 }
 cyl({0,-.357,.313},.094,.681,ink,.04,28,0,Y);
 for(int i=0;i<3;i++)box({0,-1.152f-.115f*i,.578},{.193,.058,.024},mint,.01);
}
void radio(float t){
 for(int i=0;i<4;i++){
  float y=fmodf(t*2.27f+i*1.23f,4.92f);
  if(y>.06&&y<4.23)
   for(int j=-14;j<14;j++){
    auto point=[&](float a){return V{(.20f+.205f*y)*a,y-.214f*a*a,.45f};};
    line(point(j/14.f),point((j+1)/14.f),.026,wave);
   }
 }
}
Camera buggy(float t){
 p.clear();m.clear();n.clear();faces.clear();floorSet();
 bool first=t<5,rig=t>=48;
 float speed=t>=45?0:first?ease(t,.62,3.96):ease(t,41.36,44.76);
 float pos=first?3.41f+speed*2.86f:4.07f+speed*4.01f;
 float steer=(ease(t,29.41,30.26)-ease(t,31.12,31.75)+ease(t,36.78,37.58)-ease(t,38.1,38.85))*.46;
 float gas=first?pulse(t,.28,3.61):t>45?1:pulse(t,28.21,3.5)+pulse(t,39.6,4.92);
 float lift=ease(t,33.16,34.3)*(1-ease(t,41.5,42.48));
 if(rig){
  float up=ease(t,49.41,50.49)-ease(t,52.24,53.43);
  float spin=7*(min(t-48,1.52f)+max(0.f,t-53.35f));
  car(0,0,-spin,1,up,0,up<.08,true);
  return {{.09,0,.94},.61f+.17f*ease(t,48,55),.861f,4.05,2};
 }
 transmitter(gas,steer*2);
 if(first||t<33.2||t>=45)box({0,1.12,.542},{2.98,.146,1.083},coral,.064);
 if(first||t<33.2||t>=45)for(int k:{-1,1})line({-.2f,1.031f,.553f-.20f*k},{.2f,1.031f,.553f+.2f*k},.039,shell);
 if((first&&t>.48&&t<3.87)||(t>=30&&t<33.24)||t>=45)radio(t);
 car(pos,steer,-pos/.429f,lift,0,t>35&&t<39,t>=39&&t<42,false);
 if(first)return {{0,1.90f+1.17f*speed,.48},-.057f,1.105f,6.29f+speed*1.20f,2};
 if(t<30)return {{0,-1.04,.43},-.29f,.961f,3.95,3};
 if(t<33.2||t>=45)return {{0,1.92,.39},-.06f,1.09f,5.98,2};
 if(t<36)return {{.17,4.08,.575},.44f-.33f*ease(t,33.2,36),1.05f,3.41f-.82f*ease(t,34.14,36),2};
 if(t<39)return {{0,4.88,.52},-.25f,1.22f,3.01,2};
 if(t<42)return {{0,3.294,.532},.48f,.867f,3.29,2};
 return {{0,pos+.26f,.48},.63f-.35f*ease(t,42,45),.617f,4.06,3};
}

Camera stage(float t){
 if(t<5||(t>=28&&t<55))return buggy(t);
 if(t>=60){
    float f=t-60;
    Camera v=ir(f<5?.35f+fmodf(f,1.39f):8.06f+fmodf(f-5,2.3f));
    return {{0,.873,.352},-.04f,.956f,4.45f,2};
 }
 if(t<15){
   float push=pulse(t,5.72,2.17)+pulse(t,9.63,1.25)+pulse(t,12.3,1.54);
   bool minus=t>11.55;
   p.clear();m.clear();n.clear();faces.clear();floorSet();
   remote(ease(t,5.12,6.38),minus?0:push,minus?push:0,0);
   float sign=minus?-1:1;
   if(push>.42){
     for(int j=0;j<4;j++){
       float q=fmodf(t*1.47f+.25f*j,1.f);
       cyl({sign*(.438f-.19f*q),-.803f+.381f*q,.433},.028,.018,mint,.006,12);
     }
     cyl({0,-.455,.487},.038,.021,mint,.009);
   }
   if(t>=7&&t<9.55){
    p.clear();m.clear();n.clear();faces.clear();
    floorSet();
    float d=ease(t,7.54,8.43);
    box({0,0,.098},{2.7,1.57,.19},pcb,.054);
    for(int s:{-1,1}){
      box({s*.672f,0,.228},{1.19,.614,.072},d>.984?mint:brass,.024);
      for(int i=0;i<4;i++)box({s*.795f,-.433f-.077f*i,.202},{.47,.02,.013},brass);
    }
    cyl({0,0,.84f-.424f*d},.503,.302,d>.984?mint:ink,.044);
    cyl({0,0,1.077f-.424f*d},.72,.229,coral,.079);
    box({0,0,1.201f-.424f*d},{.663,.104,.026},shell,.01);
    box({0,0,1.201f-.424f*d},{.104,.663,.026},shell,.01);
    return {{0,0,.613},-.22f,.295f,2.59,2};
   }
   return {{0,-.695,.512},-.083f+.13f*ease(t,6,14),1.226f,2.67f-.38f*ease(t,5,7),2};
 }
 if(t<28){
   float clock=t<18?3.45f+(t-15)*.51f:t<21.24?8.035f+(t-18)*.64f:t<24.59?10.38f+(t-21.24)*.643f:12.78f+(t-24.59)*.69f;
   Camera v=ir(clock);
   if(t>=19.35&&t<21.24)return {{0,3.85,.858},.049f,.36f,3.98,2};
   return v;
 }
 // Live-view analogy. Only the sensor preview visualizes the diode.
 p.clear();m.clear();n.clear();faces.clear();floorSet();
 float button=pulse(t,56.02,1.04)+pulse(t,58.05,1.53);
 remote(0,button,0,button>.3&&fmodf(t, .34f)<.20f?1:0);
 return {{0,-.45,.43},pi,.627f,2.973,2};
}

