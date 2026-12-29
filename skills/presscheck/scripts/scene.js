// Presscheck studio: a small path tracer for signed distance fields (WebGL2). The caller writes scene(), look() and optionally camera(), studio().
window.studio = async (user, W, H, samples, cut, behind, shade = [0, 0, 0], depth = 1) => {
  const c = document.createElement('canvas'); c.width = W; c.height = H;
  const g = c.getContext('webgl2', { alpha: true, premultipliedAlpha: false, preserveDrawingBuffer: true }); if (!g) throw Error('this Chrome has no WebGL2'); if (!g.getExtension('EXT_color_buffer_float')) throw Error('this Chrome cannot render to float textures');
  const has = n => new RegExp(`\\b${n}\\s*\\([^)]*\\)\\s*\\{`).test(user);
  if (!has('scene') || !has('look')) throw Error('the scene file must define  vec2 scene(vec3 p)  and  void look(float id, vec3 p, vec3 n, inout Mat m)');
  const lib = `#version 300 es
precision highp float; precision highp int; layout(location = 0) out vec4 o; uniform vec2 R; uniform int F; uniform sampler2D P; uniform vec3 behind; uniform vec3 page; uniform float E0;
#define PI 3.14159265
struct Mat { vec3 color; float rough; float metal; float glass; float ior; vec3 glow; float coat; };
uint sd; float rnd(){ sd = sd*747796405u + 2891336453u; uint w = ((sd >> ((sd >> 28u) + 4u)) ^ sd) * 277803737u; w = (w >> 22u) ^ w; return float(w) / 4294967295.; }
mat2 rot(float a){ float c = cos(a), s = sin(a); return mat2(c, s, -s, c); }
float hash(vec3 p){ p = fract(p*.3183099 + .1); p *= 17.; return fract(p.x*p.y*p.z*(p.x + p.y + p.z)); }
float noise(vec3 x){ vec3 i = floor(x), f = fract(x); f = f*f*(3. - 2.*f); return mix(mix(mix(hash(i), hash(i + vec3(1,0,0)), f.x), mix(hash(i + vec3(0,1,0)), hash(i + vec3(1,1,0)), f.x), f.y), mix(mix(hash(i + vec3(0,0,1)), hash(i + vec3(1,0,1)), f.x), mix(hash(i + vec3(0,1,1)), hash(i + vec3(1,1,1)), f.x), f.y), f.z); }
float fbm(vec3 p){ float a = .5, s = 0.; for (int i = 0; i < 5; i++){ s += a*noise(p); p = p*2.03 + 7.1; a *= .5; } return s; }
float sphere(vec3 p, float r){ return length(p) - r; }
float box(vec3 p, vec3 b, float r){ vec3 q = abs(p) - b + r; return length(max(q, 0.)) + min(max(q.x, max(q.y, q.z)), 0.) - r; }
float torus(vec3 p, float R_, float r){ return length(vec2(length(p.xz) - R_, p.y)) - r; }
float cyl(vec3 p, float r, float h, float e){ vec2 d = abs(vec2(length(p.xz), p.y)) - vec2(r, h) + e; return min(max(d.x, d.y), 0.) + length(max(d, 0.)) - e; }
float capsule(vec3 p, vec3 a, vec3 b, float r){ vec3 q = p - a, d = b - a; return length(q - d*clamp(dot(q, d)/dot(d, d), 0., 1.)) - r; }
float cone(vec3 p, float r1, float r2, float h){ vec2 q = vec2(length(p.xz), p.y), k1 = vec2(r2, h), k2 = vec2(r2 - r1, 2.*h), ca = vec2(q.x - min(q.x, (q.y < 0.) ? r1 : r2), abs(q.y) - h), cb = q - k1 + k2*clamp(dot(k1 - q, k2)/dot(k2, k2), 0., 1.); float s = (cb.x < 0. && ca.y < 0.) ? -1. : 1.; return s*sqrt(min(dot(ca, ca), dot(cb, cb))); }
float smin(float a, float b, float k){ float h = max(k - abs(a - b), 0.)/k; return min(a, b) - h*h*k*.25; }
float smax(float a, float b, float k){ return -smin(-a, -b, k); }
vec3 hex(int h){ vec3 c = vec3((h >> 16) & 255, (h >> 8) & 255, h & 255)/255.; return mix(c/12.92, pow((c + .055)/1.055, vec3(2.4)), step(.04045, c)); }
vec2 join(vec2 a, vec2 b){ return a.x < b.x ? a : b; }
vec3 ringOf(vec3 p, float n){ float a = atan(p.z, p.x), s = 2.*PI/n; a = mod(a + s*.5, s) - s*.5; float r = length(p.xz); return vec3(r*cos(a), p.y, r*sin(a)); }
float softbox(vec3 d, vec3 to, vec2 size, float edge){ to = normalize(to); float k = dot(d, to); if (k <= 0.) return 0.; vec3 u = normalize(cross(abs(to.y) > .95 ? vec3(1,0,0) : vec3(0,1,0), to)), v = cross(to, u); vec2 q = abs(vec2(dot(d, u), dot(d, v))/k) - size; return smoothstep(edge, -edge, max(q.x, q.y)); }
#line 1
`;
  const cam = has('camera') ? '' : 'void camera(out vec3 from, out vec3 at, out float fov, out float blur){ from = vec3(0., 1.2, 6.); at = vec3(0.); fov = 32.; blur = 0.; }\n';
  const std = has('studio') ? '' : 'vec3 studio(vec3 d){ return vec3(.16,.17,.19) + vec3(1.,.97,.92)*4.6*softbox(d, vec3(-.8,1.1,.7), vec2(.55,.7), .15) + vec3(.8,.9,1.)*1.6*softbox(d, vec3(1.,.35,.3), vec2(.25,1.), .1) + vec3(1.)*1.2*softbox(d, vec3(.1,.5,-1.), vec2(1.4,.25), .15); }\n';
  const run = `
layout(location = 1) out vec4 o2; uniform sampler2D P2; // first normal seen and squared brightness: the noise filter needs both
float D(vec3 p){ return scene(p).x; }
vec3 N(vec3 p){ vec2 e = vec2(1., -1.)*.0006; return normalize(e.xyy*D(p + e.xyy) + e.yyx*D(p + e.yyx) + e.yxy*D(p + e.yxy) + e.xxx*D(p + e.xxx)); }
bool march(vec3 a, vec3 d, float s, out float t, out float id){ t = .002; for (int i = 0; i < 220; i++){ vec2 h = scene(a + d*t); float q = h.x*s; if (q < .00035*max(1., t*.3)){ id = h.y; return true; } t += q*.92; if (t > 40.) return false; } id = scene(a + d*t).y; return D(a + d*t)*s < .01; }
vec2 Q; bool fresh; // the first bounce uses evenly spread samples: far less grain than plain random ones
vec3 around(vec3 n, float k){ float u = rnd(), v = rnd(); if (fresh){ u = Q.x; v = Q.y; fresh = false; } v *= 2.*PI; float c = pow(u, k), s = sqrt(max(0., 1. - c*c)); vec3 t = normalize(cross(abs(n.y) > .9 ? vec3(1,0,0) : vec3(0,1,0), n)), b = cross(n, t); return normalize(t*cos(v)*s + b*sin(v)*s + n*c); }
void main(){ ivec2 px = ivec2(gl_FragCoord.xy); sd = uint(px.x) + uint(px.y)*65536u; rnd(); sd ^= uint(F)*2654435761u; rnd(); for (int i = 0; i < 3; i++) rnd(); fresh = true; uint keep = sd; sd = uint(px.x*7919 + px.y*104729) | 1u; rnd(); rnd(); vec3 q3 = fract(vec3(rnd(), rnd(), rnd()) + float(F)*vec3(.8191725134, .6710436067, .5497004779)); Q = q3.xy; float pick0 = q3.z; sd = keep;
 vec3 from, at; float fov, blur; camera(from, at, fov, blur); vec3 f = normalize(at - from), r = normalize(cross(f, abs(f.y) > .9999 ? vec3(0,0,-1) : vec3(0,1,0))), u = cross(r, f);
 vec2 q = (gl_FragCoord.xy + vec2(rnd(), rnd()) - .5 - R*.5)/min(R.x, R.y)*2.*tan(radians(fov)*.5); vec3 d = normalize(f + r*q.x + u*q.y), a = from;
 if (blur > 0.){ float z = length(at - from), w = rnd()*2.*PI, l = sqrt(rnd())*blur; vec3 focus = a + d*z/dot(d, f); a += (r*cos(w) + u*sin(w))*l; d = normalize(focus - a); }
 vec3 T = vec3(1.), L = vec3(0.); float alpha = 1.; vec3 first = vec3(0.); bool inside = false, seen = false;
 for (int b = 0; b < 9; b++){ float t, id; if (!march(a, d, inside ? -1. : 1., t, id)){ if (b == 0) alpha = 0.; L += T*(seen ? min(studio(d), vec3(12.)) : behind); break; }
  vec3 p = a + d*t, n = N(p); if (b == 0) first = n;
  if (id == 0.){ vec3 z = around(n, .5); if (!seen){ float t2, i2; vec3 e = studio(z); L += T*behind*(march(p + n*.003, z, 1., t2, i2) ? .12 : dot(min(e, vec3(12.)), vec3(.333))/E0); if (b == 0) alpha = 0.; break; } T *= page*.85; d = z; a = p + n*.003; continue; }
  Mat m = Mat(vec3(.8), .6, 0., 0., 1.45, vec3(0.), 0.); look(id, p, n, m); if (inside) n = -n; L += T*m.glow; float gl = m.glass, F0 = .04, cosi = max(0., dot(n, -d)), fr = F0 + (1. - F0)*pow(1. - cosi, 5.);
  if (gl < .5) seen = true;
  float k = 1. + 1./max(m.rough*m.rough*m.rough, .0004), pk = b == 0 ? pick0 : rnd();
  if (m.metal > pk){ T *= mix(m.color, vec3(1.), pow(1. - cosi, 5.)); d = reflect(d, around(n, 1./(k + 1.))); if (dot(d, n) < 0.) d = reflect(d, n); a = p + n*.003; }
  else if (gl > pk){ float e = inside ? m.ior : 1./m.ior; vec3 h = m.rough > .02 ? around(n, 1./(k + 1.)) : n, z = refract(d, h, e); if (inside) T *= exp(-(1. - m.color)*t*2.2); if (z == vec3(0.) || rnd() < fr){ if (!inside) seen = true; d = reflect(d, h); a = p + n*.003; } else { d = z; a = p - n*.004; inside = !inside; } }
  else if (pk < fr*mix(.6, 1., m.coat)*(1. - m.rough*.7*(1. - m.coat))){ float kr = m.coat > .5 ? 4000. : k; d = reflect(d, around(n, 1./(kr + 1.))); if (dot(d, n) < 0.) d = reflect(d, n); a = p + n*.003; seen = true; }
  else { T *= m.color; d = around(n, .5); a = p + n*.003; }
  if (b > 3){ float q_ = min(.95, max(T.x, max(T.y, T.z))); if (rnd() > q_) break; T /= q_; } }
 if (any(isnan(L)) || any(isinf(L))) L = vec3(0.); vec4 v = vec4(min(L, vec3(14.)), alpha); float lv = dot(v.rgb, vec3(.333)); vec4 w4 = vec4(first, lv*lv); o = F == 0 ? v : v + texelFetch(P, px, 0); o2 = F == 0 ? w4 : w4 + texelFetch(P2, px, 0); }`;
  const light = `
void main(){ sd = uint(int(gl_FragCoord.x)*1973 + int(gl_FragCoord.y)*9277) | 1u; float s = 0.; for (int i = 0; i < 256; i++){ float u = rnd(), v = rnd()*2.*PI, c = sqrt(u), q = sqrt(1. - u); s += dot(min(studio(vec3(cos(v)*q, c, sin(v)*q)), vec3(12.)), vec3(.333)); } o = vec4(s/256.); }`;
  const show = `#version 300 es
precision highp float; out vec4 o; uniform sampler2D P; uniform sampler2D P2; uniform float K; uniform bool cut; uniform vec3 bg; uniform vec4 shade; vec3 aces(vec3 x){ return clamp((x*(2.51*x + .03))/(x*(2.43*x + .59) + .14), 0., 1.); }
// Noise filter: neighbours are averaged only where they differ by less than their own measured noise, so edges and texture stay.
float err(ivec2 q){ ivec2 S = textureSize(P, 0) - 1; float s = 0.; for (int y = -1; y < 2; y++) for (int x = -1; x < 2; x++){ ivec2 z = clamp(q + ivec2(x, y), ivec2(0), S); float m = dot(texelFetch(P, z, 0).rgb, vec3(.333))/K; s += max(0., texelFetch(P2, z, 0).a/K - m*m); } return s/9./K; }
vec4 calm(ivec2 q){ vec4 c = texelFetch(P, q, 0)/K; vec3 n = texelFetch(P2, q, 0).xyz/K; ivec2 S = textureSize(P, 0) - 1; float e = err(q), W = 1.; vec4 s = c; for (int y = -4; y < 5; y++) for (int x = -4; x < 5; x++){ if (x == 0 && y == 0) continue; ivec2 z = clamp(q + ivec2(x, y), ivec2(0), S); vec4 k = texelFetch(P, z, 0)/K; vec3 d = k.rgb - c.rgb; float g = dot(d, d)/3., h = max(0., g - 2.*e)/(4.*e + 1e-6), w = exp(-h - float(x*x + y*y)/11. - 24.*distance(n, texelFetch(P2, z, 0).xyz/K) - 60.*abs(k.a - c.a)); s += k*w; W += w; } return s/W; }
// how much of the backdrop's light is missing at a spot the object does not cover
float dim(vec3 l){ vec3 k = l/max(bg, vec3(1e-4)); float s = clamp(1. - max(k.r, max(k.g, k.b)), 0., 1.); return s; }
// soft shadows are averaged over a wide disc, but only among floor of nearly the same darkness, so contact edges stay sharp; the last faint part runs out without an edge
float pool(ivec2 q, float s0){ ivec2 S = textureSize(P, 0); float R = float(min(S.x, S.y))*.024, s = s0*4., W = 4., tol = .05 + .12*s0 + 3.*sqrt(err(q))/max(.02, dot(bg, vec3(.333))); for (int i = 1; i < 180; i++){ float f = float(i)/180., a = float(i)*2.399963; ivec2 z = q + ivec2(R*sqrt(f)*vec2(cos(a), sin(a))); if (any(lessThan(z, ivec2(0))) || any(greaterThanEqual(z, S))) continue; vec4 k = texelFetch(P, z, 0)/K; if (k.a > .015) continue; float v = dim(k.rgb), d = (v - s0)/tol, w = exp(-d*d - f*1.5); s += v*w; W += w; } s /= W; return s*smoothstep(.02, .28, s); }
void main(){ ivec2 q = ivec2(gl_FragCoord.xy); vec4 v = calm(q); if (!cut){ o = vec4(pow(aces(v.rgb*.82), vec3(1./2.2)), 1.); return; }
 vec2 S = vec2(textureSize(P, 0)), e = min(gl_FragCoord.xy, S - gl_FragCoord.xy)/min(S.x, S.y); vec4 rim = vec4(0.); float s = 0., own = v.a < .015 ? 0. : v.a > .985 ? 1. : v.a;
 if (own == 0.) s = pool(q, dim(v.rgb)); else if (own < 1.){ vec4 m = vec4(0.); for (int y = -3; y < 4; y++) for (int x = -3; x < 4; x++){ vec4 k = texelFetch(P, clamp(q + ivec2(x, y), ivec2(0), ivec2(S) - 1), 0)/K; if (k.a < .015) m += vec4(k.rgb, 1.); else if (k.a > .985) rim += vec4(min(k.rgb, vec3(2.)), 1.)*exp(-float(x*x + y*y)*.5); } s = m.a > 0. ? pool(q, dim(m.rgb/m.a)) : 0.; } // a rim pixel has too few samples of either side: the shadow is read from clear neighbours, the colour from solid ones
 vec3 c = rim.a > .1 ? rim.rgb/rim.a : own > 0. ? max(vec3(0.), v.rgb - bg*(1. - s)*(1. - own))/own : vec3(0.); s *= smoothstep(.0, .18, e.x)*smoothstep(.0, .18, e.y)*shade.a; float a = own + s*(1. - own); if (a < .004) a = 0.;
 o = a > 0. ? vec4((pow(aces(c*.82), vec3(1./2.2))*own + shade.rgb*s*(1. - own))/a, a) : vec4(0.); }`;
  const sh = (t, s, own) => { const q = g.createShader(t); g.shaderSource(q, s); g.compileShader(q); if (!g.getShaderParameter(q, g.COMPILE_STATUS)) throw Error((own ? 'scene file (line numbers are yours): ' : '') + g.getShaderInfoLog(q).trim().split('\n').slice(0, 4).join(' | ')); return q; };
  const vs = '#version 300 es\nin vec2 p; void main(){ gl_Position = vec4(p, 0., 1.); }', prog = (s, own) => { const p = g.createProgram(); g.attachShader(p, sh(g.VERTEX_SHADER, vs)); g.attachShader(p, sh(g.FRAGMENT_SHADER, s, own)); g.bindAttribLocation(p, 0, 'p'); g.linkProgram(p); if (!g.getProgramParameter(p, g.LINK_STATUS)) throw Error(g.getProgramInfoLog(p)); return p; };
  const A = prog(lib + user + '\n' + cam + std + run, true), B = prog(show);
  g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), g.STATIC_DRAW); g.enableVertexAttribArray(0); g.vertexAttribPointer(0, 2, g.FLOAT, false, 0, 0); g.disable(g.BLEND); g.viewport(0, 0, W, H);
  const tex = [0, 1].map(() => { const t = g.createTexture(); g.bindTexture(g.TEXTURE_2D, t); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA32F, W, H, 0, g.RGBA, g.FLOAT, null); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MIN_FILTER, g.NEAREST); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MAG_FILTER, g.NEAREST); const u = g.createTexture(); g.bindTexture(g.TEXTURE_2D, u); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA32F, W, H, 0, g.RGBA, g.FLOAT, null); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MIN_FILTER, g.NEAREST); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MAG_FILTER, g.NEAREST); const f = g.createFramebuffer(); g.bindFramebuffer(g.FRAMEBUFFER, f); g.framebufferTexture2D(g.FRAMEBUFFER, g.COLOR_ATTACHMENT0, g.TEXTURE_2D, t, 0); g.framebufferTexture2D(g.FRAMEBUFFER, g.COLOR_ATTACHMENT1, g.TEXTURE_2D, u, 0); g.drawBuffers([g.COLOR_ATTACHMENT0, g.COLOR_ATTACHMENT1]); return { t, u, f }; });
  const both = k => { g.activeTexture(g.TEXTURE1); g.bindTexture(g.TEXTURE_2D, k.u); g.activeTexture(g.TEXTURE0); g.bindTexture(g.TEXTURE_2D, k.t); };
  const E = prog(lib + user + '\n' + cam + std + light, true); g.bindFramebuffer(g.FRAMEBUFFER, tex[0].f); g.viewport(0, 0, 16, 16); g.useProgram(E); g.drawBuffers([g.COLOR_ATTACHMENT0, g.NONE]); g.drawArrays(g.TRIANGLES, 0, 3); g.drawBuffers([g.COLOR_ATTACHMENT0, g.COLOR_ATTACHMENT1]); const lp = new Float32Array(1024); g.readPixels(0, 0, 16, 16, g.RGBA, g.FLOAT, lp); const E0 = lp.filter((_, i) => i % 4 === 0).reduce((a, b) => a + b) / 256; g.viewport(0, 0, W, H);
  g.useProgram(A); g.uniform1f(g.getUniformLocation(A, 'E0'), Math.max(E0, .01)); g.uniform3f(g.getUniformLocation(A, 'page'), ...behind.map(v => (v / 255) ** 2.2)); g.uniform2f(g.getUniformLocation(A, 'R'), W, H); const aces = x => Math.min(1, Math.max(0, x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14))), un = v => { let a = 0, b = 14; for (let i = 0; i < 40; i++) { const m = (a + b) / 2; if (aces(m * .82) ** (1 / 2.2) < v) a = m; else b = m; } return a; }, bg = behind.map(v => un(v / 255)); // so the backdrop comes out exactly the colour asked for
  g.uniform3f(g.getUniformLocation(A, 'behind'), ...bg); g.uniform1i(g.getUniformLocation(A, 'P2'), 1); const uF = g.getUniformLocation(A, 'F'), t0 = performance.now(), px = new Float32Array(4); let i = 0;
  // draw in tiles, so a slow graphics driver never hits its time limit
  g.enable(g.SCISSOR_TEST); const rows = Math.max(1, Math.ceil(W * H / 900000)) * 2;
  for (; i < samples; i++) { g.bindFramebuffer(g.FRAMEBUFFER, tex[i % 2].f); both(tex[(i + 1) % 2]); g.uniform1i(uF, i); for (let r = 0; r < rows; r++) { const y = Math.floor(H * r / rows); g.scissor(0, y, W, Math.floor(H * (r + 1) / rows) - y); g.drawArrays(g.TRIANGLES, 0, 3); g.flush(); } if (i % 4 === 3) { g.readPixels(0, 0, 1, 1, g.RGBA, g.FLOAT, px); if (performance.now() - t0 > window.studioLimit) { i++; break; } await new Promise(r => setTimeout(r)); } }
  g.disable(g.SCISSOR_TEST); g.bindFramebuffer(g.FRAMEBUFFER, null); g.useProgram(B); both(tex[(i - 1) % 2]); g.uniform1i(g.getUniformLocation(B, 'P2'), 1); g.uniform1f(g.getUniformLocation(B, 'K'), i); g.uniform1i(g.getUniformLocation(B, 'cut'), cut ? 1 : 0); g.uniform3f(g.getUniformLocation(B, 'bg'), ...bg); g.uniform4f(g.getUniformLocation(B, 'shade'), ...shade.map(v => v / 255), depth); g.drawArrays(g.TRIANGLES, 0, 3); if (g.getError()) throw Error('the graphics driver gave up; try a smaller --size'); if (g.isContextLost()) throw Error('the graphics driver stopped; try a smaller --size or fewer --samples');
  return [c.toDataURL('image/png'), i, Math.round(performance.now() - t0)];
};
