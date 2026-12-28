uniform float roll;
vec3 dust(vec2 p,float t){
    float b=fbm(rot(.29)*p*3.+t*.0018);
    return vec3(.012,.012,.043)+vec3(.069,.053,.201)*b*b;
}
vec3 world(vec2 p){
    vec3 col=vec3(0);
    float r=length(p);
    float v=sat(1.-sq(r*.965));
    float t=F;
    if(t<37.)return col;
    if(t<80.){
        vec2 q=p-vec2(0.,-.04+.15*sin(F*.14));
        float beams=(.35*n(vec2(68.*p.x,t*.09))+.65*n(vec2(161.*p.x,t*.04)));
        col=vec3(.077,.196,.224)*exp(-r*r*2.)+vec3(.66,.97,.94)*beams*beams*ease(54.,75.,F)*v*1.61;
        col+=vec3(.52,.92,1.)*beam(q+vec2(.0,.21))*ease(59.,76.,F);
        return mix(col,vec3(1),ease(69.,75.,F));
    }
    if(t<291.){
        bool red=t>=109.&&t<148.;
        float k=t>285.?mix(.229,.064,ease(285.,289.,t)):.241;
        vec2 q=rot(-roll)*p/k;
        float m=gridlines(q,.013);
        vec3 bg=red?vec3(.172,.033,.051):t>=177.&&t<209.?vec3(.104,.078,.273):vec3(.048,.111,.219);
        col=bg*(.54+.46*v)+m*vec3(.67,.735,.895)*(.44+.41*sin(t*.247)+.12);
        if(t<87.)col+=vec3(.51,.98,.98)*beam(p+vec2(-.1,.43))*ease(90.,81.,t);
        return mix(col,vec3(.78,1.,.97),ease(83.,79.,t));
    }
    if(t<297.)return vec3(.04,.071,.151)*v;
    if(t<359.)return (t<305.||t>=317.&&t<331.)?vec3(.958,.955,.981):vec3(.157,.025,.043)*v;
    if(t<649.||t>=798.&&t<1045.){
        col=dust(p,t)+vec3(.106,.108,.236)*(.49-p.y);
        if(t<649.)col=mix(vec3(.137,.018,.038)*v,col,ease(359.,371.,F));
        return col;
    }
    if(t<798.){
        float a=fbm(rot(t*.011)*p*7.+vec2(6.,t*.013));
        float grain=fbm(p*28.+t*.0031);
        vec3 tone=t<659.?vec3(.104,.045,.14):t<668.?vec3(.985):t<681.?vec3(.027,.071,.168):t<695.?vec3(.989):t<723.?vec3(.04,.185,.04):t<732.?vec3(.99):t<768.?vec3(.26,.045,.049):t<786.?vec3(.99):vec3(.163,.155,.19);
        if(tone.r>.9)return tone*(.956+.12*a);
        return tone*(.19+.7*a+.61*grain)*(.77+.28*v);
    }
    if(t<1117.){
        bool inverse=t<1052.||t>=1058.&&t<1073.||t>=1081.&&t<1086.||t>=1107.;
        col=inverse?vec3(.98,.984,.999):t<1058.?vec3(.15,.012,.044):vec3(.012,.038,.056);
        return col;
    }
    if(t<1408.){
        col=vec3(.017,.026,.077)+vec3(.054,.079,.218)*(.48+p.y);
        if(t>=1154.&&t<1190.){
            vec3 ink=t<1165.?vec3(.48,.381,.069):t<1174.?vec3(.992):vec3(.067,.293,.26);
            col=mix(col,ink,ease(.12,.0,abs(p.x)-.78)*ease(1153.,1156.,t)*ease(1190.,1184.,t));
        }
        if(t>=1227.&&t<1265.){
            float z=1.0-ease(1227.,1230.,t);
            vec3 ink=t<1238.?vec3(.743,.68,.5):t<1245.?vec3(.529,.276,.497):t<1253.?vec3(.232,.367,.548):t<1260.?vec3(.533,.228,.224):vec3(.249,.242,.525);
            col=mix(col,ink,smoothstep(z*1.91-.947,z*1.91-.77,p.x)*ease(1265.,1261.,t));
        }
        if(t>=1290.&&t<1376.){
            vec2 c=vec2(.14,.12)*ease(1338.,1347.,t);
            vec2 q=rot(.207*ease(1338.,1349.,t))*(p-c);
            q.y/=mix(1.,.365,ease(1338.,1348.,t));
            q/=max(.33,1.+.65*q.y*ease(1338.,1351.,t));
            float sc=mix(.26,.114,ease(1302.,1322.,t));
            vec3 palette[4]=vec3[4](vec3(.36,.86,1.),vec3(1.,.34,.578),vec3(1.,.855,.498),vec3(.43,1.,.56));
            for(int j=0;j<4;j++){
                float age=t-1298.-float(j)*8.4;
                float thickness=(.101-.077*ease(6.,15.,age))*(1.+.76*ease(1338.,1355.,t));
                float rr=(sc+.069+.073*float(j))*ease(0.,4.,age);
                rr*=1.+.65*ease(1339.,1358.,t);
                if(age>0.)col=mix(col,palette[j]+.25*vec3(q.y,-q.x,q.x),line(length(q)-rr,thickness*.5)*ease(1376.,1370.,t));
            }
            col+=vec3(.21,.38,1.)*beam(p-vec2(.74,-.028))*ease(1345.,1356.,t);
        }
        if(t>=1370.){
            vec2 q=rot((t-1370.)*.078)*(p-vec2(.12,.061));
            q.x*=.67;
            float a=atan(q.y,q.x);
            float d=length(q);
            float phase=mod(d+(.116*a-(t-1370.)*.082),.116*TAU);
            col+=vec3(.116,.255,1.)*(.3+.3*fbm(p*7.+t*.033)+.69*exp(-sq(phase-.37)*34.))*ease(1369.,1384.,t);
            col+=vec3(.74,.84,1.)*line(phase-.37,.013+.041*ease(1387.,1405.,t));
            col+=vec3(.31,.51,1.)*beam(p-focus.xy)*ease(1370.,1375.,t);
        }
        return col;
    }
    if(t<1552.){
        col=vec3(.018,.011,.064)+vec3(.073,.063,.148)*(.52+p.y);
        return col+vec3(.59,.68,1.)*exp(-sq(r))*ease(1422.,1407.,t);
    }
    if(t<1733.){
        vec2 q=p-vec2(0.,.174);
        float h=ease(1659.,1676.,t);
        col=vec3(.016,.012,.049)+vec3(.091,.086,.207)*(.5+p.y);
        vec2 origin=p-vec2(0.,.04);
        float spokes=atan(origin.y,origin.x);
        float glint=.053*pow(abs(cos(spokes*5.+1.-t*.34)),11.);
        float fan=pow(n(vec2(spokes*61.,t*.005)),6.);
        float pillar=pow(n(vec2(p.x*106.,t*.011)),3.);
        col+=vec3(.59,.57,1.)*(.11+glint+.122*fan+.143*pillar)*exp(-length(origin)*3.);
        if(t<1668.){
            float rad=length(q*vec2(1.,4.92));
            float growth=ease(1566.,1594.,t);
            float mask=ease(-.85,1.09,growth*1.89-p.x-.8);
            float edge=ease(.13,-.05,p.x+.768-growth*1.673);
            float high=exp(-sq(q.y*8.));
            float ring=line(rad-.666,.0031)+.38*line(rad-.648,.001);
            float horizon=ease(.159,.207,p.y);
            vec2 b=p-vec2(.0,.081);
            float a=atan(b.y,b.x);
            float pos=fract(a*15.8+t*.027+.4*sin(14.*a));
            float rays=pow(.5+.5*cos(77.*a+.26*t),16.)+.46*line(pos-.5,.029);
            float chisel=line(fract(7.*p.x/(abs(p.y)+.003))-.5,.02);
            float gates=1.-ease(1659.,1668.,t);
            float glow=high*edge*(.18+.63*abs(p.x)+.245*pillar);
            float flash=(.28+.185*sin(t*.38))*ease(1581.,1594.,t)*high;
            float path=(rays+.74*chisel+.14+abs(p.x)*.51)*edge*horizon*ease(.049,.141,abs(p.x));
            col+=vec3(.65,.54,1.)*(ring*(.61+.59*mask)+glow+path*1.56+flash)*gates;
            col+=vec3(.49,.44,1.)*glow*glow*.46*gates;
        }
        if(t>=1659.){
            float y=fract(p.y+.5-max(0.,t-1702.)*.078*ease(1702.,1708.,t))-.5;
            float side=abs(p.x);
            float slope=mix(.68,-.41,ease(1668.,1677.,t))+.96*ease(1683.,1690.,t);
            float x=side-.454+y*slope;
            float power=0.;
            for(int i=-2;i<=2;++i){
                float d=x-.039*float(i);
                float w=.0029+.021*ease(-.25,.07,y-.04*float(i))*(1.-.37*abs(float(i)));
                power+=line(d,w)*ease(-.39,-.29,y+.033*float(i));
            }
            float b=ease(1699.,1690.,t);
            float opp=side-.337-.72*(y-.202);
            power+=line(opp,.006)*b*ease(.092,.27,y);
            power+=line(opp+.079,.011)*b*ease(.094,.34,y);
            float crossline=line(y-.192,.023)+.61*line(y-.277,.008)+.92*line(y-.147,.011);
            float cutoff=ease(1662.,1679.,t)*ease(1689.,1683.,t);
            col+=vec3(.794,.823,1.)*(power*1.97+crossline*cutoff*ease(.1,.56,side)*2.3);
            col+=vec3(.44,.49,1.)*(exp(-abs(x)*16.)*ease(-.39,.09,y)+cutoff*exp(-abs(y-.182)*16.))*.74;
            col+=vec3(.27,.38,1.)*pillar*ease(.43,.18,side)*b*.59;
        }
        return col;
    }
    if(t<2265.)return vec3(.038,.041,.084)+dust(p,t)*(.44+.42*cos(t*.076))+.092*(.5-p.y);
    if(t<2449.){
        if(t>=2442.)return meanColor;
        if(t<2298.)return vec3(.059,.04,.065);
        if(t<2320.)return mix(vec3(.88,.86,.89),vec3(.104,.069,.176),ease(2312.,2320.,t));
        return t<2369.?vec3(.104,.069,.176):t<2436.?vec3(.983,.971,.989):vec3(.014);
    }
    if(t<2594.)return vec3(.012,.017,.048)+vec3(.02,.025,.073)*v*v;
    if(t>=2945.&&t<2951.)return vec3(.146,.074,.018)+vec3(1.,.597,.332)*beam(p)*4.;
    if(t<2947.){
        if(t<2603.||t>=2612.&&t<2621.||t>=2838.&&t<2847.||t>=2875.&&t<2884.||t>=2892.&&t<2901.||t>=2910.&&t<2919.)return vec3(.98,.99,1.);
        return vec3(.014,.011,.038)+vec3(.073,.055,.157)*v*(p.y+.47);
    }
    if(t<3054.){
        float a=atan(p.y,p.x);
        return mix(vec3(1.,.638,.64),vec3(1.,.947,.695),smoothstep(-.07,.07,sin(a*15.+t*.124)));
    }
    if(t<3629.)return orrery(p);
    float hot=ease(3786.,3838.,t);
    if(t<3926.){
        vec2 u=vec2(p.x*24.,p.y*.8+t*.01);
        float fog=fbm(p*4.+t*.013);
        float pillars=.36*n(u*.5)+.29*n(u)+.26*n(u*3.)+.13*n(u*8.);
        float sun=exp(-abs(p.x)*2.78);
        vec3 tint=mix(vec3(1.,.682,.56),vec3(.47,.6,1.),ease(3838.,3915.,t));
        vec3 dark=vec3(.144,.107,.181)*(.32+fog);
        col=dark+vec3(.49,.28,.228)*pow(1.38*fog,2.)*v;
        col+=tint*sq(pillars)*sun*(1.65-1.44*p.y);
        float y=mix(.312,.061,ease(3834.,3910.,F));
        col+=tint*beam(p-vec2(0.,y))*(1.22+.158*sin(F*.31))*hot;
        return col;
    }
    return vec3(.017,.068,.163)+vec3(.023,.145,.43)*v+vec3(.18,.52,1.)*beam(p-vec2(0.,.056))*(.95+2.5*ease(3954.,3926.,F)+ease(3986.,4021.,F)*3.);
}
void main(){
    vec2 p=(uv-.5)*vec2(16./9.,1.);
    vec3 c=world(p);
    float vign=1.-smoothstep(.38,1.068,length(p*vec2(1.,.975)));
    float amt=F>=2947.&&F<3629.?.14:mix(.77,.12,ease(.46,.76,baseColor.r));
    result=vec4(c*(1.-amt+amt*vign),1.);
}
