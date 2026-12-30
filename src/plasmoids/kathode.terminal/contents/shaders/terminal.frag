#version 440
// SPDX-License-Identifier: GPL-3.0-or-later
// Black becomes the theme's own background; everything else is tinted with the palette.
// Rebuild: qsb --qt6 -o terminal.frag.qsb terminal.frag
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    float amount;   // tint strength
    float backdrop; // opacity of the background
    vec4 tint;
    vec4 ground;    // background color
};
layout(binding = 1) uniform sampler2D source;

void main() {
    vec3 c = texture(source, qt_TexCoord0).rgb;
    float luma = dot(c, vec3(0.299, 0.587, 0.114));
    c = mix(c, tint.rgb * luma, amount);
    float cover = max(max(c.r, c.g), c.b);
    float under = (1.0 - cover) * backdrop;
    fragColor = vec4(c + ground.rgb * under, cover + under) * qt_Opacity;
}
