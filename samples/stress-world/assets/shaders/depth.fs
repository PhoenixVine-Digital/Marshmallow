in vec3 vWorld;
out vec4 FragColor;
uniform vec3 uLightPos;
void main() {
    // (a point light's shadow keeps how far each surface is from the lamp; the sun's has no colour to write to)
    FragColor = vec4(length(vWorld - uLightPos), 0.0, 0.0, 1.0);
}
