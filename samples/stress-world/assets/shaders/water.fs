in vec3 vWorld;
in float vDepth;
out vec4 FragColor;
uniform vec3 uSkyTop;
uniform vec3 uSkyHorizon;
void main() {
    vec2 p = vWorld.xz;
    float t = uTime;
    // waves going several ways, and small ripples that fade with distance
    vec2 g = vec2(0.0);
    g += vec2(cos(p.x * 0.21 + t * 0.8), cos(p.y * 0.17 + t * 0.6)) * 0.035;
    g += vec2(0.6, 0.8) * cos(dot(p, vec2(0.6, 0.8)) * 0.7 + t * 1.2) * 0.03;
    float dist = length(uViewPos - vWorld);
    float near = 1.0 - smoothstep(12.0, 120.0, dist);
    float r1 = vnoise(p * 1.6 + vec2(t * 0.5, t * 0.3));
    float r2 = vnoise(p * 3.7 - vec2(t * 0.4, t * 0.7));
    g += vec2(r1 - 0.5, r2 - 0.5) * 0.28 * near;
    vec3 N = normalize(vec3(-g.x, 1.0, -g.y));
    vec3 V = normalize(uViewPos - vWorld);
    float fres = 0.02 + 0.98 * pow(1.0 - max(dot(N, V), 0.0), 5.0);
    vec3 R = reflect(-V, N);
    vec3 refl = mix(uSkyHorizon, uSkyTop, pow(clamp(R.y, 0.0, 1.0), 0.45));
    // the colour of the water itself: clear and green at the edge, a deep blue further out
    float deep = clamp(vDepth / 7.0, 0.0, 1.0);
    vec3 lightNow = uLightColor * 0.35 + uAmbientSky * 0.65;
    vec3 body = mix(vec3(0.10, 0.34, 0.30), vec3(0.015, 0.09, 0.18), pow(deep, 0.6)) * lightNow;
    vec3 col = mix(body, refl, clamp(fres + 0.06, 0.0, 1.0));
    vec3 L = -normalize(uLightDir);
    float ld = max(dot(R, L), 0.0);
    col += uLightColor * (pow(ld, 420.0) * 3.5 + pow(ld, 38.0) * 0.16);
    for (int i = 0; i < 8; i++) {
        if (i >= uLightCount) break;
        vec3 toL = uLightPos[i].xyz - vWorld;
        float d = length(toL);
        if (d < uLightPos[i].w * 1.4) {
            float att = 1.0 - d / (uLightPos[i].w * 1.4);
            col += uLightCol[i] * att * att * (0.12 + pow(max(dot(R, toL / d), 0.0), 50.0) * 1.2);
        }
    }
    // foam where it laps the shore
    float foamLine = 1.0 - smoothstep(0.0, 0.55, vDepth + (r1 - 0.5) * 0.35 + sin(t * 1.3 + p.x * 0.6 + p.y * 0.4) * 0.08);
    float foam = foamLine * (0.55 + 0.45 * vnoise(p * 5.0 + t * 0.4));
    col = mix(col, (uLightColor * 0.7 + uAmbientSky) * 0.85, clamp(foam, 0.0, 1.0));
    float alpha = clamp(smoothstep(0.0, 1.2, vDepth) * (0.62 + 0.3 * deep) + foam * 0.5 + fres * 0.3, 0.0, 0.97);
    FragColor = vec4(col, alpha);
}
