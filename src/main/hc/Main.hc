// Marshmallow -- first real triangle. Uses HotChocolate's `window` + `graphics` stdlib topics
// (GLFW/OpenGL via LWJGL). See stdlib/graphics.hotc's own header for the full design.
use graphics;

fn main() {
    if !GLFW::glfwInit() {
        print("GLFW init failed");
        return;
    }
    print("Marshmallow booting...");
    let window = Window::new(800, 600, "Marshmallow");

    // Literal `{`/`}` (GLSL's own block braces) need escaping -- HC's own string interpolation
    // syntax treats a bare `{`/`}` as the start/end of an embedded expression otherwise.
    let vertex_src = "#version 330 core\nlayout (location = 0) in vec3 aPos;\nlayout (location = 1) in vec3 aColor;\nout vec3 vColor;\nvoid main() \{\n    gl_Position = vec4(aPos, 1.0);\n    vColor = aColor;\n\}\n";
    let fragment_src = "#version 330 core\nin vec3 vColor;\nout vec4 FragColor;\nvoid main() \{\n    FragColor = vec4(vColor, 1.0);\n\}\n";
    let shader = Shader::compile(vertex_src, fragment_src);

    let triangle = Mesh::from_floats([
        // x,     y,     z,     r,     g,     b
        0.0f,  0.5f,  0.0f,  1.0f,  0.0f,  0.0f,
        -0.5f, -0.5f,  0.0f,  0.0f,  1.0f,  0.0f,
        0.5f, -0.5f,  0.0f,  0.0f,  0.0f,  1.0f,
    ], 3);

    while !window.should_close() {
        window.clear(0.08f, 0.08f, 0.12f);
        shader.use_program();
        triangle.draw();
        window.present();
        if window.is_key_down(GLFW::GLFW_KEY_ESCAPE) {
            window.request_close();
        }
    }
    window.close();
    print("Marshmallow closed cleanly.");
}
