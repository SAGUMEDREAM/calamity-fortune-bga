// Separate temporal samples keep moving edges, exposed cards, and their symbols together.
uniform vec4 deckData[182];
float cardMask(float d,float w){return 1.-smoothstep(-w,w,d);}
float deckFace(vec2 q,float scale,float aa){
    if (length(q)>scale+aa)return 0.;
    vec2 b=q/scale;
    b.x=abs(b.x);
    float eyes=length(b-vec2(.408,.038))-.151;
    vec2 t=b-vec2(.095,-.135),edge=vec2(.432,-.417);
    float brow=length(t-edge*clamp(dot(t,edge)/dot(edge,edge),0.,1.))-.009;
    float mouth=abs(max(.345-b.y,abs(b.x)*1.94+b.y-.623))-.021;
    vec2 blush=b-vec2(.451,.343);
    float d=max(abs(blush.y)-.048,abs(abs(blush.x+.69*blush.y)-.039)-.012);
    float ink=cardMask(min(min(eyes,brow),min(mouth,d)),aa/scale);
    return (1.-ink*.648)*cardMask(length(q)-scale,aa);
}
vec3 cardDeck(vec2 p,vec3 background){
    vec3 sum=vec3(0.);
    bool black=F>=2369.;
    bool invert=F>=2436.;
    vec2 screen=rot(-control.y)*p*1080.;
    for(int j=0;j<13;++j){
        int k=j*14;
        vec4 pose=deckData[k];
        vec2 b=vec2(dot(screen,pose.xy),dot(screen,vec2(-pose.y,pose.x)));
        float side=pose.z*control.x;
        float aa=max(.0026,1080./(side*size.y)*.831);
        vec3 col=background;
        for(int i=1;i<int(pose.w);i++){
            vec4 s=deckData[k+i];
            vec2 xy=(b-s.xy)/side;
            float r=max(abs(xy.x),abs(xy.y));
            if(s.w<=0.||r>1.+aa)continue;
            float edge=cardMask(abs(r-.884)-.031,aa*1.28);
            float lum=mix(.014,.646,edge);
            if(s.z==3.)lum+=deckFace(xy,s.w,aa);
            else if(s.z>1.){
                vec2 q=s.z==5.?xy:s.z==2.?vec2(xy.y,-xy.x):vec2(-xy.y,xy.x);
                float d=max(q.y-.311,.8660254*abs(q.x)-q.y*.5-.294);
                lum+=.398*cardMask(d,aa+(.017+.013*ease(2386.,2407.,F)));
            }
            vec3 fill=vec3(lum);
            if(!black||invert)fill=vec3(1.-lum);
            if(!black)fill=mix(fill,vec3(.121,.092,.172),.36*edge);
            col=mix(background,fill,cardMask(r-1.,aa));
            break;
        }
        sum+=col;
    }
    return sum/13.;
}
