// a brass key lying flat, seen from straight above: the pattern for a set of objects on one table (same camera, same light, one file each)
vec2 scene(vec3 p){
  p.xz *= rot(-.5); p.y -= .13;                                              // turned a little, resting on the table
  vec3 b = p - vec3(-1.45, 0., 0.);                                            // the bow: a flat ring with a waist
  float key = smax(torus(b, .55, .17), abs(p.y) - .1, .05);
  key = smin(key, capsule(p, vec3(-.88, 0., 0.), vec3(1.72, 0., 0.), .125), .1);  // the shaft
  key = min(key, cyl((p - vec3(-.62, 0., 0.)).yxz, .2, .07, .03));             // two collars
  key = min(key, cyl((p - vec3(-.4, 0., 0.)).yxz, .165, .04, .02));
  float bit = box(p - vec3(1.36, 0., .36), vec3(.27, .065, .34), .02);         // the bit, with its cuts
  bit = smax(bit, -box(p - vec3(1.36, 0., .52), vec3(.05, .2, .2), .01), .02);
  bit = smax(bit, -box(p - vec3(1.62, 0., .34), vec3(.1, .2, .07), .01), .02);
  key = smin(key, bit, .03) + .003*fbm(p*9.);
  vec2 r = vec2(key*.85, 1.);
  p.y += .13; return join(r, vec2(p.y, 0.));
}
void look(float id, vec3 p, vec3 n, inout Mat m){
  float worn = smoothstep(.35, .7, fbm(p*4.));
  m.color = mix(hex(0xC79A4B), hex(0x7E5A2A), worn*.7); m.metal = .92; m.rough = .22 + .2*worn;
}
void camera(out vec3 from, out vec3 at, out float fov, out float blur){ from = vec3(0., 14., 0.); at = vec3(0.); fov = 18.; blur = 0.; }
// low light from the upper left gives the long shadow that tells how thick a thing is
vec3 studio(vec3 d){ return vec3(.1) + vec3(1., .95, .86)*10.*softbox(d, vec3(-1., .62, -.75), vec2(.32, .32), .15) + vec3(.8, .9, 1.)*.7*softbox(d, vec3(.7, 1., .6), vec2(.8, .5), .3) + vec3(1.)*.9*softbox(d, vec3(0., 1., -.1), vec2(.18, 1.6), .1); }
