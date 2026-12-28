uniform vec4 gridMotion;
vec3 get(vec2 p,float bias){return textureLod(frameMap,p,max(0.,bias)).rgb;}
void main(){
    float h=log2(size.y/1080.);
    float t=F;
    vec3 v=get(uv,0.);
    vec3 avg=get(vec2(.5),15.);
    vec3 soft=get(uv,1.64+h),blur=get(uv,3.35+h),glow=get(uv,5.25+h);
    bool magic=t>=3054.&&t<3629.;
    bool cut=t>=291.&&t<357.||t>=649.&&t<800.||t>=1045.&&t<1117.||t>=2298.&&t<2449.||t>=2594.&&t<2948.;
    float amount=magic?.47:cut?.19:t>=135.&&t<291.?.28:1.;
    if(t>=1730.&&t<2262.)amount=1.43;
    if(t>=1117.&&t<1340.)amount=.34;
    if(t>=2947.&&t<3054.)amount=.24;
    vec3 mist=soft*.115+blur*.157+glow*.212;
    vec3 c=v*(1.-.043*bloom*amount)+mist*bloom*amount;
    vec2 dir=vec2(0.);
    if(t>=37.&&t<73.)dir.y=.038*(.77+.23*sin(t*1.3));
    if(t>790.&&t<836.)dir.x=.147*ease(790.,816.,t)*ease(836.,816.,t);
    if(t>1702.&&t<1737.)dir.y=.129*ease(1702.,1724.,t)*ease(1737.,1725.,t);
    if(t>=2314.&&t<2332.)dir.x=.14*ease(2314.,2322.,t)*ease(2332.,2322.,t);
    if(t>=2635.&&t<2661.)dir.y=.117*ease(2635.,2645.,t)*ease(2661.,2652.,t);
    if(t>=3308.&&t<3348.)dir.y=.124*ease(3308.,3319.,t)*ease(3348.,3335.,t);
    if(t>=3593.&&t<3629.)dir.y=.088*ease(3593.,3607.,t)*ease(3629.,3616.,t);
    if(t>=80.&&t<291.){
        float spin=0.;
        if(t>=229.&&t<=235.)spin=ease(229.,232.,t)*ease(235.,232.,t);
        if(t>=247.&&t<=254.)spin=ease(247.,251.,t)*ease(254.,251.,t);
        if(t>=266.&&t<=272.)spin=ease(266.,269.,t)*ease(272.,269.,t);
        dir=spin*vec2(uv.y-.5,-(uv.x-.5)*3.16)*.12;
    }
    if(t>=2263.&&t<2272.)dir.y=.092*ease(2263.,2266.,t)*ease(2272.,2266.,t);
    if(t>=3047.&&t<3067.)dir.x=.171*ease(3047.,3054.,t)*ease(3067.,3056.,t);
    if(t>=2370.&&t<2442.){
        vec2 ar=vec2(16./9.,1.);
        vec2 p=(uv-.5)*ar;
        vec2 velocity=gridMotion.xy+gridMotion.z*vec2(-p.y,p.x)+gridMotion.w*p;
        vec2 reach=velocity/ar*.35;
        vec3 swept=vec3(.0);
        for(int i=-6;i<=6;++i)swept+=get(clamp(uv+reach*(float(i)/6.),vec2(0),vec2(1)),.64+h);
        c=mix(c,swept*(1.+bloom*amount*.438)/13.,ease(.004,.036,length(velocity))*.82);
    }
    if(dot(dir,dir)>0.){
        vec3 accum=vec3(0.);
        for(int i=-8;i<=8;i++)accum+=get(uv+dir*(float(i)*.125),1.71+h);
        c=mix(c,accum*(1.+bloom*amount*.39)/17.,ease(.0,.12,length(dir))*.89);
    }
    if(t>=3310.&&t<3345.)c=mix(c,get(uv,4.1+h)*1.2,ease(3310.,3314.,t)*ease(3345.,3335.,t)*.94);
    if(t>=3596.&&t<3629.)c=mix(c,get(uv,3.86+h)*1.2,ease(3596.,3606.,t)*ease(3629.,3620.,t)*.61);
    if(t>=3629.&&t<3697.)c=mix(c,get(uv,5.57+h)*1.29,ease(3697.,3645.,t));
    if(t>=1733.&&t<2261.){
        vec2 d=(uv-.5)*.005;
        c.rb+=.24*(vec2(get(uv+d,1.+h).r,get(uv-d,1.+h).b)-v.rb);
        float blow=ease(.31,.73,meanColor.g);
        c+=blow*vec3(.74,.43,.72)*exp(-sq(length((uv-.5)*vec2(1.78,1.)-focus.xy)*2.8));
    }
    if(magic)c=mix(c,(blur*.56+soft*.44)*(1.+amount*bloom*.438),.13+.22*smoothstep(.24,.91,length(uv-.5)));
    vec3 level=avg*(1.+amount*bloom*.438);
    float base=magic?.80:cut?.83:.92;
    if(t>=1733.&&t<2265.)base=.693;
    vec3 k=clamp((meanColor+.013)/(level+.013),.33,2.16);
    c*=mix(vec3(1.),k,base);
    c+=max(vec3(0),meanColor-level*k)*.92;
    c=mix(c,vec3(1),ease(.61,.99,meanColor.g)*ease(.91,.76,baseColor.g)*.5);
    if(t>=70.&&t<84.||t>=1041.&&t<1047.||t>=1401.&&t<1415.||t>=1552.&&t<1566.||t>=1659.&&t<1690.||t>=2442.&&t<2449.||t>=2945.&&t<2957.||t>=3910.&&t<3930.||t>=3990.&&t<4034.){
        float a=ease(.45,.985,meanColor.g);
        c=mix(c,vec3(.99,.995,1.),a);
    }
    if(t>=4034.||t>=2442.&&t<2449.)c=meanColor;
    float grain=texelFetch(noiseMap,(ivec2(gl_FragCoord.xy)+int(t*2.)*13)&511,0).r;
    c+=vec3((grain-.5)*(magic?.022:.005));
    if(t<37.||t>=4049.)c=vec3(0);
    result=vec4(clamp(c*grade,0.,1.),1.);
}
