// Marshmallow -- windowing/graphics milestone: open a real GLFW window, run a real render loop,
// close on Escape or the window's own close button. See HotChocolate's stdlib/window.hotc for
// the full design behind Window::new/should_close/clear/present/is_key_down/close.
use window;

fn main() {
    if !GLFW::glfwInit() {
        print("GLFW init failed");
        return;
    }
    print("Marshmallow booting...");
    let window = Window::new(800, 600, "Marshmallow");
    var t = 0.0f;
    while !window.should_close() {
        window.clear(0.05f + t, 0.05f, 0.12f);
        window.present();
        if window.is_key_down(GLFW::GLFW_KEY_ESCAPE) {
            window.request_close();
        }
        t = t + 0.001f;
        if t > 0.3f { t = 0.0f; }
    }
    window.close();
    print("Marshmallow closed cleanly.");
}
