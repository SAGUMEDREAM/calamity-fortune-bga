#version 430
in vec2 local,screenP;
uniform sampler2D panel;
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
vec2 unwind(vec2 p,float a){
    return mat2(cos(a),-sin(a),sin(a),cos(a))*p;
}
float faceMask(vec2 p,float scale,float w){
    // The tick and arc are separate paths, with round caps in the dial plane.
    vec2 z=abs(p)/scale;
    z=vec2(max(z.x,z.y),min(z.x,z.y));
    float tick=length(vec2(max(0.,abs(z.x-1.067)-.135),z.y))-.068;
    vec2 d=abs(unwind(p,.00733))/scale;
    d=vec2(max(d.x,d.y),min(d.x,d.y));
    vec2 cap=vec2(.9245,.3812);
    float arc=(d.y*cap.x<d.x*cap.y?length(d-cap):abs(length(d)-1.))-.056;
    return 1.-smoothstep(-w,w,min(arc,tick));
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
    else if(k==6){
        if(u!=0.){
            if(u*dot(screenP,vec2(-sin(v),cos(v)))<-.016)discard;
            q.y*=u;
        }
        a=texture(atlas,R.xy+R.zw*(q*.5+.5)).r;
    }
    else if(k==17){
        col=texture(panel,.5+q*vec2(.28125,.5)).rgb;
    }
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
    else if(k==21){
        vec2 b=abs(q);
        float edge=max(b.y,dot(b,vec2(.8660254,.5)))-.855;
        float d=dot(q,vec2(cos(v),sin(v)));
        float hatch=(abs(fract(d/R.y+.5)-.5)-.5*u)*R.y;
        a=aa(edge)*max(aa(-edge-R.x),u>.001?aa(hatch):0.);
    }else if(k==22){
        float h=atan(q.y,q.x);
        float brk=smoothstep(-.08,.08,cos(h*6.+u));
        a=aa(r-.943-.019*brk);
        col=mix(vec3(.999,.926,.559),col,aa(.899-.033*brk-r));
    }
    else if(k==20){
        vec2 pt=local*1.09;
        a=0.;
        for(int i=-1;i<=1;i+=2){
            vec2 b=pt/(1.+float(i)*u);
            if(max(abs(b.x),abs(b.y))<=1.)
                a+=.5*texture(atlas,R.xy+R.zw*(.5*b+.5)).r;
        }
    }
    else if(k==18){
        vec2 pos=q*1.42;
        float w=max(.0001,.71*length(fwidth(pos)));
        a=0.;
        int count=v>.006?13:1;
        for(int i=0;i<count;i++){
            float t=(float(i)+.5)/float(count)-.5;
            vec2 pt=unwind(pos,u+v*t);
            if(R.x>.0001){
                a+=.52*faceMask(pt,1.-R.x,w)+.48*faceMask(pt,1.+R.x,w);
            }else a+=faceMask(pt,1.,w);
        }
        a/=float(count);
    }else if(k==19){
        vec2 pos=q*1.76;
        float width=max(.001,.63*length(fwidth(pos)));
        int count=v>.001||R.x>0.?17:1;
        a=0.;
        for(int i=0;i<count;i++){
            float t=(float(i)+.5)/float(count)-.5;
            vec2 b=unwind(pos-vec2(R.x*t*11.5,0.),u+t*v);
            b.x=abs(b.x);
            float d=min(max(b.x-.182,abs(b.y)-.969),
                        max(max(abs(b.y+.775-b.x)-.23,b.x-.85),-.97-b.y));
            a+=1.-smoothstep(-width,width,d);
        }
        a/=float(count);
        a*=mix(.88,.19,smoothstep(.46,.84,abs(screenP.x)));
    }
    else if(k==15){
        float d=abs(r-.907)-.036;
        float h=abs(mod(atan(q.y,q.x)+.785398,1.570796)-.785398);
        a=max(aa(d)*smoothstep(.31,.35,h),aa(bar(vec2(max(abs(q.x),abs(q.y)),min(abs(q.x),abs(q.y))),vec2(.789,0.),vec2(.967,0.))-.043));
    }
    outputColor=vec4(col*a*C.a,a*C.a);
}
