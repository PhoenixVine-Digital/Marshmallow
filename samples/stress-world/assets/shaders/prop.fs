in vec3 vWorld;
in vec3 vNormal;
in vec2 vUV;
out vec4 FragColor;
uniform float uPine;   // 1 for pines, 0 for broadleaf trees
void main() {
    vec3 N = normalize(vNormal);
    if (!gl_FrontFacing) N = -N;
    float kind = vUV.x;
    float v = vUV.y;
    vec3 albedo;
    float rough = 0.8;
    float spec = 0.05;
    float trans = 0.0;
    float ao = 1.0;
    if (kind < 0.5) {
        // bark: vertical streaks
        float streak = vnoise(vec2(vWorld.x * 9.0 + vWorld.z * 7.0, vWorld.y * 1.3));
        albedo = mix(vec3(0.17, 0.11, 0.07), vec3(0.32, 0.22, 0.14), streak);
        ao = mix(0.5, 1.0, v);
    } else if (kind < 1.5) {
        float n = fbm(vWorld.xz * 0.7 + vWorld.y * 0.9);
        vec3 a = mix(vec3(0.08, 0.2, 0.05), vec3(0.2, 0.36, 0.08), n);
        vec3 b = mix(vec3(0.05, 0.16, 0.07), vec3(0.12, 0.26, 0.1), n);
        albedo = mix(a, b, uPine);
        albedo *= 0.75 + 0.5 * v;
        N = normalize(mix(N, vec3(0.0, 1.0, 0.0), 0.35));
        // leaf-sized speckle in colour and in the way light catches the surface, so a canopy is not a smooth lump
        float sp = vnoise(vWorld.xz * 9.0 + vWorld.y * 7.0);
        albedo *= 0.78 + 0.45 * sp;
        N = normalize(N + (vec3(vnoise(vWorld.yz * 11.0), vnoise(vWorld.xz * 11.0 + 3.0), vnoise(vWorld.xy * 11.0 + 7.0)) - 0.5) * 0.9);
        trans = 0.55;
        spec = 0.12;
        ao = mix(0.35, 1.0, v);
    } else if (kind < 2.5) {
        // grass blades: dark at the root, bright at the tip
        float n = vnoise(vWorld.xz * 0.8);
        albedo = mix(vec3(0.05, 0.12, 0.03), mix(vec3(0.22, 0.38, 0.08), vec3(0.42, 0.5, 0.15), n), v);
        N = normalize(mix(N, vec3(0.0, 1.0, 0.0), 0.7));
        trans = 0.5;
        ao = mix(0.4, 1.0, v);
    } else if (kind < 3.5) {
        float n = fbm(vWorld.xz * 1.7 + vWorld.y * 1.1);
        albedo = mix(vec3(0.30, 0.29, 0.28), vec3(0.50, 0.47, 0.43), n);
        rough = 0.85;
        ao = mix(0.55, 1.0, v);
    } else {
        // wildflowers: the colour belongs to a patch of ground, so a meadow has drifts of one kind
        float h = hash12(floor(vWorld.xz / 2.8));
        vec3 pc = h < 0.2 ? vec3(0.95, 0.95, 0.9) : h < 0.4 ? vec3(0.96, 0.8, 0.12) : h < 0.6 ? vec3(0.62, 0.3, 0.88) : h < 0.8 ? vec3(0.92, 0.2, 0.24) : vec3(0.96, 0.5, 0.72);
        albedo = pc * (0.85 + 0.3 * v);
        rough = 0.6;
        spec = 0.15;
        trans = 0.55;
        N = normalize(mix(N, vec3(0.0, 1.0, 0.0), 0.5));
    }
    vec3 col = shade(albedo, N, vWorld, rough, spec, ao);
    // light coming through leaves and grass from behind
    vec3 V = normalize(uViewPos - vWorld);
    vec3 L = -normalize(uLightDir);
    float through = pow(max(dot(-V, L), 0.0), 3.0) * trans;
    col += albedo * uLightColor * through * 0.9 * sunShadow(vWorld, vec3(0.0, 1.0, 0.0));
    FragColor = vec4(col, 1.0);
}
