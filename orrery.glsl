uniform vec4 cam1,cam2,cam3;
float starBorder(vec2 q,float spin){
    float halfSector=PI/5.;
    float a=abs(mod(atan(q.y,q.x)+PI*.5-spin+halfSector,2.*halfSector)-halfSector);
    vec2 v=length(q)*vec2(cos(a),sin(a))-vec2(.766,0);
    vec2 edge=.404*vec2(.809017,.587785)-vec2(.766,0);
    return line(length(v-edge*clamp(dot(v,edge)/dot(edge,edge),0.,1.)),.077);
}
float seal(vec2 q,float spin){
    float r=length(q),a=atan(q.y,q.x);
    float s=mod(a-spin+PI/3.,PI/3.)-PI/6.;
    float radial=mod(a-spin+PI/12.,PI/6.)-PI/12.;
    float t=mod(a+.55*spin+PI/10.,TAU/10.)-PI/10.;
    float poly=r*cos(s),dec=r*cos(t);
    float c=0.;
    if(r<1.06)c=starBorder(q,spin*.82+.46)+line(r-.918,.024)+line(r-.99,.031);
    c+=line(r-1.144,.066)*smoothstep(.084,.121,abs(t));
    c+=line(r-1.252,.018)+line(r-1.338,.023);
    float comb=smoothstep(.35,.61,cos(a*104.+spin*32.));
    c+=line(r-1.495,.084)*comb;
    c+=line(r-1.63,.065)+line(r-1.755,.014);
    c+=line(r-1.927,.069)+line(r-2.014,.022);
    c+=line(r-2.15,.147)*smoothstep(.13,.17,abs(s))*ease(.27,.244,abs(s));
    c+=line(r-2.46,.013)+line(r-2.56,.031);
    c+=line(poly-2.92,.098)+line(poly-3.14,.038);
    c+=line(r*sin(radial),.064)*ease(1.83,2.,r)*ease(3.48,3.32,r);
    c+=line(r*sin(radial),.06+.125*ease(2.,2.73,r))*ease(2.,2.4,r)*ease(2.89,2.8,r);
    c+=line(r-3.676,.025)+line(r-3.8,.087);
    c+=line(r-4.34,.019)+line(r-4.49,.055)+line(r-5.65,.021);
    c+=line(r-4.81,.104)*smoothstep(.075,.106,abs(t));
    c+=line(r-5.296,.105)*smoothstep(.48,.71,cos(86.*a+spin*28.));
    c+=line(r-6.423,.042)+line(r-6.94,.08)*smoothstep(.21,.38,cos(32.*a));
    c+=line(r*sin(s),.049)*ease(1.96,2.06,r)*ease(3.3,3.,r);
    c+=line(r*sin(t),.061)*ease(2.34,2.47,r)*ease(2.96,2.87,r);
    c+=line(r*sin(t),.029)*ease(3.59,3.7,r)*ease(4.55,4.49,r);
    return min(1.2,c);
}
float plane(vec2 p,vec4 orb,float roll,float spin,float dir){
    vec2 v=rot(-roll)*(p-orb.xy);
    float tilt=orb.w;
    float radius=orb.z*control.x;
    float scale=1.+dir*v.y*sqrt(max(.0,1.-tilt*tilt))/(1.23*tilt);
    vec2 q=vec2(v.x,v.y/tilt)/(max(.032,scale)*radius);
    float d=length(q);
    vec2 gr=rot(-.43*spin+.38)*q;
    float g=gridlines(gr*.933,.008)*.89+gridlines(gr*9.33,.020)*.41;
    float light=seal(q,spin+control.y);
    float cue=ease(3115.,3146.,F)*ease(3190.,3171.,F);
    if(cue>0.){
        light=mix(light,(seal(q,spin+.016+control.y)+seal(q,spin-.016+control.y))*.5,cue*.623);
        if(dir<0.)light*=mix(1.,ease(3.65,3.57,d),cue);
        g*=1.-.17*cue;
    }
    float fade=ease(.02,.21,scale)*ease(22.,9.,d);
    return (light*ease(8.,6.,d)+g)*fade;
}
vec3 orrery(vec2 p){
    float t=F-3054.,warm=ease(3318.,3342.,F);
    float roll=cam2.x;
    vec4 upper=vec4(cam2.zw,cam3.xy);
    vec2 center=cam3.zw;
    float travel=4.*ease(3308.,3351.,F)+3.*ease(3594.,3632.,F);
    p.y=fract(p.y+.5+travel)-.5;
    float align=ease(3120.,3150.,F)*ease(3191.,3170.,F);
    upper.y+=.056*align;
    upper.z*=1.+.38*align;
    upper.w+=.154*align;
    vec4 lower=cam1;
    lower.w+=.019*align;
    lower.x-=.021*align;
    float mainPlane=plane(p,lower,roll,cam2.y+.104*align,1.-2.*ease(3469.,3481.,F));
    float top=plane(p,upper,roll,-cam2.y*.64+.382,-1.);
    float m=mainPlane*(ease(3426.,3406.,F)+ease(3492.,3515.,F))+top*ease(3502.,3472.,F);
    float pass=ease(3427.,3458.,F)*ease(3524.,3508.,F);
    vec2 bridge=rot(.63-.017*(F-3461.))*(p+vec2(.04,.15));
    bridge=bridge/(1.36+bridge.x*.6);
    bridge.x+=.023*(F-3470.);
    m+=pass*(.72*gridlines(bridge*3.6,.008)+.217*gridlines(bridge*36.,.04));
    vec2 q=p-center;
    float d=length(q);
    vec2 u=rot(.73*roll)*p;
    float smoke=fbm(u*3.1+vec2(t*.0033,t*.002));
    float cloud=pow(sat(1.67*smoke-.24),3.);
    vec3 cool=vec3(.019,.24,.36)+vec3(.122,.312,.435)*smoke;
    vec3 gold=vec3(.312,.091,.074)+vec3(.389,.242,.119)*smoke;
    vec3 col=mix(cool,gold,warm);
    float sky=.56+.42*sin(.071*F);
    col+=mix(vec3(.24,.24,.21),vec3(.47,.276,.042),warm)*cloud*(.61+.64*sky);
    vec3 ink=mix(vec3(1.,.888,.746),vec3(1.,.973,.788),warm*.77);
    col=mix(col,ink,sat(m)*(.814-.24*ease(3492.,3516.,F)*ease(3576.,3547.,F)));
    col+=vec3(1.,.817,.557)*m*.101;
    float whiteout=ease(3166.,3185.,F)*ease(3256.,3204.,F);
    float light=.31+.57*whiteout+.40*warm;
    float mid=ease(3110.,3140.,F)*ease(3183.,3163.,F);
    light*=1.-.66*mid;
    float haze=exp(-sq((p.y-.12-p.x*.068)*4.4)-sq((p.x+.362)*1.62));
    col+=mid*haze*vec3(.107,.181,.135);
    col=mix(col,vec3(.981,.89,.76),sat(m)*mid*.664);
    vec3 flare=mix(vec3(1.,.915,.87),vec3(1.,.76,.278),warm);
    float fog=exp(-1.74*d*d);
    col=mix(col,flare,sat(light*fog*(.723+.397*cloud)));
    col+=flare*exp(-d*3.3)*(.086+.141*warm);
    vec2 drift=vec2(.032,.003)*(F-3162.);
    for(int j=0;j<4;j++){
        vec2 off=j==0?vec2(.287,-.147):j==1?vec2(-.654,-.043):j==2?vec2(.142,.079):vec2(-.03,-.467);
        vec2 pk=(p-off-drift*(.68+.245*float(j)))*vec2(10.,20.);
        float soft=fbm(pk*1.85+vec2(3.,9.));
        col=mix(col,ink,sat((j==0||j==3?.97:.365)*mid*ease(1.58,.35,length(pk)-soft*.77)*(.26+soft*1.05)));
    }
    col+=vec3(.47,.233,.09)*pow(n(vec2(atan(q.y,q.x)*91.,d+t*.015)),4.)*exp(-d*5.)*.16;
    col=mix(col,vec3(.9,.84,.709),mid*.42*exp(-sq((p.x-.099)*3.64)-sq((p.y+.465)*12.)));
    return col;
}
