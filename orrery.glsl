uniform vec4 cam1,cam2,cam3;
float pentagram(vec2 p,float r,float width){
    float a=mod(atan(p.y,p.x)+PI*.5+PI/5.,TAU/5.)-PI/5.;
    vec2 q=vec2(cos(a),abs(sin(a)))*length(p);
    vec2 d=q-vec2(r,0.);
    vec2 v=vec2(-1.809017,.587785)*r;
    return line(length(d-v*clamp(dot(d,v)/dot(v,v),0.,1.)),width);
}
float seal(vec2 q,float spin){
    float r=length(q),a=atan(q.y,q.x);
    float c=.0;
    vec2 z=rot(spin)*q;
    if(r<1.07){
        c=pentagram(rot(.29)*z,.84,.049);
        c+=line(r-.937,.033)+line(r-.999,.011);
    }
    float stars=mod(a-spin,TAU/5.)-PI/5.;
    float rim=mod(a+.72*spin,TAU/10.)-PI/10.;
    c+=line(r-1.305,.14)+line(r-1.131,.019)+line(r-1.519,.033);
    c+=line(r-1.726,.102)*smoothstep(.14,.24,abs(sin(68.*a-39.*spin)));
    c+=line(r-1.923,.025)+line(r-2.095,.047);
    c+=line(r-2.448,.18)*smoothstep(.057,.068,abs(rim));
    c+=line(r-2.712,.035);
    float poly=r*cos(stars);
    c+=line(poly-3.15,.077)+line(poly-3.32,.022);
    c+=line(r*cos(rim)-3.969,.024);
    c+=line(r-4.153,.032)+line(r-4.385,.082)+line(r-5.13,.029);
    c+=line(r-5.49,.129)*smoothstep(.04,.09,abs(stars));
    c+=line(r-6.14,.032)+line(r-6.29,.012)+line(r-7.44,.066);
    c+=line(r-4.742,.198)*smoothstep(.52,.75,cos(50.*a+spin*28.));
    c+=line(r-5.87,.141)*smoothstep(.52,.75,cos(164.*a-spin*4.));
    c+=line(r*sin(stars),.027)*ease(2.71,2.79,r)*ease(5.13,5.07,r);
    c+=line(r*sin(rim),.058)*ease(3.47,3.54,r)*ease(4.22,4.15,r);
    vec2 u=vec2(cos(stars),sin(stars))*r-vec2(5.439,0);
    c+=line(length(u)-.425,.058)+pentagram(u.yx,.34,.041);
    return min(1.33,c);
}
float plane(vec2 p,vec4 orb,float roll,float spin,float dir){
    vec2 v=rot(-roll)*(p-orb.xy);
    float tilt=orb.w;
    float radius=orb.z*control.x;
    float scale=1.+dir*v.y*sqrt(max(.0,1.-tilt*tilt))/(.93*tilt);
    vec2 q=vec2(v.x,v.y/tilt)/(max(.032,scale)*radius);
    float d=length(q);
    float g=gridlines(rot(spin*.235+1.)*q*1.24,.009);
    float light=seal(q,spin+control.y);
    float fade=ease(.02,.57,scale)*ease(19.,6.3,d);
    return (light+.27*g)*fade;
}
vec3 orrery(vec2 p){
    float t=F-3054.,warm=ease(3314.,3344.,F);
    float roll=cam2.x;
    vec4 upper=vec4(cam2.zw,cam3.xy);
    vec2 center=cam3.zw;
    // Continuous displacement. Cross the boundary an integral number of times.
    float travel=3.*ease(3308.,3347.,F)+2.*ease(3594.,3629.,F);
    p.y=fract(p.y+.5+travel)-.5;
    float mainPlane=plane(p,cam1,roll,cam2.y,1.-2.*ease(3469.,3481.,F));
    float top=plane(p,upper,roll,-cam2.y*1.29,-1.);
    float m=mainPlane*(ease(3432.,3410.,F)+ease(3482.,3505.,F))+top*ease(3510.,3485.,F);
    vec2 q=p-center;
    float d=length(q);
    vec2 u=rot(.77*roll)*p;
    float smoke=fbm(u*4.+vec2(t*.006,t*.002));
    float cloud=pow(sat(1.81*smoke-.38),3.);
    vec3 cool=vec3(.056,.34,.49)+vec3(.14,.314,.35)*smoke;
    vec3 gold=vec3(.315,.071,.092)+vec3(.51,.308,.157)*smoke;
    vec3 col=mix(cool,gold,warm);
    float sky=.52+.48*sin(.071*F);
    col+=mix(vec3(.52,.423,.32),vec3(.49,.28,.035),warm)*cloud*(.52+.75*sky);
    float shine=.37+.36*ease(3167.,3184.,F)*ease(3295.,3279.,F)+.18*warm;
    float streak=.09*pow(n(vec2(atan(q.y,q.x)*51.,d*5.+t*.016)),3.);
    col+=mix(vec3(1.,.82,.74),vec3(1.,.63,.135),warm)*shine*(1.23+streak)*exp(-d*2.68);
    col+=vec3(1.,.65,.41)*exp(-abs(d-.117)*55.)*.115;
    vec3 ink=vec3(1.,.927,.755);
    col=mix(col,ink,sat(m)*.85);
    col+=vec3(1.,.76,.49)*m*.108;
    return col;
}
