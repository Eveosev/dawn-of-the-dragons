   if(m==20 && !painted && u.opt.y==7.){
     // Inverse of the neutral wrist transform. Folds follow the knuckles even when curled.
     bool green=base.g>1.25*base.b && base.g>.8*base.r;
     float cap=green?1.006824:.96376;
     float s0=green?1.598533:.9144477;
     float loc=green?.373:.231;
     float3 local=float3(-(p.y+.001)/(green?1.167:.972),(loc-abs(p.x))/(green?1.16:1.),(p.z-cap)/(green?.949:1.))*(1000./s0);
     float x=local.x,y=local.y,d=-local.z;
     float isArm=step(.166,abs(p.x))*step(p.z,1.909);
     float hand=smoothstep(-.9,18.,d)*isArm;
     float palm=smoothstep(-6.,7.,y);
     float wave=N3(p*58.)-.5;
     float w=fb(float2(x,d)*.11)+.18*fb(float2(x,d)*.48)-.58;
     float large=N3(p*24.);
     float a1=d+.253*x+.0028*x*x+2.43*w;
     float a2=d-.127*x+.0037*x*x+2.16*w;
     float a3=x+5.-.0139*sq(d-52.)-2.*w;
     float a4=x+.063*d+3.83*wave;
     float upPalm=1.-smoothstep(93.,132.,d);
     float s=exp(-sq((a1-91.)*.698))+.81*exp(-sq(a2-72.))+.53*exp(-sq((a3-9.)*.629))+.51*exp(-sq((a2-75.)*1.24));
     s*=upPalm*palm*smoothstep(12.,31.,d);
     float baseJoint=smoothstep(100.,117.,d);
     float dx=d+.096*abs(x)+.0062*sq(x)-.053*x+1.36*w;
     float kn=exp(-sq(.427*(dx-151.)))+.777*exp(-sq(.553*(dx-176.)))+.684*exp(-sq((dx-114.)*.328));
     float crease=kn*(.751+.25*cos(2.68*dx+.133*x));
     float ridge=saturate(1.-abs(.5-fract(.042*(a4+18.+.083*(d-98.))))*6.81);
     float knuckles=smoothstep(25.,60.,d)*(1.-palm)*upPalm;
     float fold=s+.463*crease+.294*ridge*knuckles;
     float scar=exp(-sq((d-35.+x*.22+2.*w)*.517))*palm;
     float fingerprint=sin(12.16*sqrt(.83*sq(y-4.)+.92*sq(x*.059+8.7)+sq(d-81.+.046*x))+.24*w);
     float micro=(fine*(.21*fingerprint+.79*pores)+1.38*w+.487*dermis)*.61;
     float vein=fb(p.zy*10.139+p.x*9.43+.041*w);
     float veins=exp(-sq((vein-.461)*65.))*smoothstep(.13,.58,large)+.38*exp(-sq((vein-.47)*27.));
     float height=(.135*micro-.641*fold+.131*scar+.259*veins)*hand+.061*isArm*micro;
     float3 X=dfdx(P),Y=dfdy(P);float3 tx=cross(Y,N),ty=cross(N,X);float det=dot(X,tx);
     float3 grad=(tx*dfdx(height)+ty*dfdy(height))*sign(det)/max(1.e-10f,abs(det));
     detail-=grad*.000382/(1.+.00062*length(grad));
     float stain=smoothstep(.54,.73,fb(p.xz*73.4+p.y*91.42))*step(.31,dermis);
     float fuzz=1.-smoothstep(.158,.324,der);
     shade*=1.+isArm*(.127*wave+.06*micro-.223*stain+.137*(large-.62));
     shade*=1.-hand*(min(.49,.32*fold)+.084*knuckles+.044*scar);
     base*=1.+isArm*(green?float3(-.219,-.159,-.031):float3(-.133,-.032,-.059));
     base*=1.-(green?.131:.098)*veins*isArm*float3(1.45,.73,.19);
     base*=1.-hand*float3(.08,.173,.144)*kn;
     base*=1.-hand*float3(.091,.116,.162)*step(.37,large);
     if(a.a.x>.017 && hand>0.){
       float c=smoothstep(.036,.5,a.a.x);
       rough=mix(rough,.311,c);spec+=.214*c;
       base=mix(base,green?float3(.233,.211,.119):float3(.322,.157,.144),.671*c);
     }
     if(green&&isArm>.0&&p.z>1.4){
       float2 pt=float2(p.y,p.z-1.712);
       float h=length(pt*float2(.714,.981))+.007*w;
       float a=atan2(pt.y,pt.x);
       float mark=.6*exp(-sq((h-.076-.011*sin(a*3.))*216.))+.71*exp(-sq((h-.061-.014*cos(a*6.))*168.))+.31*exp(-sq((h-.091)*226.));
       mark*=smoothstep(.433,.488,abs(p.x));
       base=mix(base,base*float3(.221,.458,.528),mark*(.633+.19*w));
       float scar=exp(-sq((p.z-1.735-.296*p.y+.002*w)*472.))*smoothstep(.407,.49,abs(p.x));
       base*=1.+scar*.214;
     }
   }
