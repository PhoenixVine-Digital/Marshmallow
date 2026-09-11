// Marshmallow -- rotating triangle with a real perspective camera. Uses HotChocolate's `window` +
// `graphics` + `math` stdlib topics (GLFW/OpenGL via LWJGL, Mat4 for the MVP transform). See
// stdlib/graphics.hotc's own header for the full design.
use graphics;
use math;

fn main() {
    if !GLFW::glfwInit() {
        print("GLFW init failed");
        return;
    }
    print("Marshmallow booting...");
    let window = Window::new(800, 600, "Marshmallow");

    // Literal `{`/`}` (GLSL's own block braces) need escaping -- HC's own string interpolation
    // syntax treats a bare `{`/`}` as the start/end of an embedded expression otherwise.
    let vertex_src = "#version 330 core\nlayout (location = 0) in vec3 aPos;\nlayout (location = 1) in vec3 aColor;\nuniform mat4 uMVP;\nout vec3 vColor;\nvoid main() \{\n    gl_Position = uMVP * vec4(aPos, 1.0);\n    vColor = aColor;\n\}\n";
    let fragment_src = "#version 330 core\nin vec3 vColor;\nout vec4 FragColor;\nvoid main() \{\n    FragColor = vec4(vColor, 1.0);\n\}\n";
    let shader = Shader::compile(vertex_src, fragment_src);

    let triangle = Mesh::from_floats([
        // x,     y,     z,     r,     g,     b
        0.0f,  0.5f,  0.0f,  1.0f,  0.0f,  0.0f,
        -0.5f, -0.5f,  0.0f,  0.0f,  1.0f,  0.0f,
        0.5f, -0.5f,  0.0f,  0.0f,  0.0f,  1.0f,
    ], 3);

    let projection = Mat4::perspective(45.0f * 3.14159265f / 180.0f, 800.0f / 600.0f, 0.1f, 100.0f);
    let eye = Vec3 { x: 0.0f, y: 0.0f, z: 3.0f };
    let target = Vec3 { x: 0.0f, y: 0.0f, z: 0.0f };
    let up = Vec3 { x: 0.0f, y: 1.0f, z: 0.0f };
    let view = Mat4::look_at(&eye, &target, &up);
    var angle = 0.0f;

    while !window.should_close() {
        window.clear(0.08f, 0.08f, 0.12f);

        let model = Mat4::rotation_y(angle);
        let mvp = projection.multiply(&view).multiply(&model);

        shader.use_program();
        shader.set_mat4("uMVP", &mvp);
        triangle.draw();
        window.present();

        angle = angle + 0.01f;
        if window.is_key_down(GLFW::GLFW_KEY_ESCAPE) {
            window.request_close();
        }
    }
    window.close();
    print("Marshmallow closed cleanly.");
}
