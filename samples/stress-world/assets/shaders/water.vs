// Water is laid down chunk by chunk, only where the ground dips under the sea; each corner carries how deep the water is there (aUV.x).
layout (location = 0) in vec3 aPos;
layout (location = 2) in vec2 aUV;
uniform mat4 uMVP;
out vec3 vWorld;
out float vDepth;
void main() {
    vWorld = aPos;
    vDepth = aUV.x;
    gl_Position = uMVP * vec4(aPos, 1.0);
}
