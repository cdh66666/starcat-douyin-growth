// Shared desk in scene units. Light footprints and timing are explanatory.
Mat shell{{.86,.85,.76},.08,48},graphite{{.023,.036,.061},.31,66},
 pcb{{.014,.155,.115},.18,61},ice{{.35,.84,1},0,35,2},hot{{1,.105,.018},0,40,3.3},
 coral{{.93,.106,.025},.16,45},aqua{{.006,.49,.48},.11,60},lcd{{.007,.026,.047},.14,82,.27};
float pulse(float t,float a,float d){return ease(t,a,a+.065f)*(1-ease(t,a+d,a+d+.13f));}
void key(int side,float d){
 float x=side*.447f,z=.669f-.115f*d;
 V o{x,-1.31f,z};
 cyl({x,o.y,.534f},.374f,.033f,ink,.009f);
 cyl(o,.343f,.26f,d>.48f?coral:graphite,.045f);
 box(o+Z*.132f,{.32,.055,.01},shell,.004);
 if(side>0)box(o+Z*.133f,{.055,.32,.01},shell,.004);
}
void remote(float opened,float add,float sub,float lit){
 box({0,-2.56,.172},{1.99,5.12,.337},shell,.164);
 box({0,-2.56,.33},{1.91,5.02,.065},dark,.025);
 box({0,-2.97,.435},{1.982,4.3,.205},shell,.10);
 box({opened*3.6f,-.42f,.435f+opened*.49f},{1.97,.814,.204},shell,.096);
 box({0,-.409,.346},{1.68,.794,.055},pcb,.024);
 for(int s:{-1,1}){
   cyl({s*.744f,-.22,.38},.056,.017,brass,.005);
   cyl({s*.744f,-.22,.39},.029,.014,ink);
   box({s*.087f,-.078,.421},{.041,.48,.043},chrome,.008);
   for(int j=0;j<5;j++){
     float y=-.65f+j*.097f;
     box({s*.263f,y,.397},{.139,.038,.061},steel,.008);
     box({s*.456f,y,.378},{.288,.014,.006},brass);
   }
   for(int k=0;k<2;k++){
     box({s*.585f,-.565f+.214f*k,.411},{.212,.113,.064},alloy,.015);
     box({s*.585f,-.565f+.214f*k,.416},{.12,.114,.078},rubber,.006);
   }
 }
 box({0,-.48,.425},{.456,.54,.093},ink,.023);
 cyl({-.15,-.30,.475},.024,.007,steel);
 Mat lens=lit>.06?hot:Mat{{.124,.162,.235},.65,190};
 cyl({0,.073,.425},.181,.082,alloy,.024,48,0,Y);
 cyl({0,.165,.425},.15,.13,lens,.009,48,0,Y);
 for(int i=0;i<9;i++){
  float a=i*pi/18,b=(i+1)*pi/18;
  band({0,.23,.425},.15*cosf(a),.15*sinf(a),.15*cosf(b),.15*sinf(b),lens,48,0,Y);
 }
 key(1,add);key(-1,sub);
 cyl({0,-2.78,.575},.794,.11,ink,.04);
 cyl({0,-2.78,.635},.755,.147,graphite,.055);
 cyl({0,-2.78,.708},.453,.055,ink,.013);
 cyl({0,-2.78,.744},.412,.08,alloy,.037);
 for(int i=0;i<4;i++)cyl(V{0,-2.78,.712}+polar(i*pi/2)*.605,.045,.016,ivory,.006);
 for(int j=0;j<3;j++)for(int i=-1;i<=1;i++)box({i*.58f,-3.9f-.39f*j,.6},{.48,.31,.15},graphite,.074);
}
void television(int vol,bool receive){
 box({0,4.2,2.286},{7.42,.29,4.24},alloy,.115);
 box({0,4.068,2.286},{7.396,.16,4.208},ink,.075);
 box({0,3.984,2.377},{7.258,.021,3.896},lcd,.009);
 box({0,3.963,.337},{.75,.095,.242},dark,.045);
 box({0,3.90,.337},{.619,.066,.178},glass,.031);
 cyl({0,3.856,.36},.076,.03,receive?hot:alloy,.013,48,0,Y);
 for(int i:{-1,1}){
  box({i*2.24f,4,.093},{.17,1.28,.175},dark,.063,i*.4);
  for(int j=0;j<27;j++)cyl({i*(.68f+.074f*j),3.979,.298},.016,.023,rubber,0,9,0,Y);
 }
 // speaker glyph and luminous segmented level dial
 box({-1.27,3.958,1.358},{.14,.03,.22},ice,.012);
 for(int i=0;i<20;i++)box({-1.205f+.01f*i,3.955,1.358},{.012,.03,.217f+.016f*i},ice);
 for(int i=0;i<11;i++){
  float a=-.72f+i*.144f;
  cyl({-1.023f+.25f*cosf(a),3.94f,1.358f+.25f*sinf(a)},.022,.018,ice,0,16,0,Y);
 }
 for(int i=0;i<12;i++){
   box({-.596f+.17f*i,3.95,1.358},{.112,.047,.41},i<vol?Mat{{.001,.67,.27},0,22,1.4}:Mat{{.014,.029,.061},.06,25,.35},.02);
 }
}
Camera stage(float t){
 p.clear();n.clear();m.clear();faces.clear();
 float plus=0,minus=0,flash=0;bool receive=false;
 float starts[]={.12f,1.02f,3.53f,5.24f,8.06f,10.36f,12.84f,15.13f};
 for(int k=0;k<8;k++){
   bool neg=k==6;
   float elapsed=t-starts[k];
   (neg?minus:plus)+=pulse(elapsed,0,k<2?.4:.72);
   if(k<2)continue;
   for(int i=0;i<3;i++){
     float a=elapsed-.095f-(i==0?0:i==1?(neg?.43f:.18f):.62f);
     float y=.397f+4.69f*a;
     if(a<0)continue;
     flash+=pulse(a,0,.07f);
     float end=k<4?1.823f:3.828f;
     if(k>=4&&y>=end&&y<end+.52)receive=true;
     if(y>end)continue;
     // Short widening wavefronts, not a continuous laser.
     float w=.09f+.118f*y;
     for(int j=-14;j<=14;j++){
       float x=j/14.f;
       cyl({w*x,y-.127f*x*x,.425},.041,.04,hot,.017,10);
     }
   }
 }
 box({0,0,-.11},{32,30,.22},Mat{{.052,.081,.109},.08,24},.08);
 for(int j=-18;j<=18;j++)box({j*.462f,6.35,3},{.422,.29,8},dark,.03);
 remote(ease(t,2,2.84),plus,minus,flash);
 television(3+3*(t>=9.5)+3*(t>=11.8)-3*(t>=14.28)+3*(t>=16.57),receive);
 float x=-4.6f*(1-ease(t,0,.31))+4.8f*ease(t,6.8,7.86);
 box({x,1.91,.612},{2.66,.152,1.222},coral,.07);
 box({x,1.82,.61},{2.48,.039,1.05},Mat{{.32,.029,.011},.19,44},.019);
 for(int k:{-1,1})line({x-.20f,1.784f,.565f-.2f*k},{x+.20f,1.784f,.565f+.2f*k},.038,ivory);
 for(int k=-5;k<=5;k++)box({x+k*.21f,1.795,.96},{.1,.02,.077},amber,.008);
 box({x,1.92,.07},{2.72,.54,.135},ink,.059);
 if(t>=2&&t<5.15){
  float q=ease(t,2,3.19)*(1-ease(t,4.6,5.15));
  return {{0,1.05f-1.18f*q,.48f},-.08f-.37f*q,.87f-.077f*q,4.55f-2.21f*q,2};
 }
 return {{0,1.05,.48},-.08,.87,4.55,2};
}

