in vec3 vWorld;
in vec3 vNormal;
out vec4 FragColor;
uniform float uSea;
uniform float uSnow;
void main() {
    vec3 N = normalize(vNormal);
    vec3 p = vWorld;
    vec2 q = p.xz;
    float slope = 1.0 - N.y;
    float n1 = fbm(q * 0.11);
    float n2 = fbm(q * 0.9 + 7.0);
    float n3 = vnoise(q * 6.0);
    float n4 = vnoise(q * 23.0);
    float strata = vnoise(vec2(p.y * 0.9 + n1 * 2.0, (q.x + q.y) * 0.05));
    vec3 rock = mix(vec3(0.30, 0.28, 0.26), vec3(0.52, 0.47, 0.41), strata) * (0.78 + 0.34 * n2) * (0.9 + 0.2 * n4);
    vec3 grassA = vec3(0.10, 0.24, 0.05);
    vec3 grassB = vec3(0.27, 0.40, 0.09);
    vec3 grass = mix(grassA, grassB, clamp(n1 * 1.2 + n2 * 0.5 - 0.1, 0.0, 1.0)) * (0.86 + 0.28 * n3);
    vec3 dry = vec3(0.42, 0.37, 0.17);
    grass = mix(grass, dry, smoothstep(0.45, 0.85, vnoise(q * 0.03 + 40.0)) * 0.6);
    vec3 dirt = vec3(0.27, 0.19, 0.12) * (0.8 + 0.4 * n2);
    vec3 sand = vec3(0.78, 0.70, 0.52) * (0.9 + 0.2 * n3);
    vec3 snow = vec3(0.93, 0.95, 1.0) * (0.95 + 0.05 * n4);
    float rockMix = smoothstep(0.30, 0.52, slope + (n2 - 0.5) * 0.25);
    vec3 albedo = mix(grass, dirt, smoothstep(0.14, 0.3, slope + (n1 - 0.5) * 0.2));
    albedo = mix(albedo, rock, rockMix);
    float beach = (1.0 - smoothstep(uSea + 0.3, uSea + 2.6, p.y + (n1 - 0.5) * 2.0));
    albedo = mix(albedo, sand, beach * (1.0 - rockMix * 0.5));
    // under water the ground is darker and wetter
    float wet = (1.0 - smoothstep(uSea - 0.4, uSea + 0.6, p.y));
    albedo *= mix(1.0, 0.45, wet);
    // light bent by the ripples makes bright moving nets on the bed of the shallows
    float under = (1.0 - smoothstep(uSea - 0.3, uSea + 0.1, p.y)) * (1.0 - smoothstep(0.4, 5.0, uSea - p.y));
    float net = 1.0 - clamp(abs(vnoise(q * 1.5 + vec2(uTime * 0.35, 0.0)) - vnoise(q * 1.95 - vec2(0.0, uTime * 0.3))) * 5.0, 0.0, 1.0);
    albedo += vec3(0.45, 0.85, 1.0) * net * net * net * 0.55 * under;
    float snowMix = smoothstep(uSnow, uSnow + 7.0, p.y + (n1 - 0.5) * 9.0) * (1.0 - smoothstep(0.3, 0.62, slope));
    albedo = mix(albedo, snow, snowMix);
    // small bumps in the surface
    float e = 0.06;
    vec2 b = q * 3.5;
    float h0 = vnoise(b);
    float hx = vnoise(b + vec2(e, 0.0));
    float hz = vnoise(b + vec2(0.0, e));
    vec3 bump = vec3(-(hx - h0), 0.0, -(hz - h0)) / e * 0.045 * (1.0 + rockMix * 2.4);
    N = normalize(N + bump);
    float rough = mix(0.92, 0.7, rockMix);
    rough = mix(rough, 0.45, max(wet, snowMix * 0.5));
    float spec = mix(0.05, 0.5, max(wet, snowMix));
    float ao = mix(0.5, 1.0, smoothstep(0.0, 0.7, N.y)) * (0.8 + 0.2 * n2);
    FragColor = vec4(shade(albedo, N, p, rough, spec, ao), 1.0);
}
