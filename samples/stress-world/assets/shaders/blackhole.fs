// A black hole in the sky, by tracing light. Every pixel sends a ray toward the hole; the ray is bent by gravity as it goes (the Schwarzschild bending, in
// units where the hole's radius is 1). What it meets decides the pixel: the horizon (black, and opaque: nothing is seen through it), the glowing disk of gas
// (the far side of the disk is seen bent up over the hole and under it, and again as a thin bright ring), or else it escapes and shows the stars and
// dust behind, bent into arcs. The disk is hot violet gas in turbulent lanes, with flares, brighter on the side that moves toward us.
in vec2 vNdc;
out vec4 FragColor;
uniform vec3 uRight;
uniform vec3 uUp;
uniform vec3 uFwd;
uniform vec2 uTan;
uniform vec3 uBH;
uniform float uTime;
uniform float uSize;
uniform float uNight;
uniform float uRoll;    // how far the disk is turned about our line of sight
uniform float uIncl;    // how far it is tipped toward us (small: nearly edge-on, so the arches above and below match)

float h2(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx) * 0.1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.x + p3.y) * p3.z);
}
float h3(vec3 c) {
    vec3 p = fract(c * vec3(0.1031, 0.1030, 0.0973));
    p += dot(p, p.yxz + 33.33);
    return fract((p.x + p.y) * p.z);
}
float n2(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    return mix(mix(h2(i), h2(i + vec2(1.0, 0.0)), f.x), mix(h2(i + vec2(0.0, 1.0)), h2(i + vec2(1.0, 1.0)), f.x), f.y);
}
float fb(vec2 p) {
    return n2(p) * 0.5 + n2(p * 2.1 + 7.0) * 0.3 + n2(p * 4.3 + 3.0) * 0.2;
}
vec3 gas(float heat) {
    vec3 cold = vec3(0.16, 0.0, 0.45);
    vec3 warm = vec3(0.85, 0.12, 1.0);
    vec3 hot = vec3(1.0, 0.78, 1.0);
    return mix(mix(cold, warm, clamp(heat * 2.0, 0.0, 1.0)), hot, clamp(heat * 2.0 - 1.0, 0.0, 1.0));
}
// what lies behind the hole, seen along `dir`: stars of several colours and a violet and cyan dust that swirls
vec3 backdrop(vec3 dir) {
    vec3 col = vec3(0.0);
    for (int layer = 0; layer < 2; layer++) {
        float sc = layer == 0 ? 120.0 : 60.0;
        vec3 q = dir * sc;
        vec3 cell = floor(q);
        float h = h3(cell + float(layer) * 31.0);
        float star = step(layer == 0 ? 0.92 : 0.97, h) * (1.0 - smoothstep(0.0, 0.34, length(fract(q) - 0.5)));
        vec3 tint = mix(vec3(0.7, 0.8, 1.0), vec3(1.0, 0.75, 0.9), h3(cell + 5.0));
        col += tint * star * (1.4 + 3.0 * h3(cell + 9.0));
    }
    float dust = fb(dir.xz * 4.0 / (abs(dir.y) + 0.5) + dir.y * 2.0);
    float dust2 = fb(dir.zy * 3.0 + 11.0 + dir.x * 2.0);
    col += vec3(0.30, 0.04, 0.55) * smoothstep(0.40, 0.85, dust) * 0.9;
    col += vec3(0.03, 0.18, 0.40) * smoothstep(0.50, 0.9, dust2) * 0.7;
    return col;
}

