layout (location = 0) in vec3 aPos;
layout (location = 2) in vec2 aUV;
layout (location = 4) in mat4 aInst;
uniform mat4 uViewProj;
uniform float uTime;
uniform float uWind;
out vec3 vWorld;
void main() {
    vec4 w = aInst * vec4(aPos, 1.0);
    vec3 base = vec3(aInst[3][0], aInst[3][1], aInst[3][2]);
    float sway = uWind * aUV.y * aUV.y;
    float phase = base.x * 0.35 + base.z * 0.27;
    // a wave of wind rolls across the land, with small gusts on top
    float roll = sin(dot(base.xz, vec2(0.08, 0.05)) * 3.0 - uTime * 1.3);
    float gust = roll * 0.65 + sin(uTime * 2.7 + phase * 1.7) * 0.35;
    w.x += gust * sway * 0.12;
    w.z += cos(uTime * 1.1 + phase) * sway * 0.08;
    vWorld = w.xyz;
    gl_Position = uViewProj * w;
}
