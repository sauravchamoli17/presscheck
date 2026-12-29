// a glass bottle with a coloured drink in it
float shape(vec3 p, float g){ float b = cyl(p - vec3(0., -.45, 0.), .62 - g, .85 - g, .18); return smin(b, cyl(p - vec3(0., .85, 0.), .2 - g, .6, .04), .4); }
vec2 scene(vec3 p){
  vec2 r = vec2(smax(shape(p, 0.), -shape(p - vec3(0., .02, 0.), .07), .01), 1.);
  r = join(r, vec2(smax(shape(p - vec3(0., .02, 0.), .09), p.y - .28, .02), 2.));
  r = join(r, vec2(cyl(p - vec3(0., 1.5, 0.), .25, .13, .03) + .012*sin(atan(p.z, p.x)*40.), 3.));
  return join(r, vec2(p.y + 1.31, 0.));
}
void look(float id, vec3 p, vec3 n, inout Mat m){
  if (id == 1.) { m.glass = 1.; m.color = vec3(.93, .98, .96); m.rough = 0.; }
  if (id == 2.) { m.glass = 1.; m.color = vec3(.95, .35, .12); m.ior = 1.33; m.rough = 0.; }
  if (id == 3.) { m.metal = 1.; m.color = vec3(.9, .74, .45); m.rough = .25; }
}
void camera(out vec3 from, out vec3 at, out float fov, out float blur){ from = vec3(0., .4, 8.); at = vec3(0., .15, 0.); fov = 27.; blur = 0.; }
