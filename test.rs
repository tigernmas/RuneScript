window{
    render_type: Str = "2d",
    width: Int = 600,
    height: Int = 400,
    cam_type: Str = "orthographic",
    display_type = "native"
}[
    mesh: "screen" {
        size: Tensor<2> = (600, 400),
        sprite: Array<Flt> = Array(600 * 400).fill(textr_out())
    }
]

@system class textr_out {
    r: Int = 0,
    g: Int = 0,
    b: Int = 0,
    a: Int = 0,
}

@vertex_frag
func compute1(@builtin idx, @system threads){

    var output = textr_out(),
    var grad_template: Flt = ((uv.x + 1.0) / 2),

    var red: Flt = grad_template * 255,
    var blue: Flt = (1.0 - grad_template) * 255,
    var green: Flt = 0.0,
    var alpha: Flt = 1.0,

    output.r = red,
    output.g = green,
    output.b = blue,
    output.a = alpha,

    screen.sprite[idx] = output
}

func main(){
    compute1()
}