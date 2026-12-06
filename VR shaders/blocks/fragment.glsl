#version 400

in vec3 v_normal;
in vec3 v_fragPos;
in vec2 v_uv;
flat in int v_layer;

out vec4 fragColor;

uniform sampler2DArray atlasArray;
uniform bool enable_shaders;
uniform sampler3D blockOccupancy;
uniform dvec3 lightPositions[16];
uniform vec4 lightColors[16];
uniform int lightCount;
uniform float TEXTURE_W;
uniform float TEXTURE_H;
uniform float ATLAS_W;
uniform float ATLAS_H;
uniform bool repeatBlockTextures;
uniform dvec3 worldMin;
uniform ivec3 worldSize;
uniform dvec3 viewPos;

uniform bool enable_funky_shaders;
uniform int frame;
uniform float chance;

uniform vec2 resolution;

void main() {
    vec4 tex = texture(atlasArray, vec3(v_uv, 0));

    if (tex.a < 0.1)
        discard;

    vec3 color = tex.rgb;

    fragColor = vec4(color, tex.a);
}
