// Lake Borgne • 14 December 1814. See HISTORY.md for the spatial assumptions.
import * as T from 'three'
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js'

export const minutes = m => m * 130 / 120
export const episodes = [
  [0, 'British launches advance', 'A strong ebb has carried Nos. 156 and 163 ahead of the line.'],
  [20, 'Both lines open fire', 'The launches return fire as they close on the anchored gunboats.'],
  [79, 'No. 156 holds twice', 'Three boats reach the flagship. Four more follow. Both attempts fail.'],
  [100, 'Flagship taken', 'British crews turn the captured gun against the remaining line.'],
  [130, 'No. 23 surrenders', 'The last American gunboat falls. The lake route lies open.'],
]
export function lakeTime(t) {
  const elapsed = minutes(t)
  const index = episodes.findLastIndex(([m]) => elapsed + .06 >= m)
  const clock = 630 + Math.floor(elapsed + .06)
  return {index, time: Math.floor(clock / 60)+':'+String(clock%60).padStart(2,'0')+(clock<720?' AM':' PM')}
}

const sin = Math.sin, cos = Math.cos
function smooth(n) {
  n = Math.max(0, Math.min(1, n))
  return n*n*(3-2*n)
}
const gunboats = [
  // Only the first and final capture times are documented anchors here.
  [23,438,-201,130], [5,438,-172,115], [156,460,-143,100],
  [163,460,-114,109], [162,438,-85,122],
]

// Merge small fittings once. Rowboats and banks of oars are then instanced.
function assemble(make) {
  const bits = []
  function add(geo,col,x,y,z,rx=0,ry=0,rz=0) {
    geo.rotateX(rx).rotateY(ry).rotateZ(rz).translate(x,y,z)
    const c = new T.Color(col), colors = []
    for(let i=0;i<geo.attributes.position.count;i++) colors.push(c.r,c.g,c.b)
    geo.setAttribute('color',new T.Float32BufferAttribute(colors,3))
    bits.push(geo.index ? geo.toNonIndexed() : geo)
  }
  function box(c,x,y,z,w,h,d,...rot) {add(new T.BoxGeometry(w,h,d),c,x,y,z,...rot)}
  function sailor(x,y,z,i) {
    add(new T.CylinderGeometry(.22,.15,.56,7),i%3?0x28394d:0xc4b699,x,y+.28,z)
    add(new T.SphereGeometry(.144,7,5),i%4?0xb87a56:0x754c35,x,y+.68,z)
    add(new T.CylinderGeometry(.16,.2,.12,8),0x242423,x,y+.81,z)
  }
  make(add,box,sailor)
  const geo = mergeGeometries(bits)
  bits.forEach(g=>g.dispose())
  return geo
}

