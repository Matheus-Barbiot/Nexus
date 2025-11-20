from bge import logic, texture
from collections import OrderedDict

shader_code = """
uniform sampler2D bgl_RenderedTexture;
uniform vec2 bgl_RenderedTextureSize;
uniform float time;

float rand(vec2 co) {
    return fract(sin(dot(co.xy ,vec2(12.9898, 78.233))) * 43758.5453);
}

void main()
{
    vec2 resolution = vec2(320.0, 240.0);
    vec2 uv = gl_TexCoord[0].st;

    float jitterAmount = 1.0 / resolution.x;
    vec2 jitter = vec2(
        rand(uv * time) - 0.5,
        rand(uv * time * 1.3) - 0.5
    ) * jitterAmount;

    uv += jitter;
    vec2 pixelUV = floor(uv * resolution) / resolution;
    vec4 color = texture2D(bgl_RenderedTexture, pixelUV);
    gl_FragColor = color;
}
"""

class ShaderFilter(logic.types.KX_PythonComponent):
    args = OrderedDict([
        ("Ativo", True),
    ])

    def start(self, args):
        self.ativo = args["Ativo"]
        self.filter = None

        if self.ativo:
            self._aplicar_shader()

    def _aplicar_shader(self):
        if hasattr(logic, "filters"):
            # Evita aplicar várias vezes
            return

        cam = logic.getCurrentController().owner
        self.filter = cam.scene.filterManager
        self.display_filter = self.filter.addFilter(self.filter.FILTER_CUSTOM, shader_code)
        logic.filters = self.display_filter  # marca como ativo globalmente

    def update(self):
        if self.ativo and self.filter:
            time = logic.getRealTime()
            self.display_filter.setUniform1f("time", time)
