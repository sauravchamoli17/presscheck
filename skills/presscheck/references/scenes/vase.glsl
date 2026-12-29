// a glazed fluted vase and a rough clay ball
vec2 scene(vec3 p){
  vec3 q = p; float a = atan(q.z, q.x);
  // fluted vase
  float y = q.y, r = .62 + .34*sin((y + .9)*1.55) - .22*smoothstep(.55, 1.1, y) + .10*smoothstep(1.05, 1.3, y);
  float body = (length(q.xz) - r - .028*abs(sin(a*14.)) )*.6; body = smax(body, abs(y) - 1.25, .05);
  body = smax(body, -(length(q.xz) - r + .07)*.6 - step(y, .2)*9., .03);
  vec2 o = vec2(body, 1.);
  o = join(o, vec2(sphere(p - vec3(1.35, -.87, .5), .38), 2.));
  o = join(o, vec2(p.y + 1.25, 0.));
  return o;
}
void look(float id, vec3 p, vec3 n, inout Mat m){
  if (id == 1.) { m.color = hex(0x2f5d50); m.rough = .35; m.coat = 1.; }
  if (id == 2.) { m.color = hex(0xe2602c); m.rough = .8; m.color *= .85 + .3*noise(p*40.); }
}
void camera(out vec3 from, out vec3 at, out float fov, out float blur){ from = vec3(0., 1.6, 7.); at = vec3(.2, -.05, 0.); fov = 30.; blur = 0.; }
