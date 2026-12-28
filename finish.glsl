vec3 get(vec2 p,float bias){return textureLod(frameMap,p,max(0.,bias)).rgb;}
void main(){
    float h=log2(size.y/1080.);
    float t=F;
    vec3 v=get(uv,0.);
    vec3 avg=get(vec2(.5),15.);
    vec3 soft=get(uv,1.64+h),blur=get(uv,3.35+h),glow=get(uv,5.25+h);
    bool magic=t>=3054.&&t<3629.;
    bool cut=t>=291.&&t<357.||t>=649.&&t<800.||t>=1045.&&t<1117.||t>=2298.&&t<2449.||t>=2594.&&t<2948.;
    float amount=magic?.322:cut?.19:t>=135.&&t<291.?.28:1.;
    if(t>=1730.&&t<2262.)amount=1.13;
    if(t>=1117.&&t<1348.)amount=mix(.126,.52,ease(1340.,1348.,t));
    if(t>=1348.&&t<1378.)amount=mix(.52,1.,ease(1371.,1378.,t));
    if(t>=3629.&&t<3926.)amount=.334;
    if(t>=359.&&t<649.)amount=1.28;
    if(t>=2947.&&t<3054.)amount=.036;
    vec3 mist=soft*.115+blur*.157+glow*.212;
    vec3 c=v*(1.-.043*bloom*amount)+mist*bloom*amount;
    vec2 dir=vec2(0.);
    if(t>=37.&&t<73.)dir.y=.038*(.77+.23*sin(t*1.3));
    if(t>=331.&&t<344.)dir=(uv-.5)*.337*ease(331.,335.,t)*ease(337.,335.,t);
    if(t>=712.&&t<723.)dir.y=.068;
    if(t>=1150.&&t<1156.)dir.x=.063*ease(1150.,1152.,t)*ease(1155.5,1152.,t);
    if(t>=1186.&&t<1196.)dir.x=.123*ease(1187.,1190.,t)*ease(1192.,1189.9,t)+.017*ease(1190.,1192.,t)*ease(1195.,1192.,t);
    if(t>=1224.&&t<1234.)dir.x=.086*ease(1224.,1227.7,t)*ease(1230.,1227.6,t)+.017*ease(1228.,1229.,t)*ease(1234.,1229.,t);
    if(t>=1236.&&t<1239.)dir.x=.049*ease(1238.7,1236.,t)*smoothstep(.05,.91,uv.x);
    if(t>=1260.&&t<1265.)dir.x=.114*ease(1260.72,1262.,t)*ease(1263.25,1262.,t)+.024*ease(1262.,1263.,t)*ease(1265.,1263.,t);
    if(t>790.&&t<836.)dir.x=.147*ease(790.,816.,t)*ease(836.,816.,t);
    if(t>1702.&&t<1737.)dir.y=.218*ease(1702.,1727.,t)*ease(1737.,1729.,t);
    if(t>=2307.&&t<2320.)dir.x=.132*ease(2307.,2322.,t);
    if(t>=2635.&&t<2661.)dir.y=.117*ease(2635.,2645.,t)*ease(2661.,2652.,t);
    if(t>=3308.&&t<3348.)dir.y=.197*ease(3306.,3317.,t)*ease(3353.,3341.,t);
    if(t>=3593.&&t<3629.)dir.y=.169*ease(3593.,3607.,t)*ease(3630.,3620.,t);
    if(t>=80.&&t<291.){
        float spin=0.;
        if(t>=229.&&t<=235.)spin=ease(229.,232.,t)*ease(235.,232.,t);
        if(t>=247.&&t<=254.)spin=ease(247.,251.,t)*ease(254.,251.,t);
        if(t>=266.&&t<=272.)spin=ease(266.,269.,t)*ease(272.,269.,t);
        dir=spin*vec2(uv.y-.5,-(uv.x-.5)*3.16)*.12;
    }
    if(t>=2263.&&t<2272.)dir.y=.092*ease(2263.,2266.,t)*ease(2272.,2266.,t);
    if(t>=3047.&&t<3067.)dir.x=.226*ease(3048.,3054.,t)*ease(3066.,3059.,t);
    if(t>=2320.&&t<2442.){
        // Geometric occlusion and motion exposure are already resolved per layer.
        c=mix(c,soft*1.021,.21);
    }
    if(t>=2957.&&t<2979.){
        float omega=ease(2972.,2976.,t)*ease(2981.,2977.,t)+.44*ease(2996.,3001.,t)*ease(3006.,3001.,t);
        dir=vec2(uv.y-.5,-(uv.x-.5)*3.16)*.288*omega;
    }
    if(dot(dir,dir)>0.){
        vec3 accum=vec3(0.);
        for(int i=-8;i<=8;i++)accum+=get(uv+dir*(float(i)*.125),1.71+h);
        if(t>=1117.&&t<1266.)c=mix(c,accum*(1.+bloom*amount*.21)/17.,ease(.0,.014,length(dir))*.946);
        else c=mix(c,accum*(1.+bloom*amount*.39)/17.,ease(.0,.12,length(dir))*.89);
    }
    if(t>=333.&&t<342.)c=mix(c,blur*1.1,.63*ease(333.,335.,t)*ease(342.,337.,t));
    if(t>=2612.&&t<2621.)c=mix(c,blur*1.17,.36);
    if(t>=1552.&&t<1670.){
        vec2 pos=(uv-.5)*vec2(1.77778,1.);
        float falloff=ease(.15,.83,abs(pos.x));
        float groundMask=ease(.108,.227,pos.y);
        float light=ease(.239,.449,meanColor.g);
        vec3 stretch=vec3(0.);
        for(int i=-5;i<=5;i++){
            float weight=float(i)*.2;
            vec2 d=vec2((.008+.048*falloff)*weight,weight*pos.y*.007);
            stretch+=get(uv+d,2.55+h);
        }
        float fade=ease(1575.,1562.,t);
        float coverage=ease(1581.,1603.,t);
        float mask=mix(1.,coverage,ease(-.14,.14,pos.x));
        float blurAmt=groundMask*falloff*(.844+.091*fade)*mask;
        c=mix(c,(soft*.721+blur*.435+glow*.254),.17+.27*groundMask);
        c=mix(c,stretch*(1.274+.321*light)/11.,blurAmt);
        c*=1.+.257*ease(.225,.454,pos.y)*mask;
        c+=vec3(.123,.13,.161)*fade;
        c+=vec3(.084,.067,.18)*glow*light;
    }
    if(t>=1712.&&t<1737.){
        // Integrate over the repeating curtain. Near half a cycle per frame a
        // short shutter strobes, so progressively cover the complete period.
        vec3 trail=vec3(0.);
        float smear=ease(1712.,1725.,t)*ease(1737.,1731.,t);
        float span=mix(.18,1.,ease(1716.,1725.,t));
        for(int j=-15;j<=15;j++)trail+=get(vec2(uv.x,fract(uv.y+span*float(j)/31.)),3.88+h);
        vec3 shutter=trail/31.;
        float band=1.+.194*sin(6.283*(uv.y-.038*(t-1712.)));
        c=mix(c,shutter*band*(1.+bloom*amount*.19),smear);
    }
    if(t>=1371.&&t<1378.){
        float flare=exp(-sq((t-1374.)*1.37));
        c+=vec3(.48,.437,.643)*flare*exp(-sq((uv.y-.837)*9.));
    }
    if(t>=1372.&&t<1408.){
        float soften=ease(1372.,1379.,t)*ease(1386.,1381.,t)+ease(1387.,1396.,t);
        vec3 fog=get(uv,5.26+h);
        c=mix(c,(blur*.544+fog*.74)*1.176,.44+.55*soften);
        c=mix(c,vec3(.26,.511,1.)*fog*1.73,.423*ease(1377.,1385.,t));
        c=mix(c,glow*1.48,ease(1388.,1396.,t)*.628);
    }
    if(t>=1299.&&t<1347.){
        float pulse=1.-smoothstep(.0,2.3,abs(mod(t-1299.97+4.5,9.)-4.5));
        float turn=ease(1339.,1342.,t)*ease(1345.,1342.,t);
        c=mix(c,blur*1.125,min(1.,pulse*.652*ease(1337.,1330.,t)+turn*.84));
    }
    if(t>=1171.&&t<1175.)c=mix(c,glow*1.04,.64*ease(1172.,1173.,t)*ease(1174.,1173.,t));
    if(t>=3310.&&t<3345.)c=mix(c,get(uv,4.1+h)*1.2,ease(3310.,3314.,t)*ease(3345.,3335.,t)*.94);
    if(t>=3596.&&t<3629.)c=mix(c,get(uv,3.86+h)*1.2,ease(3596.,3606.,t)*ease(3629.,3620.,t)*.61);
    if(t>=3629.&&t<3697.)c=mix(c,get(uv,5.89+h)*1.19,ease(3697.,3659.,t));
    if(t>=1733.&&t<2261.){
        vec2 d=(uv-.5)*.005;
        c.rb+=.24*(vec2(get(uv+d,1.+h).r,get(uv-d,1.+h).b)-v.rb);
        float blow=.18*ease(.31,.73,meanColor.g);
        c+=blow*vec3(.74,.43,.72)*exp(-sq(length((uv-.5)*vec2(1.78,1.)-focus.xy)*2.8));
    }
    if(magic)c=mix(c,(blur*.559+soft*.441)*(1.+amount*bloom*.438),.476+.37*smoothstep(.185,.61,length(uv-.5)));
    if(t>=1733.&&t<2268.){
        float flash=ease(.25,.5,meanColor.g);
        vec2 g=(uv-.5)*vec2(1.78,1.)-focus.xy;
        vec3 streak=vec3(0.);
        for(int j=0;j<6;j++){
            streak+=get(uv-g*vec2(.5625,1.)*float(j)*(.008+.012*flash),1.1+h);
        }
        c+=vec3(.99,.48,.42)*streak*.047;
        c=mix(c,1.22*streak/6.,.14+.43*flash);
        c=mix(c,soft*.759+blur*.683,.31+.33*flash);
        c+=vec3(.61,.365,.283)*max(glow-vec3(.25),vec3(0));
    }
    if(t>=1181.&&t<1185.){
        float kick=ease(1181.,1182.,t)*ease(1184.5,1182.,t);
        c=mix(c,get(uv,5.6+h)*.78,.95*kick*ease(.42,.19,length((uv-.5)*vec2(1.778,1.))));
    }
    vec3 level=avg*(1.+amount*bloom*.438);
    float base=magic?.92:cut?.83:.92;
    if(t>=1187.&&t<1190.5)c=mix(c,soft,.6*ease(1187.,1188.,t)*ease(1190.,1188.,t));
    vec3 ungraded=c;
    if(t>=2320.&&t<2442.)base=.27;
    if(t>=3629.&&t<3918.)base=.91;
    if(t>=1733.&&t<2265.)base=.39;
    vec3 k=clamp((meanColor+.013)/(level+.013),.33,2.16);
    c*=mix(vec3(1.),k,base);
    c+=max(vec3(0),meanColor-level*k)*.92;
    c=mix(c,vec3(1),ease(.61,.99,meanColor.g)*ease(.91,.76,baseColor.g)*.5);
    if(t>=70.&&t<80.||t>=1041.&&t<1047.||t>=1401.&&t<1415.||t>=1552.&&t<1566.||t>=1659.&&t<1662.||t>=2445.&&t<2449.||t>=2945.&&t<2957.||t>=3910.&&t<3930.||t>=4011.&&t<4034.){
        float a=ease(.45,.985,meanColor.g);
        c=mix(c,vec3(.99,.995,1.),a);
    }
    if((t>=137.&&t<148.)||(t>=1174.&&t<1191.)||(t>=3697.&&t<3910.))c=max(c,vec3(.97)*ease(.84,1.,min(v.r,min(v.g,v.b))));
    if(t>=3985.&&t<4025.)c+=vec3(.531,.782,1.)*exp(-sq(3.18*(uv.x-.5))-sq(4.5*(uv.y-.56)))*ease(3985.,4018.,t);
    if(t>=3910.&&t<3926.)c+=vec3(.392,.683,1.)*exp(-sq(2.8*(uv.x-.5))-sq(4.*(uv.y-.5)))*ease(3910.,3921.,t)*1.262;
    if(t>=1562.&&t<1659.){
        vec2 st=(uv-.5)*vec2(1.77778,1.)-vec2(0.,.082);
        c=max(c,vec3(.984,.985,1.)*ease(1.16,1.386,min(v.r,v.g))*ease(.18,.135,length(st)));
    }
    if(t>=1659.&&t<1733.)c=max(c,vec3(.956,.967,1.)*ease(.932,1.011,min(v.r,v.g))*ease(1715.,1703.,t));
    if(t>=4034.||t>=2445.&&t<2449.)c=meanColor;
    if(t>=1117.&&t<1348.)c=mix(ungraded,c,ease(1340.,1348.,t));
    if(t>=2978.&&t<3054.)c=mix(ungraded,c,.083);
    if(t>=2665.&&t<2775.){
        float ramp=min(min(abs(t-2696.),abs(t-2726.)),min(abs(t-2748.),abs(t-2768.)));
        c=mix(ungraded,c,.30);
        c=mix(c,blur*.79,.72*ease(2.5,0.,ramp));
    }
    if(t>=2990.&&t<3050.){
        float dt=min(min(abs(t-2999.),abs(t-3008.)),min(abs(t-3017.),min(abs(t-3027.),abs(t-3036.))));
        c=mix(c,blur*.982,ease(2.,0.,dt)*.71);
    }
    if(t>=1733.&&t<2261.) {
        float ink=smoothstep(.084,.5,max(v.r,v.b));
        c=mix(c,soft*.94+blur*.54,.65*ink);
        c+=vec3(.29,.23,.34)*blur*ink;
        c=mix(c,blur*1.44+soft*.34,.51*ink);
        c+=glow*vec3(.15,.097,.20)*ink;
        c=mix(c,get(uv,2.83+h)*1.65,.23*ink);
        c=mix(c,blur*1.24, .54*ease(.135,.37,meanColor.g));
        c=mix(c, c*clamp(meanColor/max(vec3(.02),level*1.24),.61,1.14), .51*ease(.10,.25,meanColor.g));
        c*=mix(vec3(.86,.91,.994),vec3(1.),ink);
    }
    if(magic){
        float middle=ease(3114.,3144.,t)*ease(3182.,3166.,t);
        c=mix(c,ungraded,.41*middle);
        c=mix(c,v,.17*middle);
        float hot=smoothstep(.48,.985,min(c.r,c.g));
        c=mix(c,min(c,vec3(.971,.897,.769)),hot*middle*.93);
        c=mix(c,soft*vec3(.985,.981,1.),.39*middle);
        c=mix(c,blur,.22*middle);
        c+=middle*vec3(.008,.023,.024)*smoothstep(.52,.91,uv.y);
    }
    if(t>=2978.&&t<3052.){
        float pulse=min(min(abs(t-2998.),abs(t-3007.)),min(abs(t-3016.),min(abs(t-3026.),abs(t-3035.))));
        c=mix(c,blur*1.028,.27*ease(1.35,0.,pulse));
    }
    float grain=texelFetch(noiseMap,(ivec2(gl_FragCoord.xy)+int(t*2.)*13)&511,0).r;
    c+=vec3((grain-.5)*(magic?.022:.005));
    if(t<37.||t>=4049.)c=vec3(0);
    result=vec4(clamp(c*grade,0.,1.),1.);
}
