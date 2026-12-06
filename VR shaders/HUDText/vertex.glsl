#version 410

in vec3 in_position;
in vec3 in_normal;
in vec2 in_uv;
in dmat4 instance_model;
in int instance_layer;

uniform vec2 screenSize;
uniform float TEXTURE_W;
uniform float TEXTURE_H;

uniform float ATLAS_W;
uniform float ATLAS_H;

uniform bool isLeftEye;

out vec2 v_uv;

void main() {
	int columns = max(int(ATLAS_W / TEXTURE_W), 1);
	int column = instance_layer % columns;
	int row = instance_layer / columns;

	vec2 tileSize = vec2(
		TEXTURE_W / ATLAS_W,
		TEXTURE_H / ATLAS_H
	);

	v_uv = vec2(column, row) * tileSize + vec2(in_uv.x, 1.0 - in_uv.y) * tileSize;

	vec2 pixelPosition = vec2(
		float(instance_model[3].x + instance_model[3].z * double(TEXTURE_W) + double(in_position.z) * double(TEXTURE_W)),
		float(instance_model[3].y + double(in_position.y) * double(TEXTURE_H))
	);

	vec2 clipPosition = vec2(
		pixelPosition.x / screenSize.x * 2.0 - 1.0,
		1.0 - pixelPosition.y / screenSize.y * 2.0
	);

	vec4 thing = vec4(clipPosition, float(double(in_normal.x) * double(0.000001)), 1.0);
	if (isLeftEye) {
		thing.x = thing.x * 0.5 - thing.w * 0.5;
	} else {
		thing.x = thing.x * 0.5 + thing.w * 0.5;
	}
	gl_Position = thing;
}