export function createLake(world, model, smoke, stop, noise) {
  const material = new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide})
  const crew = assemble((add,box,sailor)=>{
    for(let i=0;i<10;i++) {
      const x=-5.8+i*1.19, z=(i%2?1:-1)*1.1
      for(const d of [-.11,.11]) box(0x655442,x+d,1.49,z,.16,.73,.2)
      sailor(x,1.81,z,i)
    }
  })
  const vessels = gunboats.map(([id,x,z,end],i)=>{
    const hull = model.clone()
    world.add(hull)
    hull.position.set(x,0,z)
    hull.add(new T.Mesh(crew,material))
    stop(x,z,17,4.2,12)
    // A display marker, separate from the physical rig and lowered on capture.
    const canvas=document.createElement('canvas')
    canvas.width=256;canvas.height=76
    const ctx=canvas.getContext('2d')
    ctx.fillStyle='#112c35';ctx.fillRect(0,0,256,76)
    ctx.strokeStyle='#d8b778';ctx.lineWidth=4;ctx.strokeRect(2,2,252,72)
    ctx.font='bold 48px Georgia';ctx.fillStyle='#fff0cc';ctx.textAlign='center'
    ctx.fillText('No. '+id,128,54)
    const map=new T.CanvasTexture(canvas)
    map.colorSpace=T.SRGBColorSpace
    const label=new T.Sprite(new T.SpriteMaterial({map,depthTest:false,transparent:true,depthWrite:false,fog:false}))
    label.layers.set(1)
    label.renderOrder=10
    world.add(label)
    const puffs=Array.from({length:4},()=>{
      const p=new T.Sprite(new T.SpriteMaterial({map:smoke,transparent:true,depthWrite:false}))
      world.add(p)
      return p
    })
    const gun=hull.getObjectByName('PivotGun')
    const boarders=new T.Mesh(assemble((add,box,sailor)=>{
      for(let k=0;k<3;k++){
        const bx=k*1.15
        for(const d of [-.11,.11])box(0x4a4840,bx+d,.35,0,.15,.71,.19)
        sailor(bx,.69,0,k)
      }
    }),material)
    world.add(boarders)
    return {hull,x,z,id,end,label,puffs,last:-1,gun,boarders}
  })
  const boat = assemble((add,box,sailor)=>{
    // Narrow clinker launches facing west (-X), with open tops and thwarts.
    for(let i=0;i<14;i++) {
      const breadth=j=>1.18*Math.sqrt(1-((j-7)/7.04)**2)
      const x=(i-6.5)*.64, radius=(breadth(i)+breadth(i+1))/2
      box(0x674228,x,.15,0,.65,.38,radius*1.94)
      for(const side of [-1,1]){
        const angle=-Math.atan2(side*(breadth(i+1)-breadth(i)),.64)
        const length=Math.hypot(.64,breadth(i+1)-breadth(i))+.04
        box(0x3d2b20,x,.46,side*radius,length,.62,.105,0,angle)
        box(0xc49558,x,.76,side*radius,length,.092,.146,0,angle)
      }
    }
    for(let i=-2;i<=2;i++) {
      box(0xab7445,i*1.22,.6,0,.31,.084,1.99)
      for(const sign of [-1,1])sailor(i*1.22,.65,sign*.52,i+2)
    }
    box(0x221f1c,-3.8,.85,0,1.85,.24,.23)
  })
  const oars=assemble((add,box)=>{
    for(let i=-2;i<=2;i++){
      box(0xa57843,i*1.22,0,.83,.072,.083,3.48)
      box(0xd0a56f,i*1.22,0,2.72,.18,.065,.79)
    }
  })
  const returnFire = Array.from({length:7},()=>{
    const puff = new T.Sprite(new T.SpriteMaterial({map:smoke,transparent:true,depthWrite:false}))
    world.add(puff)
    return {puff,last:-1}
  })
  const routes=[]
  // The two early groups are assigned to the flagship. Other lanes fan out
  // across the line. End positions depict concentrations, not scale moorings.
  for(let i=0;i<42;i++){
    const early=i<7
    const j=early?2:[0,1,3,4,2][(i-7)%5]
    const row=early?(i<3?0:1):Math.floor((i-7)/5)
    const lane=early?(i<3?i-1:i-4.5):[0,-1,1,0,-1,1,0][row]
    const {x,z,end}=vessels[j]
    const at=early?(i<3?79:88):end-4+row*.66
    routes.push({early,at,j,
      sx:497+row*12+(early?0:28)+sin(i*1.3)*1.1,
      sz:z+lane*8.25+sin(i)*.38,
      tx:x+12.4+(early?0:Math.floor(row/3)*11.5),
      tz:z+lane*(early?7.4:8.6)})
  }
  const instances=[boat,oars,oars].map(geo=>{
    const mesh=new T.InstancedMesh(geo,material,routes.length)
    mesh.instanceMatrix.setUsage(T.DynamicDrawUsage)
    mesh.frustumCulled=false
    world.add(mesh)
    return mesh
  })
  const transform=new T.Object3D(),bank=new T.Object3D()
  return (t,cam,playing,showLabels)=>{
    const m=minutes(t)
    for(const [i,v] of vessels.entries()) {
      const {x,z,id,end,hull,puffs,label}=v
      hull.position.y=.052*sin(t*1.8+i*7)
      hull.rotation.x=.024*sin(t*.91+i)
      const taken=m+.06>=end
      const scramble=smooth((m-end+5)/5)
      v.boarders.visible=scramble>0
      v.boarders.position.set(x+8.3-6*scramble,.63+.53*scramble,z-.69)
      const rotation=id===156?2.63*smooth((m-100)/4):0
      v.gun.rotation.y=rotation
      label.visible=showLabels
      label.position.set(x,14,z)
      const size=Math.min(13,Math.max(3.2,cam.distanceTo(label.position)*.119))
      label.scale.set(size,size*76/256,1)
      label.material.color.set(taken?0xff8063:0xffffff)
      const limit=id===156?125:end
      const timer=m-12-i*1.4, shot=Math.floor(timer/9), age=timer-shot*9
      const active=timer>=0 && m<limit && !(taken&&m<103)
      if(active&&playing&&shot!==v.last&&age<.35) noise(1.3,.42/(1+cam.distanceTo(hull.position)*.02),190)
      v.last=shot
      puffs.forEach((p,k)=>{
        const s=(age-k*.13)/6
        p.visible=active&&s>=0&&s<1
        if(!p.visible)return
        p.position.set(x+4.3+cos(rotation)*(2.8+4*s)+k*.29,2+6*s+k*.3,z-sin(rotation)*(2.8+4*s)+sin(k*8)*s*4)
        p.scale.setScalar(1.7+11*s)
        p.material.color.set(s<.04?0xffaa42:0xf3e6cf)
        p.material.opacity=.85*(1-s)
      })
    }
    routes.forEach(({sx,sz,tx,tz,at,early,j},i)=>{
      const progress=Math.max(0,Math.min(1,(m-(early?0:10))/(at-(early?0:10))))
      // Hold the following waves back while the first boats attempt to board.
      const f=early ? progress**1.45 : j===2 ? progress**2.6 : progress
      const back=early?smooth((m-at)/6):0
      const sink=early&&i<2?smooth((m-at)/5):0
      const x=sx+(tx-sx)*f+back*([2,2,1,2,21,23,1][i]||0)
      const z=sz+(tz-sz)*f+back*([0,0,10,-6,-10,10,2][i]||0)
      if(i%6===0) {
        const battery=returnFire[i/6], p=battery.puff
        const timer=m-20-i*.21, shot=Math.floor(timer/12), age=timer-12*shot
        p.visible=timer>=0 && m<at-2 && age<5
        if(p.visible){
          p.position.set(x-4.8-age*.6,1+age*.86,z+age*.46)
          p.scale.setScalar(1.5+age*1.26)
          p.material.color.set(age<.28?0xffb462:0xe4ded2)
          p.material.opacity=.76*(1-age/5)
          if(playing && shot!==battery.last && age<.3)noise(.93,.21/(1+cam.distanceTo(p.position)*.03),310)
        }
        battery.last=shot
      }
      transform.position.set(x,.05*sin(t*2+i)-sink*3,z)
      transform.rotation.set(.045*sin(t*2.2+i)+sink*1.35,.06*sin(i+f*4)+back*(i%2?.4:-.4),0)
      transform.updateMatrix()
      instances[0].setMatrixAt(i,transform.matrix)
      const stroke=4*t+i*.43, power=(1-f*.8)*(1-back)
      for(let k=1;k<=2;k++){
        const side=k===1?1:-1
        bank.position.set(0,.84,side)
        bank.scale.z=1-.47*smooth((f-.84)/.16)
        bank.rotation.set(.17+.19*power*cos(stroke),(k===1?0:Math.PI)+side*.39*power*sin(stroke),0,'YXZ')
        bank.updateMatrix()
        instances[k].setMatrixAt(i,bank.matrix.premultiply(transform.matrix))
      }
    })
    for(const mesh of instances)mesh.instanceMatrix.needsUpdate=true
  }
}
