uniform vec4 rims[8];
uniform float bank;
float insideBand(vec2 p,int i){
    vec4 row=rims[i];
    if(row.z<.001)return 0.;
    vec2 q=rot(-bank)*(p-row.xy)/(row.zw*control.x);
    return 1.-smoothstep(.997-fwidth(length(q))*.44,1.+fwidth(length(q))*.43,length(q));
}
vec3 haloPlane(vec2 p,vec3 col){
    float f=F;
    float tilt=ease(1338.,1352.,f);
    vec3 colors[4]=vec3[4](vec3(.289,.835,.89),vec3(.951,.597,.233),vec3(1.,.925,.365),vec3(.928,1.,.18));
    vec3 colors2[4]=vec3[4](vec3(.624,.648,.913),vec3(.939,.236,.587),vec3(1.,.731,.733),vec3(.192,.954,.371));
    float dir=dot(normalize(p+vec2(0.001)),vec2(-.411,.912));
    for(int i=0;i<4;++i){
        float edge=clamp(insideBand(p,i*2+1)-insideBand(p,i*2),0.,1.);
        vec2 v=normalize((p-rims[2*i+1].xy)/max(vec2(.01),rims[2*i+1].zw));
        float phase=i==3?dot(v,vec2(.79,.62)):dir;
        vec3 ink=mix(colors[i],colors2[i],.5+.49*phase);
        if(i==3)ink=mix(ink,vec3(.376,.79,.829),ease(-.6,.7,v.y)*(.62+.32*tilt));
        col=mix(col,ink,edge*ease(1383.,1376.,f));
    }
    return col;
}
uniform vec4 ground;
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
        col+=vec3(.357,.663,.759)*exp(-sq(2.79*p.x))*ease(85.,79.,t);
        return col;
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
        if(tone.r>.9)return tone*(.956+.12*a)*(1.-.18*ease(.56,1.,r)+.071*(grain-.5));
        return tone*(.19+.7*a+.61*grain)*(.77+.28*v);
    }
    if(t<1117.){
        bool inverse=t<1052.||t>=1058.&&t<1073.||t>=1081.&&t<1086.||t>=1107.;
        col=inverse?vec3(.98,.984,.999):t<1058.?vec3(.15,.012,.044):vec3(.012,.038,.056);
        return col;
    }
    if(t<1408.){
        float fadeSky=ease(1357.,1380.,t);
        vec3 sky=vec3(.002,.002,.013)+vec3(.059,.074,.248)*(1.-pow(1.-uv.y,1.62));
        sky+=vec3(.031,.029,.037)*ease(1124.,1116.,t);
        col=mix(sky,vec3(.017,.026,.077)+vec3(.054,.079,.218)*(.48+p.y),fadeSky);
        if(t>=1153.&&t<1191.){
            float border=.427+.325*(t-1155.)-.96*max(0.,1155.-t);
            float h=ease(.105,-.095,p.x-min(.883,border))*ease(1188.,1181.,t);
            vec3 ink=vec3(.443,.399,.121)*(.62+v*.38);
            float edge=.012+.248*(t-1164.)-.117*max(0.,t-1165.)-.39*max(0.,1164.-t)-.073*max(0.,t-1166.)+.151*max(0.,t-1168.);
            ink=mix(ink,vec3(.961,.954,.96)*(.75+.25*v),ease(.016+.145*ease(1166.,1164.,t),-.016-.145*ease(1166.,1164.,t),p.y-edge));
            float wipe=ease(-.22,.22,p.x-.48+(t-1173.)*.852);
            ink=mix(ink,vec3(.154,.321,.289)*(.76+.24*v),wipe);
            col=mix(col,ink,h);
        }
        if(t>=1227.5&&t<1263.){
            float left=-.876+1.69*exp(-max(0.,t-1227.5)*.868)+1.53*ease(1261.,1263.,t);
            float sweep=ease(.24,-.18,p.x-.31-(t-1237.)*.38+.95*max(0.,1236.-t));
            vec3 ink=mix(vec3(.706,.665,.529),vec3(.551,.302,.572),sweep);
            if(t>=1246.)ink=t<1250.?vec3(.29,.44,.569):t<1252.?vec3(.313,.545,.303):t<1254.?vec3(.452,.409,.164):t<1256.?vec3(.52,.175,.19):t<1258.?vec3(.101,.346,.319):vec3(.261,.221,.53);
            float weight=ease(-.13,.117,p.x-left)*ease(1262.86,1261.29,t);
            col=mix(col,ink*(.64+.36*v)+vec3(.014,.016,.08)*uv.y,weight);
        }
        if(t>=1299.&&t<1384.)col=haloPlane(p,col);
        if(t>=1344.){
            float start=ease(1344.,1367.,t);
            float d=fbm(rot(.32)*p*6.-t*.037);
            col+=vec3(.114,.205,.608)*start*(.34+.94*sq(d))*ease(-.5,.238,p.y);
            col+=vec3(.31,.434,.923)*beam(p-vec2(.838-.074*start,-.023))*ease(1345.,1358.,t)*ease(1378.,1372.,t);
            col+=vec3(.26,.367,.832)*beam(p-vec2(-.677,.346))*ease(1344.,1357.,t)*ease(1375.,1370.,t);
            col=mix(col,vec3(.058,.138,.514)+vec3(.024,.161,.511)*d,ease(1374.,1384.,t)*.897);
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
        if(t<1670.){
            // Ellipse of the travelling rim, independent of the floor's rectangular keys.
            float before=ease(1574.,1562.,t);
            float right=809.+11.53*(t-1582.)-.023*sq(t-1582.);
            float nearEdge=949.+6.36*(t-1582.)+.165*sq(t-1582.)+15.*before;
            float farEdge=656.+21.*before;
            vec2 st=(p*1080.-vec2(-9.,(nearEdge+farEdge)*.5-540.))/vec2(right,(nearEdge-farEdge)*.5);
            float width=.0028+.013*ease(-.91,1.,st.y)+.006*sq(st.x);
            float dist=length(st)-1.;
            float attenuation=.235*ease(1603.,1573.,t)+.765*ease(1585.,1564.,t);
            float rim=(line(dist,width)+.059*exp(-sq(dist*14.)))*attenuation;
            float gate=ease(1670.,1657.,t);
            vec2 rel=p-vec2(0.,.082);
            float vertical=ease(-.3,.442,p.y);
            float rightLight=ease(1582.,1609.,t);
            float cover=mix(1.,rightLight,ease(-.05,.10,p.x));
            float side=abs(p.x);
            float flash=ease(.246,.471,meanColor.g);
            float broad=exp(-sq((side-.674)*3.87))*ease(-.035,.306,p.y);
            float spill=.14+.686*flash;
            float high=exp(-sq((p.y-.274)*6.4));
            float shade=(.11+.24*flash)*exp(-sq((p.y-.292)*4.43))*(1.2+pillar*.68);
            float white=exp(-sq((side-.676)*4.61)-sq((p.y-.336)*6.74));
            float mesh=atan(abs(p.x),p.y+.054);
            float haze=pow(.5+.5*cos(mesh*93.56),7.)*.036*ease(.03,.31,p.y);
            col=vec3(.007,.007,.035)+vec3(.059,.051,.122)*(.471+p.y);
            col+=vec3(.47,.444,.885)*exp(-sq(rel.y*3.64)-sq(p.x*1.69))*(.158+.04*flash+.127*fan+.035*pillar);
            float streak=(exp(-sq((rel.y-rel.x*.86)*19.))+.75*exp(-sq((rel.y+rel.x*.94)*16.)))*exp(-dot(rel,rel)*6.);
            col+=vec3(.68,.662,1.)*(.193*streak+.011*exp(-abs(rel.y)*108.));
            col+=vec3(.794,.758,1.)*rim*1.415;
            col+=vec3(.717,.61,1.)*cover*gate*(white*.624+shade*.291+broad*(.336+spill)*ease(1565.,1576.,t)+haze+high*.017);
            col+=vec3(.573,.56,1.)*exp(-sq((p.y-.199)*3.5))*cover*(.085+.058*pillar);
            float shine=ease(1576.,1591.,t);
            float bands=exp(-sq((side-.025)*73.))+exp(-sq((side-.089)*51.))*.48;
            col+=vec3(.68,.66,1.)*shine*gate*(bands*.72+.074*pillar)*exp(-sq((p.y-.231)*3.7));
            col+=vec3(.839,.897,1.)*ease(1571.,1555.,t)*(beam(rel)*2.4+.544+.58*exp(-sq((p.y-.368)*3.6)));
            col+=vec3(.828,.754,1.)*exp(-sq((side-.03)*94.))*shine*gate*ease(.11,.185,p.y)*.667;
        }
        if(t>=1659.){
            float y=fract(p.y+.5-focus.x)-.5;
            float side=abs(p.x);
            float pulse=ease(.427,.84,meanColor.g);
            float vertical=ease(-.48,.478,y);
            float x1=side-.555-.128*ease(1667.,1672.,t)+.79*y;
            float x2=side-.532+.138*ease(1675.,1683.,t)-mix(.5,.424,ease(1675.,1683.,t))*y;
            float x3=side-.587-.051*ease(1690.,1695.,t)+.633*y;
            float k=ease(1713.,1728.,t);
            x3+=k*(-.382*y+.026);
            float p1=ease(1679.,1673.,t),p2=ease(1671.,1675.,t)*ease(1691.,1686.,t),p3=ease(1685.,1690.,t);
            float lead=ease(-.394,-.308,y-.244*ease(1667.,1674.,t));
            float tracks=(line(x1+.055,.049)+line(x1-.053,.043)*ease(-.196,-.077,y)+line(x1-.119,.009))*lead*p1;
            tracks+=(line(x2+.039,.036)*ease(-.22,-.081,y)+line(x2-.029,.022)*ease(-.09,.093,y)
                 +line(x2-.068,.007)*ease(-.36,-.096,y)+line(x2+.086,.004)*ease(-.382,-.134,y))*p2;
            float end=ease(-.364,-.225,y);
            tracks+=(line(x3-.066,.0053)*end+line(x3-.033,.0197)*ease(-.265,-.095,y)
                +line(x3+.015,.0126)*ease(-.286,-.156,y)+line(x3+.042,.0049)*end
                +line(x3+.061,.0123)*ease(-.274,-.089,y))*p3;
            float narrow=side-.399-.798*(y-.384);
            tracks+=(line(narrow,.012)+line(narrow+.056,.004))*ease(.078,.251,y)*ease(1700.,1694.,t);
            float open=ease(1668.,1671.,t)*ease(1676.,1672.,t);
            float sweep=y-.162-.294*side;
            tracks+=(line(sweep,.065)+line(sweep+.126,.017)+line(sweep+.192,.006))*open;
            float cut=ease(1676.,1681.,t)*ease(1689.,1684.,t);
            tracks+=cut*(line(y-.334,.048)*ease(.209,.458,side)+line(y-.353,.012)*ease(.078,.111,side)+line(y-.271,.014)*ease(.21,.29,side));
            float back=exp(-sq((y-.367)*3.24));
            float shaft=exp(-sq(side*2.7))*(.125+.106*pillar);
            col+=vec3(1.11,1.14,1.528)*tracks;
            col+=vec3(.42,.42,.893)*(.29*exp(-abs(x3)*15.)*p3+.32*exp(-abs(x2)*18.)*p2+.473*exp(-abs(x1)*11.)*p1);
            col+=vec3(.6,.62,1.)*(shaft+.143*vertical+.219*back)*ease(1699.,1683.,t);
            col+=vec3(.989,.999,1.36)*pulse*(back*(1.+.482*pillar)+.116+.324*vertical);
        }
        return col;
    }
    if(t<2265.)return vec3(.015,.021,.05)+dust(p,t)*(.202+.18*cos(t*.076))+vec3(.082,.087,.134)*(.5-p.y);
    if(t<2449.){
        if(t>=2445.)return meanColor;
        if(t>=2442.)return vec3(1.-smoothstep(.448,.454,abs(dot(p,vec2(-.54,.842)))-.214*(t-2442.)));
        if(t<2298.)return vec3(.059,.04,.065);
        if(t<2320.)return mix(vec3(.88,.86,.89),vec3(.104,.069,.176),ease(2312.,2320.,t));
        // Streaks live behind the deck and inherit its roll and pan.
        vec4 pose=deckData[6*14];
        vec2 local=vec2(dot(p,pose.xy),dot(p,vec2(-pose.y,pose.x)));
        float speed=length(deckData[12*14+4].xy-deckData[4].xy)/1080.;
        if(t<2339.)speed=.39*ease(2339.,2321.,t);
        if(t<2414.)speed+=abs(deckData[12*14].y-deckData[0].y)*.9;
        vec2 b=local*vec2(14.6,23.)-vec2(.21*t+deckData[6*14+4].x*.001,.014*t);
        vec2 cell=floor(b);
        float l=n(cell);
        vec2 d=fract(b)-.5-.5*(vec2(n(cell+7.),n(cell-41.))-.5);
        float w=.012+.022*l;
        float speck=exp(-sq(d.y/(w*1.31))-sq(d.x/(w*.84+speed*2.49)))*l*l;
        vec3 bg=t<2369.?vec3(.088,.059,.139)+.21*speck:t<2436.?vec3(.999,.987,.998)-.224*speck:vec3(.009)+.83*speck;
        return cardDeck(p,bg);
    }
    if(t<2594.)return vec3(.012,.017,.048)+vec3(.02,.025,.073)*v*v;
    if(t>=2936.&&t<2945.){float a=atan(p.y,p.x);return vec3(.097,.065,.114)+vec3(.419,.214,.175)*ease(2936.,2945.,t)*pow(.5+.5*cos(a*9.+r*12.-t*.352),8.);}
    if(t>=2945.&&t<2951.)return vec3(.146,.074,.018)+vec3(1.,.597,.332)*beam(p)*4.;
    if(t<2947.){
        if(t<2603.||t>=2612.&&t<2621.||t>=2838.&&t<2847.||t>=2875.&&t<2884.||t>=2892.&&t<2901.||t>=2910.&&t<2919.)return vec3(.98,.99,1.);
        return vec3(.014,.011,.038)+vec3(.073,.055,.157)*v*(p.y+.47);
    }
    if(t<3054.){
        float a=atan(p.y,p.x);
        return mix(vec3(.993,.666,.669),vec3(1.,.954,.743),smoothstep(-.055,.055,sin(a*15.+.19)));
    }
    if(t<3631.)return orrery(p);
    if(t<3926.){
        vec2 u=vec2(p.x*7.-t*.006,p.y*.632+t*.003);
        float fog=fbm(p*3.7+t*.013);
        float pillars=.52*n(u)+.3*n(u*2.)+.13*n(u*4.)+.05*n(u*9.);
        float sun=exp(-sq((p.x+.103*cos(t*.039))*2.66));
        vec3 tint=mix(vec3(1.,.676,.61),vec3(.451,.586,1.),ease(3834.,3904.,t));
        col=vec3(.084,.069,.102)*(.35+fog)+vec3(.311,.211,.208)*sq(fog)*v;
        col+=tint*sq(pillars+.079)*sun*(.139+1.96*ease(.18,-.388,p.y)*(.566+.434*ease(3643.,3689.,t)));
        float y=.342-.057*cos((t-3825.)*.101)-.306*ease(3866.,3914.,t);
        float late=ease(3864.,3912.,t);
        col+=tint*late*(.17+.374*sun);
        col+=tint*late*(1.22+1.92*ease(3897.,3910.,t))*beam(p-vec2(0.,y));
        col+=tint*.227*ease(3697.,3630.,t);
        col+=tint*beam(p-vec2(0.,y))*(.641+.09*sin(F*.31))*ease(3815.,3826.,t);
        col+=tint*beam(p-vec2(-.018,.099))*ease(3766.,3792.,t)*ease(3811.,3795.,t)*1.47;
        return col;
    }
    float glare=1.3+3.8*ease(3954.,3926.,F)+ease(3960.,4021.,F)*4.5;
    return vec3(.008,.047,.116)+vec3(.023,.145,.43)*v+vec3(.356,.68,1.)*beam(p-vec2(0.,.056))*glare;
}
void main(){
    vec2 p=(uv-.5)*vec2(16./9.,1.);
    vec3 c=world(p);
    float vign=1.-smoothstep(.38,1.068,length(p*vec2(1.,.975)));
    float amt=F>=2436.&&F<2442.?.0:F>=2369.&&F<2436.?.221:F>=2947.&&F<3629.?.14:mix(.77,.12,ease(.46,.76,baseColor.r));
    if(F>=1117.&&F<1378.){
        float panel=ease(1153.,1155.,F)*ease(1191.,1186.,F)+ease(1227.,1229.,F)*ease(1264.,1261.,F);
        float depth=mix(.37,.71,panel);
        vign=mix(1.-smoothstep(.41,1.04,length(p*vec2(1.,1.04))),vign,ease(1357.,1378.,F));
        amt=mix(depth,amt,ease(1357.,1378.,F));
    }
    if(F>=2951.&&F<3054.)amt=.0;
    result=vec4(c*(1.-amt+amt*vign),1.);
}
