in vec2 uv;
out vec4 result;
const float PI=3.14159265359,TAU=6.28318530718;
uniform float F,bloom;
uniform vec2 size,control;
uniform vec3 meanColor,baseColor,focus,grade;
uniform sampler2D noiseMap,frameMap;
float sq(float a){return a*a;}
float sat(float a){return clamp(a,0.,1.);}
float ease(float a,float b,float t){float i=sat((t-a)/(b-a));return i*i*(3.-2.*i);}
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
float n(vec2 p){return textureLod(noiseMap,p/512.,0.).r;}
float fbm(vec2 p){
    float s=0.,a=.51;
    for(int j=0;j<6;j++){s+=a*n(p);p=mat2(1.63,1.31,-1.31,1.63)*p+1.64;a*=.49;}
    return s;
}
float line(float d,float w){
    float blur=max(.00036,fwidth(d)*.66);
    return 1.-smoothstep(w-blur,w+blur,abs(d));
}
float gridlines(vec2 p,float w){
    vec2 a=abs(fract(p-.5)-.5);
    vec2 aa=max(vec2(.0007),fwidth(p));
    vec2 s=1.-smoothstep(vec2(w)-.64*aa,vec2(w)+.64*aa,a);
    return max(s.x*(1.-smoothstep(.31,.75,aa.x)),s.y*(1.-smoothstep(.31,.75,aa.y)));
}
float beam(vec2 p){
    float d=length(p);
    float h=exp(-abs(p.y)*232.-abs(p.x)*2.6)+.22*exp(-abs(p.y)*55.-abs(p.x)*2.);
    return .0027/(.0016+d*d)+h*.71+pow(n(vec2(atan(p.y,p.x)*43.,F*.002)),4.)*exp(-d*9.)*.45;
}
