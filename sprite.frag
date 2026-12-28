#version 430
in vec2 local;
flat in vec4 S,C,R;
flat in vec2 dim;
uniform sampler2D atlas;
out vec4 outputColor;
const float pi=3.14159265;
float sq(float p){return p*p;}
float aa(float d){float w=max(.0001,fwidth(d)*.78);return 1.-smoothstep(-w,w,d);}
float bar(vec2 p,vec2 a,vec2 b){return length(p-a-(b-a)*clamp(dot(p-a,b-a)/dot(b-a,b-a),0.,1.));}
float star(vec2 p){
    const vec2 A=vec2(.809016994,-.587785252), B=vec2(-.809016994,-.587785252);
    p.x=abs(p.x);p.y=-p.y;
    p-=2.*max(dot(A,p),0.)*A;
    p-=2.*max(dot(B,p),0.)*B;
    p.x=abs(p.x);p.y-=.971;
    vec2 edge=.54*vec2(.587785252,.809016994)-vec2(0.,.971);
    vec2 q=p-edge*clamp(dot(p,edge)/dot(edge,edge),0.,1.);
    return length(q)*sign(p.y*edge.x-p.x*edge.y);
}
void main(){
    int k=int(S.y+.5);
    vec2 q=local,p=q*dim;
    float r=length(q);
    vec3 col=C.rgb;
    float u=S.z,v=S.w;
    float a=1.;
    if(k==1)a=aa(r-.985);
    else if(k==2)a=aa(star(q));
    else if(k==3){
        float t=clamp((p.x+u)/max(.00001,2.*u),0.,1.);
        float d=length(vec2(max(0.,abs(p.x)-u),p.y));
        a=aa(d-mix(v,R.x,t));
    }
    else if(k==4){
        float d=max(abs(q.x),dot(abs(q),vec2(.5,.8660254)));
        a=aa(d-.84);
        if(u>0.)a*=1.-aa(d-.84+u);
        if(v>.0)a*=1.-smoothstep(.18,.28,abs(fract((q.x+q.y)*v)-.5));
    }
    else if(k==5)a=aa(abs(r-(.99-u*.5))-u*.5);
    else if(k==6)a=texture(atlas,R.xy+R.zw*(q*.5+.5)).r;
    else if(k==7){
        a=exp(-r*r*5.2);
        outputColor=vec4(a*col*C.a,0.);return;
    }else if(k==8)a=aa(min(abs(q.x),abs(q.y))-u);
    else if(k==9){
        a=aa(r-.983);
        vec2 b=vec2(abs(q.x),q.y);
        float eyes=length(b-vec2(.416,.06))-.154;
        float brow=bar(b,vec2(.118,-.096),vec2(.574,-.548))-.009;
        float chin=abs(max(.33-q.y,dot(vec2(abs(q.x),q.y-.34),vec2(.896,.444))-.135))-.014;
        float mouth=abs(max(.34-q.y,abs(q.x)*1.93+q.y-.612))-.021;
        vec2 blush=b-vec2(.46,.342);
        float mark=min(bar(blush,vec2(-.02,-.035),vec2(-.084,.033)),bar(blush,vec2(.038,-.035),vec2(-.026,.033)))-.01;
        col=mix(C.rgb,vec3(.165,.147,.212),aa(min(min(eyes,brow),min(mouth,mark)))*.86);
    }else if(k==10){
        vec2 b=vec2(abs(q.x),q.y);
        a=aa(min(max(b.x-.136,abs(b.y-.01)-.895),max(abs(b.y+.78-b.x)-.192,b.x-.78)));
    }else if(k==11){
        float d=max(abs(q.x),abs(q.y));
        a=aa(d-.975);
        col=mix(col,vec3(v),aa(abs(d-.865)-.036));
        if(u>0.){
            float dd=max(-q.y-.36,abs(q.x)*1.73+q.y-.50);
            col=mix(col,vec3(v),aa(dd)*.57);
        }
    }else if(k==16){
        float dd=max(-q.y-.36,abs(q.x)*1.73+q.y-.50);
        a=aa(dd)*.57;
        col=vec3(v);
    }else if(k==12){
        float w=exp(-abs(q.y)*39.-abs(q.x)*2.5)+.57*exp(-r*r*15.)+.6*exp(-r*5.);
        outputColor=vec4(col*w*C.a,0.);return;
    }else if(k==13){a=.72*aa(r-.87)+.28*exp(-r*r*3.);}
    else if(k==14){a=aa(max(abs(q.x),abs(q.y))-.988);}
    else if(k==15){
        float d=abs(r-.947)-.041;
        float h=abs(mod(atan(q.y,q.x)+.785398,1.570796)-.785398);
        a=max(aa(d)*smoothstep(.31,.35,h),aa(bar(vec2(max(abs(q.x),abs(q.y)),min(abs(q.x),abs(q.y))),vec2(.735,0.),vec2(.986,0.))-.035));
    }
    outputColor=vec4(col*a*C.a,a*C.a);
}
