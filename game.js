import gunboat from './assets/Gunboat.glb'
import { createLake, episodes, lakeTime } from './lake.js'
import * as T from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { Reflector } from 'three/addons/objects/Reflector.js'
import cypress from './assets/Cypress.glb'
import heron from './assets/Heron.glb'
import hull from './assets/Pirogue.glb'
import blade from './assets/Paddle.glb'
const $ = (id) => document.getElementById(id),
  { sin, cos, abs, sqrt, exp, PI, hypot, min, max, floor, atan2 } = Math,
  tau = PI * 2,
  clamp = (x, a, b) => max(a, min(b, x)),
  mix = (a, b, t) => a + (b - a) * t,
  V = (...a) => new T.Vector3(...a)
const mobile = matchMedia('(pointer:coarse)').matches
let seed = 1815
function rand() {
  seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0
  return seed / 4294967296
}
const R = (a, b) => mix(a, b, rand()),
  pick = (a) => a[floor(rand() * a.length)]
let renderer
try {
  renderer = new T.WebGLRenderer({ antialias: !mobile, alpha: false })
} catch (e) {
  $('loc').textContent = 'Open in a browser with WebGL 2 enabled'
  throw e
}
document.body.append(renderer.domElement)
const scene = new T.Scene(),
  cam = new T.PerspectiveCamera(59, 1, 0.085, 1500)
