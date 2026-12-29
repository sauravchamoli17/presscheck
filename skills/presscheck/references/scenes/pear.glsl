// a pear: two spheres melted together, dimples, speckled skin, a stem
vec2 scene(vec3 p){
  float skin = smin(sphere(p - vec3(0., -.35, 0.), .82), sphere(p - vec3(.06, .62, 0.), .42), .75);
  skin += .012*fbm(p*3.) + .05*exp(-18.*dot(p.xz - vec2(.08, 0.), p.xz - vec2(.08, 0.)))*step(.6, p.y);
  vec2 r = vec2(skin*.9, 1.);
  r = join(r, vec2(capsule(p, vec3(.08, .92, 0.), vec3(.2, 1.42, .05), .035 + .02*smoothstep(1.2, 1.45, p.y)), 2.));
  return join(r, vec2(p.y + 1.14, 0.));
}
void look(float id, vec3 p, vec3 n, inout Mat m){
  if (id == 1.) {
    float blush = smoothstep(-.4, .9, p.x + .5*fbm(p*2.));
    m.color = mix(hex(0xB9B33A), hex(0xC4562B), blush*.8);
    m.color *= 1. - .45*smoothstep(.66, .74, noise(p*34.)); m.rough = .42;
  }
  if (id == 2.) { m.color = hex(0x3B2516); m.rough = .8; }
}
void camera(out vec3 from, out vec3 at, out float fov, out float blur){ from = vec3(0., .5, 7.); at = vec3(0., .1, 0.); fov = 27.; blur = 0.; }
vec3 studio(vec3 d){ return vec3(.05) + vec3(1., .93, .82)*9.*softbox(d, vec3(-1., .7, .35), vec2(.4, .6), .2) + vec3(.7, .85, 1.)*.7*softbox(d, vec3(1., .3, -.4), vec2(.3, 1.), .3); }
