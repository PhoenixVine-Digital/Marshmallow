// Shared by every lit surface in Real mode: noise, soft sun shadows, a lamp that throws shadows all round it, and one way to light a surface.
// (the uniform names are the engine's own: Engine::use_shader fills them in for any shader that declares them)
uniform vec3 uLightDir;      // the way the sun's (or the moon's) light travels
uniform vec3 uLightColor;
uniform vec3 uAmbientSky;
uniform vec3 uAmbientGround;
uniform vec3 uViewPos;
uniform float uTime;
uniform sampler2D uShadowMap;
uniform mat4 uLightVP;
uniform float uShadow;
uniform samplerCube uPointShadow;
uniform vec3 uPSPos;
uniform float uPSFar;
uniform float uPSOn;
uniform int uPSIdx;
uniform int uLightCount;
uniform vec4 uLightPos[8];   // x y z, and how far it reaches
uniform vec3 uLightCol[8];

float hash12(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx) * 0.1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.x + p3.y) * p3.z);
}
float vnoise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash12(i), hash12(i + vec2(1.0, 0.0)), f.x), mix(hash12(i + vec2(0.0, 1.0)), hash12(i + vec2(1.0, 1.0)), f.x), f.y);
}
float fbm(vec2 p) {
    float a = 0.5;
    float s = 0.0;
    for (int i = 0; i < 3; i++) { s += a * vnoise(p); p = p * 2.03 + vec2(17.0, 9.0); a *= 0.5; }
    s *= 1.14;
    return s;
}

// the shadows of clouds drifting over the land
float cloudShade(vec3 wp) {
    float c = fbm(wp.xz * 0.011 + vec2(uTime * 0.9, uTime * 0.35) * 0.05);
    return mix(0.55, 1.0, smoothstep(0.42, 0.62, c));
}

float sunShadow(vec3 wp, vec3 N) {
    if (uShadow <= 0.0) return 1.0;
    vec4 lp = uLightVP * vec4(wp + N * 0.12, 1.0);
    vec3 p = lp.xyz / lp.w * 0.5 + 0.5;
    if (p.z > 1.0 || p.x < 0.0 || p.x > 1.0 || p.y < 0.0 || p.y > 1.0) return 1.0;
    vec2 texel = 1.0 / vec2(textureSize(uShadowMap, 0));
    float s = 0.0;
    for (int x = -1; x <= 1; x++) {
        for (int y = -1; y <= 1; y++) {
            float d = texture(uShadowMap, p.xy + vec2(float(x), float(y)) * texel * 1.6).r;
            s += (p.z - 0.0006 > d) ? 0.0 : 1.0;
        }
    }
    s /= 9.0;
    vec2 e = abs(p.xy - 0.5) * 2.0;
    float edge = smoothstep(0.78, 1.0, max(e.x, e.y));
    return mix(mix(1.0, s, uShadow), 1.0, edge);
}

float lampShadow(vec3 wp, vec3 N) {
    if (uPSOn <= 0.0) return 1.0;
    vec3 dir = wp + N * 0.06 - uPSPos;
    float d = length(dir);
    if (d > uPSFar) return 1.0;
    float stored = texture(uPointShadow, dir).r;
    return (d - (0.1 + d * 0.012) > stored) ? 0.1 : 1.0;
}

// albedo: the colour of the surface; rough: 0 mirror .. 1 chalk; spec: how much it shines; ao: how open to the sky it is
vec3 shade(vec3 albedo, vec3 N, vec3 wp, float rough, float spec, float ao) {
    vec3 V = normalize(uViewPos - wp);
    vec3 L = -normalize(uLightDir);
    float ndl = max(dot(N, L), 0.0);
    float sh = sunShadow(wp, N) * cloudShade(wp);
    vec3 H = normalize(L + V);
    float shin = mix(6.0, 220.0, 1.0 - rough);
    float fres = pow(1.0 - max(dot(N, V), 0.0), 5.0);
    float sp = pow(max(dot(N, H), 0.0), shin) * (shin + 8.0) / 30.0 * spec;
    vec3 col = albedo * uLightColor * ndl * sh;
    col += uLightColor * sp * ndl * sh;
    float up = N.y * 0.5 + 0.5;
    col += albedo * mix(uAmbientGround, uAmbientSky, up) * ao;
    col += uAmbientSky * fres * spec * 0.25 * ao;
    for (int i = 0; i < 8; i++) {
        if (i >= uLightCount) break;
        vec3 toL = uLightPos[i].xyz - wp;
        float d = length(toL);
        float reach = uLightPos[i].w;
        if (d < reach) {
            float att = 1.0 - d / reach;
            att *= att;
            vec3 Ll = toL / d;
            float nl = max(dot(N, Ll), 0.0);
            float s2 = 1.0;
            if (i == uPSIdx) s2 = lampShadow(wp, N);
            vec3 Hl = normalize(Ll + V);
            col += uLightCol[i] * att * s2 * (albedo * nl + spec * 0.4 * pow(max(dot(N, Hl), 0.0), shin) * nl);
        }
    }
    return col;
}