cam.layers.enable(1) // The reflector only sees physical objects on layer zero.
function resize() {
  renderer.setPixelRatio(min(devicePixelRatio, mobile ? 1.2 : 1.5))
  renderer.setSize(innerWidth, innerHeight)
  cam.aspect = innerWidth / innerHeight
  cam.updateProjectionMatrix()
}
onresize = resize
resize()
const fog = new T.FogExp2(0xe9c79d, 0.012)
scene.fog = fog
const sun = new T.DirectionalLight(0xffdcaa, 2.3)
sun.position.set(55, 43, -73)
scene.add(sun, new T.HemisphereLight(0xfff1dc, 0x9b8774, 1.66))
const sky = new T.Mesh(
  new T.SphereGeometry(1190, 32, 24),
  new T.ShaderMaterial({
    uniforms: { daylight:{value:0}, seconds:{value:0} },
    side: T.BackSide,
    depthWrite: false,
    vertexShader: `varying vec3 dir;void main(){dir=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader: `varying vec3 dir;
uniform float daylight, seconds;
float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float cloud(vec2 p){
  vec2 i=floor(p),u=fract(p);
  u=u*u*(3.-2.*u);
  return mix(mix(hash(i),hash(i+vec2(1,0)),u.x),
             mix(hash(i+vec2(0,1)),hash(i+1.),u.x),u.y);
}
void main(){
  vec3 d=normalize(dir);
  vec3 light=normalize(vec3(.34,mix(.155,1.24,daylight),-1.));
  float s=max(0.,dot(d,light));
  vec3 low=mix(vec3(.84,.59,.36),vec3(.63,.76,.79),daylight);
  vec3 high=mix(vec3(.062,.17,.26),vec3(.055,.23,.43),daylight);
  vec3 c=mix(low,high,smoothstep(-.04,.60,d.y));
  vec2 p=d.xz/(.085+max(.0,d.y))*vec2(1.4,3.)+seconds*.008;
  float a=cloud(p)*.58+cloud(p*2.2)*.28+cloud(p*5.1)*.14;
  c=mix(c,mix(vec3(.96,.73,.55),vec3(.97,.99,1.),daylight),
        smoothstep(.49,.8,a)*.66*smoothstep(.01,.16,d.y));
  c+=mix(vec3(1.,.64,.28),vec3(1.),daylight)*(pow(s,10.)*.38+pow(s,300.)*.67+smoothstep(.99942,.99962,s)*3.);
  gl_FragColor=vec4(c,1.);
#include <colorspace_fragment>
}`,
  }),
)
scene.add(sky)
const sh = Reflector.ReflectorShader
const water = new Reflector(new T.PlaneGeometry(4300, 4300), {
  textureWidth: mobile ? 320 : 512,
  textureHeight: mobile ? 192 : 320,
  multisample: 0,
  clipBias: 0.001,
  shader: {
    ...sh,
    uniforms: {
      ...sh.uniforms,
      heading: { value: 0 },
      daylight: { value: 0 },
      wake: { value: 0 },
      clock: { value: 0 },
      mist: { value: 0.012 },
      boat: { value: V() },
    },
    vertexShader:
      'varying vec3 pos;\n' +
      sh.vertexShader.replace(
        'vUv =',
        'pos=(modelMatrix*vec4(position,1.)).xyz; vUv =',
      ),
    fragmentShader: `
uniform sampler2D tDiffuse;uniform float clock,mist,heading,daylight,wake;uniform vec3 boat;varying vec3 pos;varying vec4 vUv;
void main(){vec2 p=pos.xz;float t=clock;float dist=length(cameraPosition-pos);float a=sin(p.x*4.+p.y*9.+t+sin(p.x*3.))+sin(17.*p.y-1.7*t+sin(p.x*6.+t))+sin(p.x*2.-p.y*3.+t);
vec2 local=mat2(cos(heading),sin(heading),-sin(heading),cos(heading))*(p-boat.xz);
if(abs(local.y)<1.94 && abs(local.x)<.333*(1.-pow(abs(local.y)/2.34,2.65)))discard;
float r=length(p-boat.xz);float ripple=sin(r*12.-t*5.)*exp(-.32*r)*boat.y;
float trail=local.y*sign(wake);
float arm=abs(local.x)-(.25+.29*trail);
float kelvin=sin(arm*16.+.7*sin(trail*2.-t))*exp(-abs(arm)*2.8)
   *smoothstep(-.3,1.,trail)*(1.-smoothstep(1.,12.,trail))*abs(wake);
ripple+=kelvin*.85;
a+=daylight*.45*sin(p.x*2.8+p.y*3.2+t*1.15);
vec2 uv=vUv.xy/vUv.w+vec2(sin(a+t)*.002,a*.004+ripple*.016)*min(1.,16./dist);
vec3 refl=texture2D(tDiffuse,uv).rgb;
float f=pow(1.-abs(normalize(cameraPosition-pos).y),3.);
float river=1.-smoothstep(63.,114.,abs(p.x+66.));
vec3 depth=mix(vec3(.016,.051,.04),vec3(.14,.09,.044),river);
depth=mix(depth,vec3(.025,.129,.16),max(daylight,smoothstep(385.,615.,p.y)));
vec3 c=mix(depth,refl,.29+.65*f);
c+=vec3(.24,.29,.26)*max(kelvin,0.);c+=vec3(.028,.024,.018)*(a*.24+ripple*1.6);
c+=vec3(1.,.8,.46)*pow(max(0.,dot(normalize(pos-cameraPosition),normalize(vec3(.34,-mix(.16,1.24,daylight),-1.)))),110.)*smoothstep(1.2,2.95,a);
gl_FragColor=vec4(mix(c,mix(vec3(.815,.57,.355),vec3(.63,.76,.79),daylight),1.-exp(-mist*mist*dist*dist)),1.);
#include <colorspace_fragment>
}`,
  },
})
water.rotation.x = -PI / 2
scene.add(water)
const mats = {},
  geo = {
    reed: new T.ConeGeometry(0.5, 1, 3, 1, true),
    box: new T.BoxGeometry(),
    ball: new T.SphereGeometry(0.5, 9, 7),
    bud: new T.IcosahedronGeometry(0.5, 0),
    log: new T.CylinderGeometry(0.5, 0.5, 1, 8),
    cone: new T.CylinderGeometry(0.03, 0.5, 1, 5, 1, true),
    flute: new T.CylinderGeometry(0.27, 0.5, 1, 6, 1, true),
  }
const mat = (c) => (mats[c] ??= new T.MeshLambertMaterial({ color: c }))
function group(p = scene, x = 0, y = 0, z = 0) {
  let g = new T.Group()
  p.add(g)
  g.position.set(x, y, z)
  return g
}
function part(g, k, c, x, y, z, w, h, d, rx = 0, ry = 0, rz = 0) {
  let o = new T.Mesh(geo[k], mat(c))
  o.position.set(x, y, z)
  o.scale.set(w, h, d)
  o.rotation.set(rx, ry, rz)
  g.add(o)
  return o
}
const dummy = new T.Object3D(),
  batches = new Map(),
  color = new T.Color(),
  up = V(0, 1, 0),
  shared = mat(0xffffff)
// Batch static objects by geometry and cell to avoid long-distance draw calls.
let layer = group(),
  blocks = [],
  tiles = []
function put(k, c, x, y, z, w, h, d, rx = 0, ry = 0, rz = 0, q = null) {
  let id = k + ':' + floor(x / 40) + ':' + floor(z / 40)
  if (!batches.has(id)) batches.set(id, { k, values: [] })
  dummy.position.set(x, y, z)
  dummy.scale.set(w, h, d)
  if (q) dummy.quaternion.copy(q)
  else dummy.rotation.set(rx, ry, rz)
  dummy.updateMatrix()
  batches.get(id).values.push([dummy.matrix.clone(), color.set(c).clone()])
}
function flush() {
  for (const { k, values } of batches.values()) {
    let o = new T.InstancedMesh(geo[k], shared, values.length)
    values.forEach(([m, c], i) => {
      o.setMatrixAt(i, m)
      o.setColorAt(i, c)
    })
    o.computeBoundingSphere()
    layer.add(o)
    tiles.push(o)
  }
  batches.clear()
}
function beam(a, b, r, c, k = 'log') {
  let v = b.clone().sub(a),
    p = a.clone().lerp(b, 0.5)
  put(
    k,
    c,
    ...p.toArray(),
    r,
    v.length(),
    r,
    0,
    0,
    0,
    new T.Quaternion().setFromUnitVectors(up, v.normalize()),
  )
}
const box = (...a) => put('box', ...a)
function stop(x, z, w, d, h) {
  blocks.push({ x, z, w: w / 2, d: d / 2, h, layer })
}
const channel = (z) => 324 + 16 * sin(z * 0.033) + 9 * sin(z * 0.064),
  shore = (z) => -7 + 12 * sin(z * 0.008),
  isle = (x, z) => hypot((x + 228) * 0.36, z - 665)
function ground(x, z) {
  let coast = 418 + 28 * sin(x * 0.042) + 12 * sin(x * 0.094)
  let riv = shore(z),
    east = min(x - riv, coast - z),
    west = min(riv - x - 121, coast - 205 - z)
  let h = clamp(max(east, west) * 0.21, -2, 1.35)
  if (x > 174 && z > -360) {
    let n =
      0.48 +
      0.64 * sin(0.077 * x + 0.09 * z) +
      0.52 * sin(0.14 * x - 0.05 * z) +
      0.23 * sin(x * 0.26 + z * 0.12)
    let creek = abs(x - channel(z)) - (10 + 2 * sin(z * 0.09))
    let bank = min(
      clamp((creek - 1) * 0.25, -1.5, 1.15),
      0.83 + min(0, (creek - 8) * -0.19) + n * 0.35,
    )
    let swamp = max(bank, min(n - 0.62, (creek - 7) * 0.13))
    h = min(
      h,
      max(
        swamp,
        (196 - x) * 0.09,
        (-344 - z) * 0.1,
        min(1, (14 - hypot(x - (channel(-115) - 20), z + 115)) * 0.32),
      ),
    )
  }
  if (z > 196 && x < -120)
    h = max(
      h,
      min(
        (590 - z) * 0.05,
        (z - 196) * 0.1,
        (-136 - x) * 0.07,
        0.49 * sin(x * 0.057 + z * 0.021) + 0.37 * cos(z * 0.083) - 0.17,
      ),
    )
  if (x > 370 && z < 220) {
    let edge = 411 + 12 * sin(z * 0.063) + 17 * sin(z * 0.025)
    h = min(h, max((edge - x) * 0.09, (z - 197) * 0.15))
  }
  if (z > 580)
    h = max(h, min(1.1, (43 - isle(x, z) + 2 * sin(x * 0.16)) * 0.23))
  if (x > 0 && x < 180 && abs(z - 9) < 5) h = min(h, abs(z - 9) * 0.56 - 0.77)
  return h
}
const groundTex = document.createElement('canvas')
groundTex.width = groundTex.height = 256
let gc = groundTex.getContext('2d'),
  pixels = gc.createImageData(256, 256)
for (let i = 0; i < 65536; i++) {
  let x = i % 256,
    y = floor(i / 256),
    l =
      226 +
      sin(x * 0.098 + cos(y * 0.147)) * 6 +
      cos(y * 0.22 + x * 0.17) * 5 +
      Math.random() * 35 -
      17
  pixels.data.set([l, l, l, 255], i * 4)
}
gc.putImageData(pixels, 0, 0)
let soil = new T.CanvasTexture(groundTex)
soil.wrapS = soil.wrapT = T.RepeatWrapping
soil.repeat.set(13, 13)
function terrain(x0, z0, w, d, step) {
  let nx = Math.round(w / step),
    nz = Math.round(d / step),
    g = new T.PlaneGeometry(w, d, nx, nz)
  g.rotateX(-PI / 2)
  let p = g.attributes.position,
    cs = []
  for (let i = 0; i < p.count; i++) {
    let x = x0 + w / 2 + p.getX(i),
      z = z0 + d / 2 + p.getZ(i),
      h = ground(x, z)
    p.setXYZ(i, x, h, z)
    let c = new T.Color(
      z > 580
        ? 0xbda273
        : h < 0.36
          ? 0x625139
          : x > 190
            ? 0x696035
            : z < -350
              ? 0x998360
              : 0x87804a,
    )
    c.multiplyScalar(R(0.73, 1.12) + 0.09 * sin(0.33 * x + 0.08 * z))
    cs.push(...c.toArray())
  }
  g.setAttribute('color', new T.Float32BufferAttribute(cs, 3))
  g.computeVertexNormals()
  let m = new T.Mesh(
    g,
    new T.MeshLambertMaterial({ vertexColors: true, map: soil }),
  )
  scene.add(m)
  m.geometry.computeBoundingSphere()
  m.boundingSphere = m.geometry.boundingSphere
  tiles.push(m)
}
for (let i = -5; i < 6; i++)
  for (let j = -6; j < 7; j++)
    terrain(
      i * 128,
      j * 128,
      128,
      128,
      (i == 2 && j >= -3 && j < 3) || (j === 0 && i >= 0 && i < 2) ? 1 : 3.2,
    )
function tree(x, z, oak = false, rich = false) {
  let y = ground(x, z) - 0.38,
    h = R(8, 19),
    r = R(0.48, 1.18),
    bark = pick([0x49372c, 0x524639, 0x584337, 0x45372f]),
    a = V(x, y, z),
    b = V(x + R(-1, 1), y + h * 0.63, z + R(-1, 1))
  stop(x, z, 1.7 * r, 1.7 * r, h)
  put('flute', bark, x, y + 1.72, z, 2 * r, 3.65, 2 * r)
  beam(a, b, r, bark, 'flute')
  if (rich)
    for (let j = 0; j < 9; j++) {
      let t = (tau * j) / 9
      beam(
        V(x + cos(t) * r * 1.55, y + 0.05, z + sin(t) * r * 1.55),
        V(x, y + R(2, 3.9), z),
        r * 0.52,
        bark,
        'flute',
      )
      put(
        'cone',
        bark,
        x + cos(t) * r * 2,
        y + 0.42,
        z + sin(t) * r * 2,
        R(0.12, 0.43),
        R(1, 2.65),
        0.32,
      )
    }
  for (let j = 0; j < (rich ? 8 : 5); j++) {
    let t = j * 2.4 + x,
      f = R(0.16, 0.32) * h * (oak ? 1.45 : 1),
      p = a.clone().lerp(b, R(0.46, 1)),
      q = p.clone().add(V(f * cos(t), R(0.07, 0.23) * h, f * sin(t))),
      v = q.clone().add(V(cos(t + 0.4) * 1.44, R(1, 3), sin(t + 0.4) * 1.44))
    beam(p, q, r * 0.39, bark, 'flute')
    beam(q, v, r * 0.24, bark, 'cone')
    if (oak)
      put(
        'bud',
        pick([0x41492b, 0x42492c, 0x595f31, 0x343f27]),
        v.x,
        v.y,
        v.z,
        f * 1.75,
        3.75,
        6.3,
      )
    if (rich) {
      for (let k = 0; k < 4; k++) {
        let u = q.clone().lerp(v, k * 0.24)
        beam(
          u,
          u.clone().add(V(R(-1, 1), R(0.6, 1.8), R(-1, 1))),
          0.07,
          bark,
          'cone',
        )
      }
    }
    if (j % 2 == 0 || oak)
      for (let k = 0; k < (rich ? 8 : 2); k++) {
        let u = p.clone().lerp(q, rand()),
          l = R(0.75, 3.5)
        put(
          'reed',
          pick([0x797857, 0x8a8867, 0x74785d]),
          u.x,
          u.y - l * 0.44,
          u.z,
          R(0.055, 0.24),
          l,
          0.095,
          PI + 0.055,
          0,
          0.045,
        )
      }
  }
}
function reeds(x, z, n = 7) {
  let y = ground(x, z) - 0.15
  for (let i = 0; i < n; i++) {
    let h = R(0.4, 1.53)
    put(
      'reed',
      pick([0x8d803f, 0xa18a50, 0x7b743f, 0x5c632e]),
      x + R(-0.4, 0.4),
      y + h * 0.42,
      z + R(-0.4, 0.4),
      0.085,
      h,
      0.07,
      R(-0.54, 0.54),
      0,
      R(-0.45, 0.45),
    )
  }
}
for (let i = 0; i < 1450; i++) {
  let x = R(179, 564),
    z = R(-345, 396),
    d = abs(x - channel(z))
  if (x > 390 && z < 215) continue
  if (d < 13 || hypot(x - 310, z + 100) < 14) continue
  tree(x, z, ground(x, z) > 0.45 && rand() < 0.42, d < 33 && abs(z + 85) < 152)
}
for (let z = -255; z < 260; z += 2)
  for (let dir of [-1, 1]) {
    let x = channel(z) + dir * R(10, 16)
    if (ground(x, z) > -0.47) reeds(x, z)
  }
for (let i = 0; i < 4500; i++) {
  let x = R(-515, 504),
    z = R(-430, 711),
    y = ground(x, z)
  if (y > -0.2 && y < 0.79) reeds(x, z, 5)
  if (y > 1 && z < 165 && x < -167 && rand() < 0.32) tree(x, z, true)
}
for (let i = 0; i < 100; i++) tree(R(30, 180), R(-327, -171), true)
for (let j = 0; j < 45; j++) tree(R(10, 168), R(302, 376), true)
const pine = 0x644533,
  plank = 0x986b43,
  cream = 0xdac499,
  iron = 0x292c2a
function house(x, z, w, d, h, c, base = 1.34, deluxe = false) {
  let mid = base + h * 0.5,
    roof = pick([0x663527, 0x654738, 0x7e4931, 0x413b33])
  box(c, x, mid, z, w, h, d)
  stop(x, z, w, d, h + base + 2)
  for (let a of [-1, 1]) {
    box(
      roof,
      x,
      base + h + d * 0.146,
      z + a * d * 0.27,
      w + 0.9,
      0.24,
      d * 0.66,
      a * 0.52,
    )
    for (let i = -1; i <= 1; i++) {
      let l = x + i * w * 0.32,
        k = z + a * (d / 2 + 0.04)
      box(i ? 0x223333 : pine, l, base + 1.32, k, 1.26, i ? 1.54 : 2.65, 0.16)
      if (i)
        for (let v of [-1, 1])
          box(0x315047, l + v * 0.84, base + 1.32, k, 0.47, 1.65, 0.19)
      if (h > 5) box(0x28413c, l, base + 4.62, k, 1.25, 1.86, 0.16)
    }
    for (let i of [-1, 1])
      box(
        0x34463e,
        x + a * (w * 0.5 + 0.03),
        mid,
        z + i * d * 0.25,
        0.14,
        1.56,
        1.26,
      )
    if (deluxe || h > 5) {
      box(pine, x, base + h * 0.5, z + a * (d / 2 + 0.78), w + 0.1, 0.19, 1.58)
      for (let i = -2; i <= 2; i++)
        box(
          cream,
          x + i * w * 0.242,
          mid,
          z + a * (d * 0.5 + 1.43),
          0.19,
          h,
          0.19,
        )
      box(pine, x, base + h * 0.5 + 1, z + a * (d * 0.5 + 1.45), w, 0.1, 0.12)
    }
  }
  box(0x8d5743, x + w * 0.32, base + h + 0.96, z - 0.32, 0.96, 3.3, 0.83)
}
function pier(x, z, w, d, y) {
  for (let i = 0; i < d; i += 0.46)
    box(i % 2 < 1 ? plank : pine, x, y, z - d / 2 + i, w, 0.19, 0.43)
  for (let i = -d / 2; i <= d / 2; i += 3)
    for (let a of [-1, 1])
      put('log', pine, x + a * w * 0.47, y - 0.8, z + i, 0.24, 2.64, 0.24)
  stop(x, z, w, d, y + 0.1)
}
// Preserve the placement of later landmarks when refining bank detail.
const savedSeed = seed
for (let i = 0; i < 850; i++) {
  let z = R(-160, 8),
    x = channel(z) + pick([-1, 1]) * R(10, 20)
  if (ground(x, z) > 0.01 && ground(x, z) < 0.45) reeds(x, z, 6)
}
seed = savedSeed
let cabinX = channel(-115) - 20
house(cabinX, -115, 8, 6, 3.75, pine, 1, true)
pier(cabinX + 6, -111, 2.6, 12, 0.83)
for (let i = 0; i < 17; i++)
  box(plank, cabinX, 0.41, -108.3 + i * 0.61, 0.12, 2, 0.12)
function ship(x, z, scale = 1) {
  let h = scale
  put('ball', 0x492a19, x, 0.58 * h, z, 5 * h, 4 * h, 21 * h)
  box(pine, x, 1.89 * h, z, 3.8 * h, 0.3, 14 * h)
  for (let i of [-1, 1]) {
    let l = z + i * 4 * h
    put('log', pine, x, 7 * h, l, 0.27 * h, 14 * h, 0.27 * h)
    box(cream, x, 8 * h, l + 2.1 * h, 0.11, 7 * h, 4.18 * h, -0.085)
    for (let k of [4.5, 11.6]) box(pine, x, k * h, l + 2 * h, 0.18, 0.15, 5 * h)
    beam(V(x, 13 * h, l), V(x, 2 * h, z + 9 * h * i), 0.052, pine)
    box(0x872e23, x, 13.6 * h, l + 1 * h, 0.08, 0.87 * h, 2 * h)
  }
  stop(x, z, 5 * h, 20 * h, 14 * h)
}
// Place d'Armes and wharves
for (let ix = 0; ix < 7; ix++)
  for (let iz = -4; iz <= 4; iz++) {
    if (ix < 3 && abs(iz) < 2) continue
    let x = 24 + ix * 30,
      z = -470 + iz * 29
    for (let a of [-1, 1])
      house(
        x + a * 6.1,
        z,
        11,
        14,
        pick([3.65, 6.66, 7.2]),
        pick([0xe7cba2, 0xbc8363, 0xc5aa73, 0x996859, 0xd9b796, 0xbcad8b]),
      )
  }
box(0xd1b486, 46, 1.37, -470, 60, 0.07, 63)
for (let z of [-498, -442]) house(78, z, 17, 19, 7, cream, 1.35, true)
box(cream, 84, 7, -470, 26, 11.4, 19)
stop(84, -470, 26, 19, 24)
for (let a of [-1, 1]) {
  box(0x534136, 84, 14.65, -470 + a * 5, 27, 0.45, 12, a * 0.43)
  box(0xe8d6aa, 71, 10, -470 + a * 8, 5.1, 17, 5.1)
  put('cone', 0x574433, 71, 20.55, -470 + a * 8, 6, 4.4, 6)
  box(iron, 68.39, 14, -470 + a * 8, 0.15, 3, 1.7)
  box(0x56342a, 70.9, 4.15, -470 + a * 5, 0.36, 5, 2.4)
}
box(pine, 70.9, 4.5, -470, 0.45, 6.3, 3.8)
box(iron, 71, 16, -470, 0.23, 4, 0.24)
box(iron, 71, 16.7, -470, 0.23, 0.21, 2.45)
for (let j of [-8, -5, -2, 2, 5, 8]) {
  box(0xe7d3ab, 68.17, 6.57, -470 + j, 0.58, 10.96, 0.55)
  box(0xf5e4bf, 68.16, 11.9, -470 + j, 0.97, 0.53, 0.92)
}
for (let j of [-1, 0, 1]) {
  let k = -470 + j * 4.74
  box(0x452e26, 68.06, 3.9, k, 0.32, 5, 2.32)
  put('log', 0x452e26, 68.06, 6.4, k, 2.32, 0.3, 2.32, 0, 0, 1.571)
  box(0x775338, 67.87, 3.7, k, 0.14, 4.42, 0.075)
  box(0x334443, 68.12, 9.41, k, 0.32, 2.33, 1.48)
}
for (let h of [1.58, 7.6, 12.26]) box(0xffebc4, 68.21, h, -470, 1, 0.34, 21)
box(cream, 69.66, 6.57, -470, 2.97, 11, 12)
for (let z = -576; z <= -365; z += 34) {
  pier(shore(z) - 2, z, 10, 23, 1.15)
  ship(shore(z) - 14, z, 1.05)
}
for (let i = 0; i < 17; i++) {
  let z = -510 + i * 5
  box(pine, 18, 2, z, 3, 1.3, 2.8)
  box(i % 2 ? cream : 0xa55737, 18, 4, z, 4.8, 0.17, 3.9, 0, 0, 0.14)
  box(pine, 18, 2.61, z, 0.1, 3, 0.14)
}
for (let z of [-495, -445])
  for (let i = 0; i < 4; i++) tree(30 + i * 10, z, true)
house(50, -74, 18, 12, 6.2, cream, 1.35, true)
for (let x = 24; x < 165; x += 4)
  for (let z = 45; z < 290; z += 45) box(0x746442, x, 1.36, z, 0.43, 0.052, 42)
for (let i = 0; i < 35; i++)
  put(
    'bud',
    0x524032,
    R(15, 45),
    1.65,
    R(77, 99),
    R(0.5, 4),
    R(0.4, 1.6),
    R(1, 3),
  )
flush()
let sept = (layer = group())
for (let i = -3; i <= 3; i++)
  house(-228 + i * 18, 673, 11, 8, 3.6, pick([pine, plank, 0x70503a]), 1.06)
for (let i = -2; i <= 2; i++) {
  pier(-228 + i * 24, 625, 3, 39, 0.9)
  ship(-235 + i * 24, 604, 0.87)
  for (let j = 0; j < 10; j++) {
    let x = -228 + i * 24 + R(-6, 6),
      z = R(642, 656)
    put('log', pine, x, 1.62, z, 0.86, 1.07, 0.86)
    put('log', iron, x, 1.9, z, 0.9, 0.09, 0.9)
  }
}
flush()
let jan = (layer = group())
for (let i = -3; i <= 3; i++) {
  box(0x584333, -228 + i * 18, 1.17, 673, 11, 0.2, 8)
  for (let j of [-1, 1])
    box(pine, -228 + i * 18 + 5 * j, 1.87, 676, 0.23, 1.8, 0.24)
}
for (let x = 0; x < 188; x += 2) {
  put('bud', pick([0x675038, 0x71583c, 0x7c6143]), x, 1.66, 3.3, 5, 3.55, 6)
  if (x % 8 === 0) stop(x, 3.3, 8, 4.6, 3.17)
}
for (let z of [-44, -56, -68])
  for (let x = 101; x < 161; x += 8)
    box(cream, x, 2.38, z, 4, 4, 4, 0, 0, 0.785)
for (let x = -216; x < -143; x += 2)
  put('bud', 0x725236, x, 1.6, -24, 5, 2.74, 5)
for (let i = 0; i < 8; i++) {
  let x = [8, 22, 37, 43, 73, 99, 126, 156][i]
  box(pine, x, 3.24, 2, 2.34, 0.47, 2.4)
  put('log', iron, x, 3.85, 3.61, 0.5, 3.79, 0.5, 1.48)
  for (let a of [-1, 1])
    put('log', pine, x + a, 3.45, 2, 0.98, 0.25, 0.98, 0, 0, 1.57)
}
for (let i = 0; i < 5; i++) ship(-80 + i * 11, 206 + i * 22, 0.44)
flush()
const navy = 0x273449,
  red = 0xac3121,
  skin = 0xb27650,
  boot = 0x32241e
function figure(x, z, y, c, skinColor, hat = boot, skirt = false) {
  put('ball', c, x, y + 1.18, z, 0.503, 0.747, 0.35)
  put('ball', skinColor, x, y + 1.667, z, 0.31, 0.365, 0.32)
  put('log', hat, x, y + 1.855, z, 0.507, 0.046, 0.507)
  put('log', hat, x, y + 1.917, z, 0.303, 0.133, 0.303)
  box(pine, x, y + 1, z, 0.49, 0.079, 0.366)
  if (skirt) put('flute', c, x, y + 0.534, z, 0.82, 1, 0.71)
  for (let sign of [-1, 1]) {
    put(
      'log',
      c,
      x + sign * 0.255,
      y + 1.207,
      z,
      0.139,
      0.46,
      0.132,
      0,
      0,
      sign * 0.13,
    )
    put('ball', skinColor, x + sign * 0.293, y + 0.93, z, 0.128, 0.174, 0.123)
    if (!skirt) {
      box(0x644835, x + sign * 0.115, y + 0.59, z, 0.182, 0.782, 0.23)
      box(boot, x + sign * 0.11, y + 0.2, z, 0.168, 0.39, 0.206)
    }
  }
  put('log', 0x716046, x - 0.09, y + 0.021, z, 0.86, 0.025, 0.47)
}
layer = sept
figure(-227, 651, 1.1, navy, skin)
figure(-225, 650, 1.1, navy, skin)
figure(-227, 649, 1.1, 0x604236, skin)
for (let i = 0; i < 12; i++)
  figure(
    -269 + 7 * i,
    661 + sin(i * 9) * 3,
    1.1,
    i % 2 ? 0x6a4936 : 0x405046,
    i % 3 ? skin : 0x744330,
  )
flush()
let people = (layer = group())
for (let i = 0; i < 82; i++) {
  let x = R(20, 65),
    z = R(-493, -447)
  if (abs(z + 470) < 4) continue
  figure(
    x,
    z,
    1.418,
    pick([pine, cream, navy, 0x637152, 0x864739]),
    pick([skin, 0x724230, 0x55382d]),
    i % 3 ? boot : cream,
    i % 3 === 0,
  )
}
flush()
let man = group(),
  body = group(man, 0, 0.88, 0),
  legs = [],
  arms = []
function piece(g, k, c, ...args) {
  return part(g, k, c, ...args)
}
piece(body, 'ball', 0x304245, 0, 0.31, 0, 0.51, 0.77, 0.34)
piece(body, 'flute', 0x304245, 0, 0.085, 0, 0.56, 0.44, 0.414)
piece(body, 'log', 0x92352a, 0, 0.175, 0, 0.491, 0.115, 0.37)
piece(body, 'box', 0x5d3821, 0, 0.399, 0, 0.068, 0.646, 0.335, 0, 0, -0.641)
piece(body, 'box', pine, -0.206, 0.102, 0.111, 0.226, 0.244, 0.164)
piece(body, 'ball', cream, 0, 0.642, 0, 0.302, 0.132, 0.286)
piece(body, 'ball', skin, 0, 0.782, -0.025, 0.279, 0.361, 0.316)
piece(body, 'ball', boot, 0, 0.801, 0.058, 0.315, 0.325, 0.255)
piece(body, 'ball', boot, 0, 0.697, -0.078, 0.257, 0.207, 0.266)
piece(body, 'bud', skin, 0, 0.786, -0.183, 0.073, 0.09, 0.079)
piece(body, 'log', 0x413125, 0, 0.921, 0, 0.566, 0.028, 0.505)
piece(body, 'flute', 0x413125, 0, 1, 0, 0.374, 0.178, 0.356)
piece(body, 'log', 0x211d19, 0, 0.953, 0, 0.343, 0.041, 0.334)
for (let a of [-1, 1]) {
  piece(body, 'ball', iron, 0.056 * a, 0.812, -0.167, 0.026, 0.018, 0.018)
  let l = group(body, a * 0.114, 0, 0)
  legs.push(l)
  piece(l, 'log', 0x7b654b, 0, -0.205, 0, 0.188, 0.433, 0.183)
  let shin = group(l, 0, -0.414, 0)
  l.shin = shin
  piece(shin, 'log', boot, 0, -0.21, 0, 0.149, 0.401, 0.15)
  piece(shin, 'ball', boot, 0, -0.406, -0.055, 0.161, 0.14, 0.283)
  let arm = group(body, a * 0.233, 0.568, 0)
  arms.push(arm)
  piece(arm, 'ball', 0x36494c, 0, -0.139, 0, 0.166, 0.439, 0.176)
  piece(arm, 'log', cream, 0, -0.397, -0.083, 0.116, 0.285, 0.135, 0.59)
  piece(arm, 'ball', skin, 0, -0.543, -0.179, 0.114, 0.156, 0.131)
}
function load(code) {
  return new GLTFLoader().parseAsync(
    Uint8Array.from(atob(code), (c) => c.charCodeAt(0)).buffer,
    '',
  )
}
let boat = group(),
  bird = group(),
  paddle = group(man),
  mixer
async function assets() {
  let [h, p, b, tree, shipModel] = await Promise.all([
    load(hull),
    load(blade),
    load(heron),
    load(cypress),
    load(gunboat),
  ])
  const originalLayer = layer
  layer = dec
  renderLake = createLake(dec, shipModel.scene, tex, stop, noise)
  layer = originalLayer
  for (let [z, a] of [
    [-56, -1],
    [-60, 1],
    [-77, -1],
    [-88, 1],
    [-104, 1],
    [-128, -1],
    [-138, 1],
    [-40, 1],
    [-25, -1],
    [3, 1],
    [24, -1],
    [45, 1],
    [70, -1],
    [90, 1],
  ]) {
    let x = channel(z) + a * (11 + 2 * sin(z * 0.09))
    let model = tree.scene.clone()
    model.position.set(x, ground(x, z) - 0.1, z)
    model.rotation.y = z
    model.scale.setScalar(0.88 + sin(z) * 0.18)
    scene.add(model)
    model.boundingSphere = new T.Sphere(V(0, 7, 0), 11)
    model.userData.hero = true
    tiles.push(model)
    stop(x, z, 1.9, 1.9, 14)
  }
  for (let [item, parent] of [
    [h, boat],
    [p, paddle],
    [b, bird],
  ]) {
    parent.add(item.scene)
    item.scene.rotation.y = PI / 2
  }
  mixer = new T.AnimationMixer(b.scene)
  mixer.clipAction(b.animations[0]).play()
}
layer = jan
for (let i = 0; i < 14; i++) {
  let x = 78 + sin(i * 9) * 41,
    z = 259 + floor(i / 7) * 19
  box(0xafa384, x, 2.51, z, 3.31, 3.31, 4.7, 0, 0, 0.785)
}
flush()
const dec = group()
let lake = false, lakeClock = 0, renderLake, angleIndex = 0, labels = true
const views = [
  [399, -58, 70, .59, .59, 'The line'],
  [442, -126, 9, .76, .246, 'Flagship'],
  [519, -164, 19, -1.92, .29, 'British boats'],
  [426, -181, 12, .68, .31, 'No. 23'],
]
function lakeFight(dt) {
  if (playing) lakeClock = min(120, lakeClock + dt * rate)
  renderLake(lakeClock, cam.position, playing, labels)
  const {index,time} = lakeTime(lakeClock)
  $('phase').textContent = episodes[index][1]
  $('context').textContent = episodes[index][2]
  $('stamp').textContent = time
  $('time').value = lakeClock
  $('play').textContent = lakeClock >= 120 ? 'Restart' : playing ? 'Pause' : 'Play'
  if (+$('moment').value !== index) $('moment').value = index
  $('vantage').textContent = 'View · '+views[(angleIndex+1)%views.length][5]
}
$('moment').innerHTML = episodes.map(([m,title],i)=>
  `<option value="${i}">${lakeTime(m*120/130).time} · ${title}</option>`).join('')
$('moment').onchange = e => {
  lakeClock = episodes[+e.target.value][0] * 120 / 130
  playing = false
  e.target.blur()
}
$('vantage').onclick = () => {
  angleIndex = (angleIndex+1)%views.length
  const [x,z,y,heading,tilt] = views[angleIndex]
  clear()
  switchMode('fly')
  pos.set(x,y,z)
  view = angleIndex !== 0
  yaw = heading
  pitch = tilt
  distance = 1
  update(0,true)
}
$('labels').onclick = () => {
  labels = !labels
  $('labels').textContent = labels ? 'Hide IDs' : 'Show IDs'
}
layer = jan
let formations = []
function company(x, z, n, rows, coat, dir, type, travel = 0, shift = 0) {
  let g = group(jan, x, 0, z),
    strides = []
  for (let j = 0; j < rows; j++)
    for (let i = 0; i < n; i++) {
      let a = (i - (n - 1) / 2) * 1.24 + R(-0.09, 0.09),
        b = (j - (rows - 1) / 2) * 1.48 + R(-0.1, 0.1),
        t = coat || pick([navy, 0x604836, 0x7b6548, 0x434639]),
        face = pick([0xa37356, 0xc18c62, 0x805237, 0x674533])
      box(t, a, 1.23, b, 0.476, 0.729, 0.34)
      for (let dirArm of [-1, 1]) {
        box(
          t,
          a + 0.264 * dirArm,
          1.316,
          b + 0.073 * dir,
          0.142,
          0.437,
          0.152,
          -dir * 0.52,
        )
        put(
          'bud',
          face,
          a + 0.267 * dirArm,
          1.145,
          b + 0.207 * dir,
          0.146,
          0.146,
          0.146,
        )
      }
      box(iron, a, 0.952, b, 0.49, 0.075, 0.369)
      box(cream, a, 1.18, b, 0.065, 0.775, 0.38, 0, 0, -0.48)
      box(iron, a, 1.857, b + dir * 0.15, 0.334, 0.045, 0.21)
      put('log', 0x635437, a, 0.018, b, 0.83, 0.019, 0.48)
      box(cream, a, 1.18, b, 0.065, 0.775, 0.38, 0, 0, 0.48)
      put('log', face, a, 1.73, b, 0.28, 0.324, 0.28)
      put('log', iron, a, 1.988, b, 0.355, 0.316, 0.355)
      for (let k of [-1, 1]) {
        if (type) strides.push([a + 0.121 * k, b, k])
        else
          box(0x746855, a + 0.121 * k, 0.447, b, 0.183, 0.89, 0.222, k * 0.14)
      }
      box(
        boot,
        a + 0.31,
        1.5,
        b + dir * 0.32,
        0.065,
        1.78,
        0.069,
        dir * (coat === red ? 0.45 : 1.57),
      )
    }
  layer = g
  flush()
  layer = jan
  let lower = null
  if (type) {
    lower = new T.InstancedMesh(
      geo.box,
      mat(coat === red ? 0xaaa18f : 0x736656),
      strides.length,
    )
    lower.frustumCulled = false
    g.add(lower)
  }
  formations.push({ g, x, z, type, travel, shift, lower, strides })
}
company(133, 158, 19, 5, red, -1, 1, 140, 12)
company(104, 187, 15, 4, red, -1, 1, 147, 15)
company(34, 142, 14, 4, red, -1, 2, 121, -21)
company(40, 201, 16, 4, red, -1, 3, 128, 65)
company(-166, 159, 17, 4, red, -1, 4, 239, -11)
company(-181, -29, 24, 2, navy, 1, 5, -84, -24)
box(0x70573b, 90, 1.69, 0.23, 177, 0.68, 3.65)
layer = jan
flush()
for (let x = 12; x <= 172; x += 20)
  company(x, 0.7, 14, 2, x < 80 ? navy : 0, 1, 0)

const flock = []
for (let i = 0; i < 9; i++) {
  let g = group(),
    wings = []
  part(g, 'ball', 0x343739, 0, 0, 0, 0.136, 0.15, 0.54)
  part(g, 'cone', 0x604733, 0, 0.03, -0.293, 0.114, 0.26, 0.12, -PI / 2)
  for (let a of [-1, 1]) {
    let wing = group(g)
    wings.push(wing)
    part(wing, 'ball', 0x414748, a * 0.254, 0, 0, 0.57, 0.059, 0.266)
    part(
      wing,
      'bud',
      0x282f30,
      a * 0.547,
      -0.064,
      0.04,
      0.426,
      0.073,
      0.228,
      0,
      0,
      -a * 0.37,
    )
  }
  flock.push({ g, wings })
}
let t = 0,
  btime = 0,
  playing = true,
  rate = 1,
  summer = false,
  burst = -1
let audio,
  enabled = false,
  nextAmbience = 0
function callBird() {
  if (!audio || !enabled) return
  for (let j = 0; j < 3; j++) {
    let o = audio.createOscillator(),
      g = audio.createGain(),
      a = audio.currentTime + j * 0.16
    o.frequency.setValueAtTime(1790 - j * 65, a)
    o.frequency.exponentialRampToValueAtTime(2240 - j * 110, a + 0.068)
    g.gain.setValueAtTime(0.0001, a)
    g.gain.exponentialRampToValueAtTime(0.022, a + 0.027)
    g.gain.exponentialRampToValueAtTime(0.0001, a + 0.12)
    o.connect(g).connect(audio.destination)
    o.start(a)
    o.stop(a + 0.14)
  }
}
function noise(dur, level, hz) {
  if (!enabled || !audio) return
  let n = audio.createBuffer(
      1,
      Math.ceil(audio.sampleRate * dur),
      audio.sampleRate,
    ),
    v = n.getChannelData(0)
  for (let i = 0; i < v.length; i++) v[i] = Math.random() * 2 - 1
  let s = audio.createBufferSource(),
    g = audio.createGain(),
    f = audio.createBiquadFilter()
  s.buffer = n
  f.frequency.value = hz
  s.connect(f)
  f.connect(g)
  g.connect(audio.destination)
  g.gain.value = level
  g.gain.exponentialRampToValueAtTime(0.0001, audio.currentTime + dur)
  s.start()
}
$('sound').onclick = () => {
  audio ??= new AudioContext()
  audio.resume()
  enabled = !enabled
  $('sound').textContent = enabled ? 'Sound on' : 'Sound off'
  noise(0.42, 0.23, 870)
}
let smoke = document.createElement('canvas')
smoke.width = 128
smoke.height = 128
let sc = smoke.getContext('2d'),
  grad = sc.createRadialGradient(64, 64, 1, 64, 64, 64)
grad.addColorStop(0, '#fff')
grad.addColorStop(0.5, '#ffffff77')
grad.addColorStop(1, '#fff0')
sc.fillStyle = grad
sc.fillRect(0, 0, 128, 128)
let tex = new T.CanvasTexture(smoke)
const clouds = Array.from({ length: 40 }, (_, i) => {
  let p = new T.Sprite(
    new T.SpriteMaterial({ map: tex, transparent: true, depthWrite: false }),
  )
  jan.add(p)
  return p
})
const ease = (u) => ((u = clamp(u, 0, 1)), u * u * (3 - 2 * u))
// Timeline poses depend on the replay time so seeking backwards reproduces the same formations.
function fight(dt) {
  if (lake) {
    lakeFight(dt)
    return
  }
  if (summer) return
  if (playing) btime = min(120, btime + dt * rate)
  let m = btime
  for (let { g, x, z, type, travel, shift, lower, strides } of formations) {
    let start = [0, 5, 3, 22, 33, 78][type],
      end = [1, 58, 51, 69, 105, 112][type]
    let a = ease((m - start) / (end - start))
    if (type > 0 && type < 4) a -= 0.88 * ease((m - 72) / 44)
    let moving =
      ((m > start && m < end) || (m > 72 && m < 116 && type < 4)) && type > 0
    g.position.set(
      x + shift * a,
      type ? 1.35 + (moving ? 0.044 * sin(m * 12 + type) : 0) : 2.02,
      z - travel * a,
    )
    if (type > 0) {
      g.rotation.y =
        type < 4
          ? PI * ease((m - 70) / 7)
          : type === 5
            ? PI * ease((m - 74) / 6)
            : 0
      if (
        hypot(pos.x - g.position.x, pos.z - g.position.z) >
        min(680, 150 + pos.y * 6)
      ) {
        lower.visible = false
        continue
      }
      lower.visible = true
      strides.forEach(([u, v, k], i) => {
        let r = moving
          ? k * 0.47 * sin(7.5 * m + v * 0.34 + u * 0.12)
          : k * 0.08
        dummy.position.set(u, 0.89 - 0.439 * cos(r), v - 0.439 * sin(r))
        dummy.rotation.set(r, 0, 0)
        dummy.scale.set(0.183, 0.89, 0.222)
        dummy.updateMatrix()
        lower.setMatrixAt(i, dummy.matrix)
      })
      lower.instanceMatrix.needsUpdate = true
    }
  }
  clouds.forEach((p, i) => {
    let n = i % 8,
      u = ((m + 21 - ((i * 1.17) % 7)) % 7) / 7
    p.visible = m > 10 + n && m < 88
    p.position.set(
      [8, 22, 37, 43, 73, 99, 126, 156][n] + u * 7 + sin(i * 9) * 3,
      4 + u * 7,
      6 + u * 9 + cos(i * 17) * 3,
    )
    p.scale.setScalar(2 + u * 18)
    p.material.opacity = (1 - u) * 0.9
    p.material.color.set(u < 0.049 ? 0xff9922 : 0xd9d4bf)
  })
  if (m > 10 && m < 87 && playing && floor(m * 1.42) !== burst) {
    burst = floor(m * 1.42)
    let dist = hypot(pos.x - 90, pos.z)
    if (dist < 405) noise(1.44, 0.9 / (1 + dist * 0.032), burst % 3 ? 490 : 164)
  }
  $('phase').textContent =
    m < 6
      ? 'Dawn · British deployment'
      : m < 37
        ? 'Columns advance'
        : m < 58
          ? 'Assault on Line Jackson'
          : m < 74
            ? 'British attack falters'
            : m < 99
              ? 'East bank retreat'
              : m < 120
                ? 'West bank overrun'
                : 'American victory · east bank'
  $('time').value = m
  $('play').textContent = m === 120 ? 'Restart' : playing ? 'Pause' : 'Play'
}
$('play').onclick = () => {
  if ((lake ? lakeClock : btime) === 120) {
    if (lake) lakeClock = 0
    else btime = 0
    playing = true
  } else playing = !playing
}
$('time').oninput = (e) => {
  if (lake) lakeClock = +e.target.value
  else btime = +e.target.value
  playing = false
}
$('reset').onclick = () => {
  if (lake) lakeClock = 0
  else btime = 0
  playing = true
}
$('speed').onclick = () => {
  rate = rate === 1 ? 2 : rate === 2 ? 0.5 : 1
  $('speed').textContent = rate + '×'
}
// The atlas uses local game coordinates, not survey coordinates.
const sites = [
  [
    'Cypress bayou',
    'Winter · Pirogue',
    channel(-50),
    -50,
    'Paddle upstream through a fictional backwater. The cypress trees are bare in winter. Look for the cabin on the left bank. A pirogue is a narrow dugout boat well suited to these shallow channels.',
  ],
  [
    'Fishing camp',
    'Winter · On foot',
    cabinX + 3,
    -107,
    'Étienne Beausoleil, a fictional Cajun guide, knows these waters. His camp and his transformation into a heron are storytelling devices. The region’s Acadian communities trace their roots to families displaced from eastern Canada.',
  ],
  [
    'New Orleans',
    'January · Place d’Armes',
    33,
    -470,
    'Start at the river market and cross the parade ground toward the cathedral. The Cabildo and Presbytère flank the church. Today this is Jackson Square. The layout here is an interpretation, with a smaller street grid and simplified façades.',
  ],
  [
    'Line Jackson',
    '8 January · East bank',
    65,
    -12,
    'Andrew Jackson’s defenders built a parapet along the Rodriguez Canal between the Mississippi and swamp. Regulars, militia, free men of color, Choctaw allies and Baratarians served in the campaign. Enslaved workers also helped build defenses. Figures represent formations, not individual rosters.',
  ],
  [
    'British approach',
    '8 January · Overhead',
    86,
    239,
    'British columns moved across exposed fields toward the ditch. Gibbs advanced near the swamp and Keane’s men nearer the river. Pakenham was fatally wounded. Watch the movement toward the American left as the east bank assault breaks down.',
  ],
  [
    'West bank',
    '8 January · Overhead',
    -181,
    61,
    'William Thornton’s delayed crossing led to a British success on the opposite bank. His force took American positions, then withdrew after the defeat across the river. The replay shows the initial British success here.',
  ],
  [
    'Grande Terre',
    '3 September · British offer',
    -228,
    658,
    'British officers sought Jean Lafitte’s support, offering money, protection, land and a commission. He asked for time and alerted Louisiana officials. The Baratarians traded smuggled goods and trafficked enslaved people. The camp shown here is conjectural.',
  ],
  [
    'Grande Terre',
    'January · After the raid',
    -228,
    658,
    'U.S. forces raided the Baratarians’ base in September 1814. Some Baratarians later helped defend New Orleans. The scattered remains represent the disruption of the camp. Their actual arrangement is unknown.',
  ],
  [
    'Barataria marsh',
    'Winter · Overhead',
    -288,
    378,
    'Low islands and open channels separate the coast from inland forests. This compressed route suggests the transition between freshwater wetlands and the Gulf. Real Grande Terre lies far south of the city.',
  ],
  [
    'Lake Borgne',
    '14 December · Gunboats',
    views[0][0],
    views[0][1],
    'British rowing boats closed with the American gunboats on December 14, 1814. After a hard fight the British took the flotilla. The lake was an approach to the city through the wetlands. Jones reported 42 heavy boats and three light gigs. The replay shows the 42 heavy craft. Look for Nos. 156 and 163 ahead of the line. The current had pulled them out of position. Red labels indicate capture. The clock follows Jones’s account, with estimated times for the intermediate captures. Boat designs, spacing, steering and crews are illustrative.',
  ],
]
const pos = V(),
  keys = {},
  stick = { x: 0, y: 0 }
let mode = 'boat',
  yaw = 0,
  vel = 0,
  orbit = 0,
  pitch = 0.27,
  distance = 1,
  step = 0,
  view = false,
  goal = -1,
  tid,
  seen = new Set(),
  lift = 0
try {
  seen = new Set(JSON.parse(localStorage.bayouVisits || '[]'))
} catch {}
function mark(i) {
  if (seen.has(i)) return
  seen.add(i)
  if (seen.size === sites.length)
    say('Field journal complete · All ten places visited')
  try {
    localStorage.bayouVisits = JSON.stringify([...seen])
  } catch {}
}
function say(s) {
  $('toast').textContent = s
  $('toast').hidden = false
  clearTimeout(tid)
  tid = setTimeout(() => ($('toast').hidden = true), 3400)
}
function region() {
  if (lake && pos.x > 371) return 9
  if (pos.z > 580) return summer ? 6 : 7
  if (pos.z > 231 && pos.x < -125) return 8
  if (pos.z < -350) return 2
  if (pos.x > 183) return hypot(pos.x - cabinX, pos.z + 107) < 17 ? 1 : 0
  if (pos.x < -112) return 5
  return pos.z > 50 ? 4 : 3
}
function teleport(i) {
  clearTimeout(tid)
  $('toast').hidden = true
  summer = i === 6
  lake = i === 9
  sept.visible = summer
  dec.visible = lake
  jan.visible = !summer && !lake
  $('battle').querySelector('small').textContent = lake
    ? 'Lake Borgne · replay'
    : 'Chalmette · replay'
  $('lakeTools').hidden = $('stamp').hidden = !lake
  $('battle').classList.toggle('naval', lake)
  if (lake) {
    angleIndex = 0
    $('vantage').textContent = 'Next view'
    lakeClock = 0
    playing = true
  }

  let [, , x, z] = sites[i]
  pos.set(x, ground(x, z), z)
  yaw = [0, 0.45, PI / 2, PI, 0, 0, 0.035, PI, PI, views[0][3]][i]
  goal = -1
  mode = i === 0 ? 'boat' : [4, 5, 8, 9].includes(i) ? 'fly' : 'walk'
  if (mode === 'boat') {
    pos.y = 0
    boat.position.copy(pos)
    boat.rotation.y = -yaw
  }
  if (mode === 'fly') pos.y = lake ? views[0][2] : 54
  if (i >= 3 && i <= 5) {
    btime = 0
    playing = true
  }
  mark(i)
  switchMode(mode)
  pitch = lake ? views[0][4] : mode === 'fly' ? 0.44 : i === 2 ? 0.026 : i === 3 ? 0.36 : 0.25
  distance = i === 3 ? 1.4 : 1
  $('panel').hidden = true
  update(0, true)
}
function emergency() {
  chapter = 0
  pos.copy(boat.position)
  pos.y = 0
  yaw = -boat.rotation.y
  switchMode('boat')
  say('Back aboard the pirogue')
}
function switchMode(next) {
  mode = next
  view = false
  vel = 0
  orbit = 0
  lift = 0
  pitch = mode === 'fly' ? 0.31 : 0.24
  let buttons = [
    ['F', mode === 'fly' ? 'Land' : 'Fly'],
    ['E', mode === 'boat' ? 'Step out' : 'Board'],
    ['V', 'View'],
  ]
  if (mode === 'fly') buttons.push(['Space', 'Rise'], ['Shift', 'Dive'])
  else if (mode === 'walk') buttons.push(['B', 'To boat'])
  $('actions').replaceChildren()
  for (let [key, name] of buttons) {
    let btn = document.createElement('button')
    btn.textContent = (mobile || innerWidth < 600 ? '' : key + ' · ') + name
    if (key === 'Space' || key === 'Shift') {
      btn.onpointerdown = (e) => {
        btn.setPointerCapture(e.pointerId)
        lift = key === 'Space' ? 1 : -1
      }
      btn.onlostpointercapture = () => (lift = 0)
    } else btn.onclick = () => act(key)
    $('actions').append(btn)
  }
  $('tip').textContent =
    'W S  Move   ·   A D  Steer   ·   Drag  Look   ·   Scroll  Zoom   ·   M  Atlas   ·   J  Journal   ·   B  Return to boat'
}
function obstacle(x, z, pad = 0) {
  let top = -5
  for (let b of blocks)
    if (b.layer.visible && abs(x - b.x) < b.w + pad && abs(z - b.z) < b.d + pad)
      top = max(top, b.h)
  return top
}
function landing(radius) {
  for (let r = 0; r <= radius; r += 0.54)
    for (let j = 0; j < 24; j++) {
      let x = pos.x + sin(yaw + (j * tau) / 24) * r,
        z = pos.z - cos(yaw + (j * tau) / 24) * r,
        y = ground(x, z)
      if (y > 0.18 && obstacle(x, z, 0.32) < 0) return V(x, y, z)
    }
}
function act(k) {
  if (k === 'Escape') {
    $('panel').hidden = true
    return
  }
  if (k === 'M' || k === 'J') {
    panel(k === 'M')
    return
  }
  if (!$('panel').hidden) return
  if (k === 'B') {
    emergency()
    return
  }
  if (k === 'V') {
    view = !view
    orbit = 0
    pitch = view ? 0.1 : 0.25
    return
  }
  if (k === 'F') {
    if (mode !== 'fly') {
      pos.y = max(0, pos.y) + 3.8
      switchMode('fly')
      vel = 7
      return
    }
    let l = landing(5)
    if (!l) {
      say('Fly over open ground to land, or press Board near your boat.')
      return
    }
    pos.copy(l)
    switchMode('walk')
  }
  if (k === 'E') {
    if (mode !== 'boat') {
      if (hypot(pos.x - boat.position.x, pos.z - boat.position.z) < 6)
        emergency()
      else say('Get within 6 m of the pirogue or use B to return.')
    } else {
      let l = landing(5.5)
      if (!l) {
        say('Paddle closer to a grassy bank to step out.')
        return
      }
      pos.copy(l)
      switchMode('walk')
    }
  }
}
// The optional route advances on position and date, never on mission success in combat.
let chapter = 0
function stage(n) {
  chapter = n
  try {
    localStorage.setItem('bayou1815.route', String(n))
  } catch {}
}
const chapters = [
  'Start the dispatch',
  'Hear the offer',
  'Cross the Place d’Armes',
  'Find the Baratarians',
  'Watch the British advance',
  'Look across the river',
  'Return to the east bank',
  'The morning after',
]
function startDispatch(n) {
  stage(n)
  if (n === 1) teleport(6)
  else if (n === 2) teleport(2)
  else if (n === 3) {
    teleport(3)
    playing = false
    btime = 0
  } else if (n === 4) {
    teleport(3)
    switchMode('fly')
    pos.y = 36
    pitch = 0.32
    btime = 12
    playing = true
  } else if (n === 5) {
    teleport(4)
    btime = 80
  } else if (n === 6) {
    teleport(5)
    btime = 100
  } else if (n === 7) {
    teleport(7)
  }
}
function dispatchCard(title, detail, label, next) {
  clear()
  $('panel').hidden = false
  $('content').innerHTML =
    '<h2>' +
    title +
    '</h2><p>' +
    detail +
    '</p><button id=advance>' +
    label +
    '</button>'
  $('advance').onclick = () => {
    $('panel').hidden = true
    next()
  }
  $('panel').querySelector('article').scrollTop = 0
}
function bearing(x, z, name) {
  let dx = x - pos.x,
    dz = z - pos.z,
    a = atan2(dx, -dz) - yaw,
    r = hypot(dx, dz)
  $('target').hidden = false
  $('target').textContent =
    (cos(a) > 0.97 ? '↑' : sin(a) > 0 ? '↱' : '↰') +
    ' ' +
    name +
    ' · ' +
    Math.round(r) +
    ' m'
  return r
}
function dispatch() {
  if (!chapter) return
  if (chapter === 1) return
  if (chapter === 2) {
    let d = bearing(64, -470, 'Walk to the cathedral')
    if (d < 5 && mode === 'walk')
      dispatchCard(
        'A city under arms',
        'Four months have passed since the offer. Volunteers, regulars, sailors and militia gather below the city. Men from Barataria now help defend the line. Follow the river down to the Rodriguez Canal.',
        'Travel to Chalmette',
        () => startDispatch(3),
      )
  }
  if (chapter === 3) {
    let d = bearing(40, -4, 'Find the Baratarian guns')
    if (d < 6)
      dispatchCard(
        'Two guns by the river',
        'Captains Dominique Youx and Renato Beluche commanded two 24-pounders here. Accounts differ on whether these were one battery or two. The guns in this landscape mark their approximate place in the line. Take wing and look down the fields.',
        'Become the heron',
        () => {
          stage(4)
          switchMode('fly')
          pos.y = 36
          yaw = PI
          pitch = 0.32
          playing = true
          btime = 8
        },
      )
  }
  if (chapter === 4) {
    let d = bearing(98, 110, 'Fly over the columns')
    if (mode === 'fly' && d < 28)
      dispatchCard(
        'A narrow front',
        'The British must cross the fields between the river and the swamp. From here the ditch and parapet stretch across their path. On the far side of the Mississippi another attack is underway.',
        'Follow Thornton west',
        () => {
          stage(5)
          yaw = -PI / 2
          pos.y = 54
          pitch = 0.3
          btime = 76
          playing = true
        },
      )
  }
  if (chapter === 5) {
    let d = bearing(-174, -15, 'Observe the west bank')
    if (d < 40)
      dispatchCard(
        'A different outcome',
        'Thornton’s force broke through on the west bank. The British victory here could not reverse their losses across the river. Fly back to the plantation behind the American line.',
        'Cross back east',
        () => {
          stage(6)
          yaw = PI / 2
          btime = 104
          playing = true
        },
      )
  }
  if (chapter === 6) {
    let d = bearing(50, -52, 'Land by the plantation')
    if (d < 16 && mode === 'walk')
      dispatchCard(
        'The field falls quiet',
        'The main British assault has failed. The city remains in American hands. The men who fought here return to a society where freedom and citizenship are still unequal. Visit the former base at Grande Terre to finish the journey.',
        'Visit the island',
        () => startDispatch(7),
      )
  }
  if (chapter === 7) {
    stage(0)
    try {
      localStorage.setItem('bayou1815.complete', 'yes')
    } catch {}
    dispatchCard(
      'The dispatch • Complete',
      'You traced the story from the British offer to the January assault. Lafitte’s base had been raided months before the battle. The Baratarians received a presidential pardon in 1815. Their earlier involvement in smuggling and the slave trade remains part of this history.',
      'Explore freely',
      () => {},
    )
  }
}

$('witness').onclick = () => {
  clear()
  $('panel').hidden = false
  $('content').innerHTML =
    '<h2>The British offer</h2><small>Grande Terre · 3 September 1814</small><p>At the landing, British officers approach Jean Lafitte. They want his help against New Orleans. In return they offer protection, money, land and a naval commission.</p><p>Take the proposal to the Louisiana authorities, or wait here for word?</p><button id=letter>Carry word upriver</button> <button id=wait>Stay on the island</button><p style="margin-top:12px">Étienne’s choice is fictional. Lafitte asked for time and alerted Louisiana officials.</p>'
  $('letter').onclick = () => {
    if (chapter) stage(2)
    teleport(2)
    say('Four months later · New Orleans prepares for battle.')
  }
  $('wait').onclick = () => {
    stage(0)
    $('panel').hidden = true
    say('Lafitte sends word to Louisiana officials.')
  }
}
function atlasMap(el) {
  let chart = document.createElement('canvas')
  chart.width = 1040
  chart.height = 560
  chart.style.cssText =
    'width:100%;display:block;margin-bottom:13px;border:1px solid #d7ad6e66'
  chart.setAttribute(
    'aria-label',
    'Schematic atlas. North is up and the red marker shows your location.',
  )
  let ctx = chart.getContext('2d')
  const px = (x) => 520 + x * 0.51,
    py = (z) => 267 + z * 0.37
  ctx.fillStyle = '#234444'
  ctx.fillRect(0, 0, 1040, 560)
  for (let i = -178; i <= 178; i++)
    for (let j = -94; j < 99; j++) {
      let x = i * 6,
        z = j * 8,
        h = ground(x, z)
      if (h > 0 && abs(x) < 640 && z < 828) {
        ctx.fillStyle =
          h < 0.58 ? '#667454' : x > 185 && z > -356 ? '#818354' : '#af996a'
        ctx.fillRect(px(x), py(z), 4, 4)
      }
    }
  ctx.fillStyle = '#d6cda118'
  for (let i = 0; i < 1040; i += 52) ctx.fillRect(i, 0, 1, 560)
  for (let i = 0; i < 560; i += 52) ctx.fillRect(0, i, 1040, 1)
  ctx.font = 'italic 19px Georgia'
  ctx.fillStyle = '#fff2c8'
  ctx.fillText('N ↑', 36, 48)
  ctx.fillText('Gulf of Mexico', 703, 497)
  ctx.save()
  ctx.translate(486, 120)
  ctx.rotate(PI / 2)
  ctx.fillText('Mississippi', 0, 0)
  ctx.restore()
  let labels = [
    ['Bayou', 0, 823, 185],
    ['Fishing camp', 1, 819, 138],
    ['New Orleans', 2, 102, 94],
    ['Line Jackson', 3, 805, 245],
    ['British approach', 4, 800, 389],
    ['West bank', 5, 80, 278],
    ['Grande Terre', 6, 115, 517],
    ['Barataria', 8, 82, 408],
    ['Lake Borgne', 9, 816, 79],
  ]
  for (let [name, idx, tx, ty] of labels) {
    let [, , x, z] = sites[idx]
    let X = px(x),
      Y = py(z)
    ctx.strokeStyle = '#f3e0ae'
    ctx.lineWidth = 1.45
    ctx.beginPath()
    ctx.moveTo(X, Y)
    ctx.lineTo(tx > 520 ? tx - 12 : tx + 161, ty - 7)
    ctx.stroke()
    ctx.fillStyle = '#fff1ca'
    ctx.beginPath()
    ctx.arc(X, Y, 5, 0, tau)
    ctx.fill()
    ctx.font = '23px Georgia'
    ctx.fillText(name, tx, ty)
  }
  ctx.fillStyle = '#b02f1f'
  ctx.strokeStyle = '#fff1c0'
  ctx.lineWidth = 3
  ctx.beginPath()
  ctx.arc(px(pos.x), py(pos.z), 10, 0, tau)
  ctx.fill()
  ctx.stroke()
  el.querySelector('#list').before(chart)
}
function savePosition() {
  try {
    localStorage.setItem(
      'bayou1815.checkpoint',
      JSON.stringify({
        xyz: pos.toArray(),
        pitch, view, orbit, distance, angleIndex, labels,
        mode,
        boat: boat.position.toArray(),
        angle: boat.rotation.y,
        yaw,
        chapter,
        btime,
        lakeClock,
        playing,
        lake,
        summer,
        rate,
      }),
    )
    say('Position saved on this device.')
  } catch {
    say('Saving is unavailable in this browser.')
  }
}
function resumePosition() {
  try {
    let saved = JSON.parse(localStorage.getItem('bayou1815.checkpoint'))
    if (
      !saved ||
      ![
        saved.yaw,
        saved.angle,
        ...saved.xyz,
        ...saved.boat,
        saved.btime,
        saved.lakeClock,
      ].every(Number.isFinite) ||
      !['boat', 'walk', 'fly'].includes(saved.mode)
    )
      throw Error()
    chapter = 0
    teleport(saved.lake ? 9 : saved.summer ? 6 : 0)
    boat.position.fromArray(saved.boat)
    boat.rotation.y = saved.angle
    pos.fromArray(saved.xyz)
    yaw = saved.yaw
    btime = saved.btime
    lakeClock = saved.lakeClock
    playing = saved.playing
    rate = saved.rate
    chapter = saved.chapter
    $('speed').textContent = rate + '×'
    switchMode(saved.mode)
    if ([saved.pitch,saved.orbit,saved.distance].every(Number.isFinite)) {
      pitch=saved.pitch
      orbit=saved.orbit
      distance=saved.distance
      view=!!saved.view
      angleIndex = views[saved.angleIndex] ? saved.angleIndex : 0
      labels = saved.labels !== false
      $('labels').textContent=labels?'Hide IDs':'Show IDs'
    }
    update(0, true)
  } catch {
    say('There is no saved position on this device.')
  }
}

function panel(atlas) {
  $('welcome').hidden=true
  if (!$('panel').hidden) {
    $('panel').hidden = true
    return
  }
  clear()
  $('panel').hidden = false
  let el = $('content'),
    i = region()
  el.innerHTML = atlas
    ? `<h1>Field atlas</h1><p>Choose a starting point or follow a bearing in the current world. Distances and geography are compressed.</p><div id=list></div><small>${seen.size} of 10 entries visited • ✓ visited</small><p>Grande Terre and Lake Borgne offer earlier dates. Battle starts reset the two-minute replay.</p><button id=pin>Guide me to the next place</button> <button id=home>Return to boat</button>`
    : `<h2>${sites[i][0]}</h2><p>${sites[i][4]}</p><small>Étienne’s field guide</small><p>Use the stick or W/S to travel, A/D to turn. Drag to look. Fly from land or boat. Rise and dive with Space and Shift. Land over clear ground. Step out within 5 m of shore. Your pirogue stays behind.</p><p>Open Atlas for fast travel and dated scenes. The replay compresses events into two minutes. Numbers, terrain, troop paths and timing are illustrative.</p>${lake ? '<small>Lake Borgne sources</small><p><a href="https://louisiana-anthology.org/texts/latour/latour--appendices.html" target="_blank" rel="noopener">Jones’s report</a> · <a href="https://www.history.navy.mil/today-in-history/december-14.html" target="_blank" rel="noopener">Naval History and Heritage Command</a></p>' : ''}<small>Historical references</small><p><a href="https://www.loc.gov/resource/g4014n.ct000684/" target="_blank" rel="noopener">1815 city survey</a> · <a href="https://www.loc.gov/resource/g4014n.ct002007/" target="_blank" rel="noopener">Campaign map</a> · <a href="https://www.nps.gov/people/jeanlafitte.htm" target="_blank" rel="noopener">Jean Lafitte</a> · <a href="https://www.nps.gov/jela/learn/nature/plants.htm" target="_blank" rel="noopener">Wetland flora</a> · <a href="https://history.army.mil/Portals/143/Images/Publications/Publication%20By%20Title%20Images/G%20Pdf/cmhPub_74-7.pdf" target="_blank" rel="noopener">U.S. Army campaign history</a></p><button id=home>Return to boat</button>`
  if (atlas) {
    atlasMap(el)
    let n = 0,
      finished = false
    try {
      n = Number(localStorage.getItem('bayou1815.route'))
      finished = localStorage.getItem('bayou1815.complete') === 'yes'
    } catch {}
    let choices = document.createElement('div')
    choices.innerHTML =
      '<button id=begin class=on>' +
      (finished ? 'Replay' : 'Start') +
      ' The Dispatch</button> ' +
      (n >= 1 && n <= 7
        ? '<button id=resume>Continue · ' + chapters[n] + '</button>'
        : '') +
      '<p style="margin-top:8px">A guided journey from the British offer to the battle. Picking a free-travel destination pauses your journey.</p>'
    el.querySelector('h1').after(choices)
    let checkpoint = document.createElement('div')
    checkpoint.style.marginBottom = '12px'
    checkpoint.innerHTML =
      '<button id=savepos>Save position</button> <button id=loadpos>Load position</button>'
    choices.after(checkpoint)
    const watch = document.createElement('button')
    watch.id='watch'
    watch.textContent='Watch Lake Borgne →'
    watch.onclick=()=>{chapter=0;teleport(9)}
    checkpoint.append(' ',watch)
    $('savepos').onclick = () => {
      $('panel').hidden = true
      savePosition()
    }
    $('loadpos').onclick = () => {
      $('panel').hidden = true
      resumePosition()
    }
    $('begin').onclick = () => startDispatch(1)
    if ($('resume')) $('resume').onclick = () => startDispatch(n)
    sites.forEach(([name, desc], j) => {
      let b = document.createElement('button')
      b.innerHTML =
        (seen.has(j) ? '✓ ' : '') + name + '<small>' + desc + '</small>'
      b.onclick = () => {
        chapter = 0
        teleport(j)
      }
      $('list').append(b)
    })
    $('pin').onclick = () => {
      chapter = 0
      goal = sites.findIndex(
        (s, j) => !seen.has(j) && (j === 6) === summer && (j === 9) === lake,
      )
      $('panel').hidden = true
      if (goal < 0)
        say('All places for this date visited. Use the atlas to change dates.')
    }
  }
  $('home').onclick = () => {
    $('panel').hidden = true
    emergency()
  }
  $('panel').querySelector('article').scrollTop = 0
}
$('chart').onclick = () => panel(true)
$('note').onclick = () => panel(false)
$('close').onclick = () => ($('panel').hidden = true)
function clear() {
  for (let k in keys) keys[k] = false
  stick.x = stick.y = lift = 0
  $('stick').style.transform = ''
  drag = null
}
function code(e) {
  return e.code.replace('Key', '').replace('Left', '').replace('Right', '')
}
onkeydown = (e) => {
  if (e.target.tagName === 'SELECT') return
  let k = code(e)
  if (e.code === 'Space') e.preventDefault()
  if (!e.repeat) act(k)
  keys[k] = true
}
onkeyup = (e) => (keys[code(e)] = false)
onblur = clear
let drag = null,
  cn = renderer.domElement
cn.onpointerdown = (e) => {
  cn.setPointerCapture(e.pointerId)
  drag = [e.clientX, e.clientY]
}
cn.onpointermove = (e) => {
  if (!drag) return
  orbit -= (e.clientX - drag[0]) * 0.006
  pitch = clamp(pitch + (e.clientY - drag[1]) * 0.005, -0.65, 1.38)
  drag = [e.clientX, e.clientY]
}
cn.onlostpointercapture = () => (drag = null)
cn.onwheel = (e) => (distance = clamp(distance + e.deltaY * 0.0015, 0.57, 3.6))
function joystick(e) {
  let b = $('pad').getBoundingClientRect(),
    x = e.clientX - b.left - 56,
    y = e.clientY - b.top - 56,
    k = max(1, hypot(x, y) / 40)
  stick.x = x / k / 40
  stick.y = -y / k / 40
  $('stick').style.transform = 'translate(' + x / k + 'px,' + y / k + 'px)'
}
$('pad').onpointerdown = (e) => {
  $('pad').setPointerCapture(e.pointerId)
  joystick(e)
}
$('pad').onpointermove = (e) => {
  if ($('pad').hasPointerCapture(e.pointerId)) joystick(e)
}
$('pad').onlostpointercapture = clear
function radar() {
  let c = $('radar').getContext('2d')
  c.clearRect(0, 0, 264, 264)
  c.save()
  c.translate(132, 132)
  c.beginPath()
  c.arc(0, 0, 124, 0, tau)
  c.fillStyle = '#112829b8'
  c.fill()
  c.clip()
  let scale = mode === 'fly' ? 1 : 3
  for (let i = -126; i < 126; i += 6)
    for (let j = -126; j < 126; j += 6) {
      let h = ground(pos.x + i / scale, pos.z + j / scale)
      if (h > 0) {
        c.fillStyle = h > 0.8 ? '#b0a77188' : '#91834a99'
        c.fillRect(i, j, 6, 6)
      }
    }
  c.font = 'bold 20px Georgia'
  c.textAlign = 'center'
  c.fillStyle = '#fff5cd'
  c.fillText('N', 0, -96)
  if (mode !== 'boat')
    c.fillText(
      '⚓',
      (boat.position.x - pos.x) * scale,
      (boat.position.z - pos.z) * scale,
    )
  c.rotate(yaw)
  c.beginPath()
  c.moveTo(0, -18)
  c.lineTo(10, 11)
  c.lineTo(0, 6)
  c.lineTo(-10, 11)
  c.closePath()
  c.fill()
  c.restore()
}
const under = new T.Mesh(
  new T.PlaneGeometry(1.28, 0.94),
  new T.MeshBasicMaterial({
    map: tex,
    transparent: true,
    opacity: 0.68,
    depthWrite: false,
    color: 0x302019,
  }),
)
under.rotation.x = -PI / 2
scene.add(under)
let prev = -1
function display() {
  let i = region(),
    s = sites[i]
  $('loc').textContent = s[0]
  $('date').textContent =
    'Bayou 1815   /   ' +
    (summer ? '3 Sep 1814' : lake ? '14 Dec 1814' : '8 Jan 1815')
  $('info').textContent =
    (mode === 'fly'
      ? 'Great Blue Heron  ·  ' + Math.round(pos.y) + ' m'
      : mode === 'walk'
        ? 'Étienne  ·  On foot'
        : 'Cypress pirogue') +
    '   /   ' +
    ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'][
      ((Math.round((yaw * 4) / PI) % 8) + 8) % 8
    ]
  $('battle').hidden = summer || (!lake && (i < 3 || i > 5))
  if (
    hypot(pos.x - s[2], pos.z - s[3]) < 24 &&
    !seen.has(i) &&
    (!summer || i === 6) &&
    (!lake || i === 9)
  )
    mark(i)
  $('target').hidden = goal < 0
  if (goal >= 0) {
    let [, , x, z] = sites[goal],
      a = x - pos.x,
      b = z - pos.z,
      d = hypot(a, b),
      angle = atan2(a, -b) - yaw
    $('target').textContent =
      (cos(angle) > 0.98 ? '↑' : sin(angle) > 0 ? '↱' : '↰') +
      '  ' +
      sites[goal][0] +
      ' · ' +
      Math.round(d) +
      ' m'
    if (d < 22) {
      mark(goal)
      say('Reached ' + sites[goal][0] + ' · Open Journal')
      goal = -1
    }
  }
  $('witness').hidden = !(
    summer &&
    hypot(pos.x + 227, pos.z - 651) < 14 &&
    mode === 'walk'
  )
  if (chapter && $('panel').hidden) dispatch()
  if (!mobile && innerWidth > 740) radar()
}
function update(dt, snap = false) {
  t += dt
  if (vel || mode!=='boat') $('welcome').hidden=true
  if (enabled && t > nextAmbience) {
    noise(3, 0.057, 410)
    if (region() === 0 && Math.random() < 0.45) callBird()
    nextAmbience = t + 1.95
  }
  let fly = mode === 'fly',
    walk = mode === 'walk',
    paddling = mode === 'boat',
    turn = clamp((keys.D ? 1 : 0) - (keys.A ? 1 : 0) + stick.x, -1, 1),
    drive = clamp((keys.W ? 1 : 0) - (keys.S ? 1 : 0) + stick.y, -1, 1)
  yaw += turn * dt * (fly ? 1.38 : walk ? 2.2 : 1.12)
  if (!drag && abs(drive) + abs(turn) > 0.1) orbit *= exp(-dt * 3)
  vel = mix(
    vel,
    drive * (fly ? 27 : walk ? (keys.Shift ? 7 : 4.2) : 5.7),
    1 - exp(-dt * (fly ? 2 : walk ? 10 : 1.6)),
  )
  let ox = pos.x,
    oz = pos.z
  function move(x, z) {
    if (x < -570 || x > (lake ? 625 : 558) || z < -684 || z > 760) return
    let h = ground(x, z)
    if (
      fly ||
      (obstacle(x, z, walk ? 0.28 : 0.51) < 0 && (walk ? h > -0.28 : h < -0.08))
    ) {
      pos.x = x
      pos.z = z
    }
  }
  move(pos.x + sin(yaw) * vel * dt, pos.z)
  move(pos.x, pos.z - cos(yaw) * vel * dt)
  let h = ground(pos.x, pos.z)
  under.visible = walk
  under.position.set(pos.x, h + 0.087, pos.z)
  if (fly) {
    let rise = lift + (keys.Space ? 1 : 0) - (keys.Shift ? 1 : 0)
    pos.y = clamp(
      pos.y + rise * 16 * dt,
      max(1.45, h + 1.52, obstacle(pos.x, pos.z, 0.48) + 1.1),
      147,
    )
  } else pos.y = walk ? h : 0
  let old = step
  step += hypot(pos.x - ox, pos.z - oz) * (walk ? 3.1 : 0.92)
  if (floor(step / PI) !== floor(old / PI) && !fly)
    noise(walk ? 0.2 : 0.66, walk ? 0.06 : 0.14, walk ? 610 : 880)
  if (paddling) {
    boat.position.copy(pos)
    boat.rotation.y = -yaw
  }
  boat.position.y = -0.154 + 0.024 * sin(1.7 * t)
  boat.rotation.z = 0.017 * sin(t * 1.91)
  bird.visible = fly && !view
  man.visible = !fly && !view
  man.position.copy(pos)
  man.rotation.y = -yaw
  bird.position.copy(pos)
  bird.rotation.order = 'YXZ'
  bird.rotation.y = -yaw
  bird.rotation.z = mix(bird.rotation.z, -turn * 0.51, 1 - exp(-dt * 4))
  bird.rotation.x = 0.14 * (lift + Number(!!keys.Space) - Number(!!keys.Shift))
  mixer.update(dt)
  flock.forEach(({ g, wings }, i) => {
    let phase = t * 0.12 - i * 0.069,
      rx = 43 + abs(i - 4) * 4.2
    g.position.set(
      305 + rx * cos(phase),
      12 + i * 0.37 + sin(phase * 4),
      -77 + rx * sin(phase),
    )
    g.rotation.y = PI - phase
    wings[0].rotation.z = 0.51 * sin(12 * t + i)
    wings[1].rotation.z = -wings[0].rotation.z
  })
  let sw = sin(step) * (walk ? min(1, abs(vel) * 0.5) : 1)
  body.position.y = walk
    ? 0.881 + 0.037 * abs(sw)
    : 0.259 + 0.017 * sin(t * 1.7)
  body.rotation.y = walk ? 0 : -0.26 * sw
  legs.forEach((l, i) => {
    let sign = i ? 1 : -1
    l.rotation.x = walk ? 0.56 * sw * sign : 1.7
    l.shin.rotation.x = walk ? -0.41 * max(0, -sw * sign) : -0.98
    let arm = arms[i]
    arm.rotation.x = walk ? -0.59 * sw * sign : 0.71 + sign * (0.44 + 0.31 * sw)
    arm.rotation.z = walk ? sign * 0.09 : 0.48
  })
  paddle.visible = paddling
  paddle.position.set(0.365, 0.483 + 0.168 * cos(step), -0.45 + 0.25 * sw)
  paddle.rotation.set(1.52 - 0.52 * sw, 0, 0.42, 'ZXY')
  let w = water.material.uniforms
  w.clock.value = t
  w.wake.value = paddling ? vel/5.7 : 0
  sky.material.uniforms.seconds.value=t
  sky.material.uniforms.daylight.value=w.daylight.value=lake?1:0
  fog.color.set(lake?0xd0e2e6:0xe9c79d)
  sun.color.set(lake?0xfff1dc:0xffdcaa)
  sun.position.y=lake?98:43
  w.heading.value = boat.rotation.y
  w.boat.value.set(
    boat.position.x,
    paddling ? abs(vel) * 0.51 : 0.12,
    boat.position.z,
  )
  let aim = yaw + orbit,
    focus = pos.clone()
  focus.y += fly ? 0.17 : walk ? 1.53 : 1.14
  let fwd = V(sin(aim) * cos(pitch), -sin(pitch), -cos(aim) * cos(pitch)),
    len = distance * (fly ? 4.8 : walk ? 3.78 : 6.05)
  if (view) {
    cam.position.copy(focus)
    cam.lookAt(focus.clone().add(fwd))
  } else {
    let eye = focus.clone().addScaledVector(fwd, -len)
    eye.y = max(eye.y, ground(eye.x, eye.z) + 0.53, 0.48)
    for (let j = 1; j <= 12; j++) {
      let a = focus.clone().lerp(eye, j / 12)
      if (obstacle(a.x, a.z, 0.09) > a.y) {
        eye.lerpVectors(focus, eye, max(0.08, (j - 1) / 12))
        break
      }
    }
    cam.position.copy(eye)
    cam.lookAt(focus.clone().addScaledVector(fwd, fly ? 2.65 : 1.2))
  }
  sky.position.copy(cam.position)
  fog.density = (0.0135 - (fly ? 0.004 : 0)) / (1 + max(pos.y, 0) * 0.048)
  if (lake) fog.density *= .58
  w.mist.value = fog.density
  fight(dt)
  let range = min(680, 127 + pos.y * 5)
  for (let m of tiles) {
    let v = m.boundingSphere.center,
      p = m.userData.hero ? m.position : m.parent.position
    let far = m.userData.hero
      ? 55
      : m.geometry === geo.reed
        ? 65
        : m.geometry === geo.cone
          ? min(range, 194)
          : range
    m.visible =
      hypot(v.x + p.x - pos.x, v.z + p.z - pos.z) <
      far + m.boundingSphere.radius
  }
  if (snap || floor(t * 6) !== prev) {
    display()
    prev = floor(t * 6)
  }
}
async function run() {
  await assets()
  teleport(0)
  let intro = true
  try {
    intro = !localStorage.bayouIntro
    localStorage.bayouIntro = '1'
  } catch {}
  if (intro) {
    $('welcome').hidden=false
    setTimeout(()=> $('welcome').hidden=true, 8500)
  }
  let last = performance.now()
  function tick(now) {
    let dt = min(0.09, (now - last) / 1000)
    last = now
    if ($('panel').hidden) {
      update(dt)
      renderer.render(scene, cam)
    }
    requestAnimationFrame(tick)
  }
  /*INTEGRATION_DRIVER*/ requestAnimationFrame(tick)
}
run().catch((e) => {
  $('loc').textContent = 'Model loading failed'
  console.error(e)
})
