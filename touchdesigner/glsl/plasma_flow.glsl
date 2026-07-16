// plasma_flow.glsl — flowing FBM plasma for a GLSL TOP
//
// SETUP (in TouchDesigner):
//   1. Create a Text DAT, turn on "Sync to File", point it at this file.
//   2. Create a GLSL TOP, set its "Pixel Shader" parameter to that Text DAT.
//   3. On the GLSL TOP's Common page set Output Resolution to 1280x720.
//   4. On the GLSL TOP's Vectors 1 page declare two uniforms:
//        uName0: uTime    Value0x: absTime.seconds
//        uName1: uLevel   Value1x: op('audio_reactive/null_bass')[0]
//      (uLevel is optional — defaults to gentle motion without audio.)
//
// The shader renders a slowly-churning plasma; uLevel pushes brightness and
// flow speed with the music. Feed it into the feedback loop from the starter
// network for maximum lava.

uniform float uTime;
uniform float uLevel;

out vec4 fragColor;

// --- hash / value noise / fbm -------------------------------------------
float hash(vec2 p) {
    return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
}

float vnoise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    vec2 u = f * f * (3.0 - 2.0 * f);
    float a = hash(i + vec2(0.0, 0.0));
    float b = hash(i + vec2(1.0, 0.0));
    float c = hash(i + vec2(0.0, 1.0));
    float d = hash(i + vec2(1.0, 1.0));
    return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}

float fbm(vec2 p) {
    float v = 0.0;
    float amp = 0.5;
    for (int i = 0; i < 5; i++) {
        v += amp * vnoise(p);
        p = p * 2.03 + vec2(17.3, 9.1);
        amp *= 0.5;
    }
    return v;
}

// -------------------------------------------------------------------------
void main() {
    vec2 uv = vUV.st;
    vec2 p = uv * 3.0;
    p.x *= uTD2DInfos[0].res.z / uTD2DInfos[0].res.w; // aspect correct

    float t = uTime * (0.08 + uLevel * 0.25);

    // domain-warped fbm: fbm fed by fbm — the classic "liquid" trick
    vec2 q = vec2(fbm(p + vec2(0.0, t)),
                  fbm(p + vec2(5.2, 1.3) - vec2(t * 0.7, 0.0)));
    vec2 r = vec2(fbm(p + 4.0 * q + vec2(1.7, 9.2) + t),
                  fbm(p + 4.0 * q + vec2(8.3, 2.8) - t));
    float f = fbm(p + 4.0 * r);

    // palette: deep blue -> magenta -> hot white, lifted by the audio level
    vec3 col = mix(vec3(0.05, 0.02, 0.20), vec3(0.85, 0.10, 0.55), f);
    col = mix(col, vec3(1.00, 0.90, 0.75),
              smoothstep(0.55, 0.95, f) * (0.4 + uLevel * 0.6));
    col *= 0.75 + uLevel * 0.5;

    fragColor = TDOutputSwizzle(vec4(col, 1.0));
}
