#version 430
in vec4 frame;
in vec4 spec;
in vec4 tint;
in vec4 rect;
out vec2 local,screenP;
flat out vec4 S,C,R;
flat out vec2 dim;
void main(){
    vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;
    float a=spec.x;
    vec2 p=frame.xy+mat2(cos(a),sin(a),-sin(a),cos(a))*(frame.zw*q);
    gl_Position=vec4(p*vec2(1.125,2.),0.,1.);
    screenP=p;local=q;S=spec;C=tint;R=rect;dim=frame.zw;
}