void main() {
    vec3 dw = normalize(uFwd + uRight * (vNdc.x * uTan.x) + uUp * (vNdc.y * uTan.y));
    vec3 B = normalize(uBH);
    float c = dot(dw, B);
    vec3 br = normalize(cross(B, vec3(0.0, 1.0, 0.0)));
    vec3 bu = cross(br, B);
    float t = uTime;
    float pr = 99.0;
    vec2 p = vec2(0.0);
    if (c > 0.2) {
        p = vec2(dot(dw, br), dot(dw, bu)) / c / uSize;      // 1.0 is about the edge of the shadow
        pr = length(p);
    }

    vec3 acc = vec3(0.0);
    float trans = 1.0;
    float minr = 1.0e9;
    vec3 world = dw;
    float D = 2.6 / uSize;
    // far from the hole the bending is slight: a ray passing at distance b is turned by 2 / b toward it (what the marched rays tend to as b grows)
    vec3 worldWeak = dw;
    if (pr < 90.0) {
        float bw = pr * 2.6;
        vec3 lw = normalize(vec3(p * uSize - (p / pr) * (2.0 / bw), 1.0));
        worldWeak = br * lw.x + bu * lw.y + B * lw.z;
    }
    world = worldWeak;
    if (pr < 5.5) {
        // we are D away from the hole, looking at it; the disk's plane is turned and tipped as set from where the hole is in the sky
        vec3 pos = vec3(0.0, 0.0, -D);
        vec3 dir = normalize(vec3(p * uSize, 1.0));
        vec3 n = vec3(-sin(uRoll) * cos(uIncl), cos(uRoll) * cos(uIncl), sin(uIncl));
        vec3 e1 = normalize(cross(n, vec3(0.0, 0.0, 1.0)));
        vec3 e2 = cross(n, e1);
        bool escaped = false;
        for (int i = 0; i < 140; i++) {
            float r = length(pos);
            minr = min(minr, r);
            if (r < 1.0) break;
            if (r > 1.25 * D && dot(pos, dir) > 0.0) { escaped = true; break; }
            vec3 hv = cross(pos, dir);
            float stp = clamp(0.07 * r, 0.03, 5.0);
            // gravity bends the ray toward the hole
            dir = normalize(dir - 1.5 * dot(hv, hv) * pos / (r * r * r * r * r) * stp);
            vec3 np = pos + dir * stp;
            float s0 = dot(pos, n);
            float s1 = dot(np, n);
            if (s0 * s1 < 0.0 && trans > 0.02) {
                vec3 hp = mix(pos, np, s0 / (s0 - s1));
                float rd = length(hp);
                float edge = smoothstep(2.7, 3.6, rd) * (1.0 - smoothstep(8.5, 12.5, rd));
                if (edge > 0.0) {
                    float phi = atan(dot(hp, e2), dot(hp, e1));
                    // inner gas goes round faster; the angle only enters through cos and sin, so there is no seam
                    float om = 2.6 / (rd * sqrt(rd));
                    float a = phi - om * t;
                    vec2 cs = vec2(cos(a), sin(a));
                    float streak = n2(cs * 2.2 + vec2(rd * 1.3, rd * 0.7)) * 0.6 + n2(cs * 5.0 + vec2(rd * 2.6, -rd * 1.4)) * 0.4;
                    float lanes = 0.65 + 0.35 * sin(rd * 6.0 + streak * 4.0);
                    float flare = pow(n2(cs * 3.5 + vec2(t * 0.35 / rd, rd * 1.5)), 4.0) * 4.5;
                    float heat = clamp(pow(3.2 / rd, 1.3), 0.0, 1.6);
                    vec3 vdir = normalize(cross(n, hp));
                    float dop = clamp(1.0 + 0.32 * dot(vdir, -dir) * min(1.0, 2.2 / sqrt(rd)), 0.6, 1.4);
                    float dens = (0.35 + 1.1 * streak) * (0.55 + 0.7 * lanes);
                    vec3 em = gas(clamp(heat * (0.55 + 0.6 * streak) + flare * 0.15, 0.0, 1.0)) * (dens + flare) * heat * dop * dop * dop * 1.7;
                    float alpha = clamp(dens * 0.8 * edge + flare * 0.1, 0.0, 0.97);
                    acc += trans * em * edge;
                    trans *= 1.0 - alpha;
                }
            }
            pos = np;
        }
        if (escaped) {
            vec3 wm = br * dir.x + bu * dir.y + B * dir.z;
            world = normalize(mix(wm, worldWeak, smoothstep(3.5, 5.5, pr)));
        } else {
            world = vec3(0.0);
        }
    }
    if (dot(world, world) > 0.5) acc += trans * backdrop(normalize(world)) * uNight;

    float shadowA = 1.0 - smoothstep(1.0, 1.05, minr);
    float notHole = 1.0 - shadowA;
    // a glow where light skims the hole, and a broad violet glare round all of it, like a sun's
    acc += notHole * trans * vec3(0.5, 0.1, 0.85) * exp(-(minr - 1.0) * 1.4) * 0.4;
    acc += notHole * vec3(0.45, 0.08, 0.75) * (exp(-pr * 0.5) * 0.3 + exp(-pr * 0.12) * 0.1 + exp(-pr * 0.03) * 0.03);

    float lum = clamp(max(max(acc.r, acc.g), acc.b) * 1.4, 0.0, 1.0);
    float cover = max(shadowA, 1.0 - trans);
    float a = max(cover, lum);
    vec3 col = acc * 0.6;
    FragColor = vec4(min(col / max(a, 0.001), vec3(1.0)), a);
}
