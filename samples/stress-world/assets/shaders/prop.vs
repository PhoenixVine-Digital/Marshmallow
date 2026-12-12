// Instanced trees, rocks and grass: the instance matrix places each one; the wind bends what is tall and free.
layout (location = 0) in vec3 aPos;
layout (location = 1) in vec3 aNormal;
layout (location = 2) in vec2 aUV;      // x: what it is made of (0 bark, 1 leaves, 2 grass, 3 rock), y: 0 at the root to 1 at the tip
layout (location = 4) in mat4 aInst;
uniform mat4 uViewProj;
uniform float uTime;
uniform float uWind;                     // how much this kind sways
out vec3 vWorld;
out vec3 vNormal;
out vec2 vUV;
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
    if (aUV.x > 0.5 && aUV.x < 1.5) { w.xyz += sin(vec3(uTime * 3.1 + w.y, uTime * 2.3 + w.x, uTime * 2.9 + w.z) * 1.3) * 0.02 * uWind; }
    vWorld = w.xyz;
    vNormal = normalize(mat3(aInst) * aNormal);
    vUV = aUV;
    gl_Position = uViewProj * w;
}
