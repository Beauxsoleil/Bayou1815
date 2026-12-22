import * as T from 'three'
const {sin,cos,PI}=Math
let state=28317
function random(){
  state=(Math.imul(1664525,state)+1013904223)>>>0
  return state/4294967296
}
function tile(size,paint){
  const canvas=document.createElement('canvas')
  canvas.width=canvas.height=size
  paint(canvas.getContext('2d'),size)
  const tex=new T.CanvasTexture(canvas)
  tex.wrapS=tex.wrapT=T.RepeatWrapping
  tex.anisotropy=4
  return tex
}
// Four octave tileable value noise. Coordinates come from mesh space, so the
// grain sticks to moving hulls, cloth and individual articulated body parts.
const weather=tile(512,(g,n)=>{
  const pix=g.createImageData(n,n)
  const layers=[8,28,96,256].map(d=>{
    const v=Float32Array.from({length:d*d},()=>random()-.5)
    return (x,y)=>{
      x*=d/n;y*=d/n
      const a=Math.floor(x),b=Math.floor(y),u=x-a,w=y-b
      const p=(i,j)=>v[(i%d)+(j%d)*d]
      return (1-w)*((1-u)*p(a,b)+u*p(a+1,b))+w*((1-u)*p(a,b+1)+u*p(a+1,b+1))
    }
  })
  for(let i=0;i<n*n;i++){
    const x=i%n,y=Math.floor(i/n)
    const v=layers.map(f=>f(x,y))
    const grain=sin(x*.71+.6*sin(y*2*PI/n*3)+v[0]*14+v[1]*3)
    const l=126+v[0]*104+v[1]*90+v[2]*96+v[3]*78+(random()-.5)*60
    pix.data.set([l,Math.min(255,Math.max(0,l*.72+37+grain*48)),random()*255,255],i*4)
  }
  g.putImageData(pix,0,0)
})
function patina(m,kind) {
  if(m.userData.patina)return
  m.userData.patina=kind
  m.customProgramCacheKey=()=>kind
  m.onBeforeCompile=shader=>{
    shader.uniforms.uGrain={value:weather}
    shader.vertexShader='varying vec3 grainPos;\n'+shader.vertexShader.replace('#include <begin_vertex>',`
      #include <begin_vertex>
      grainPos=position;
      #ifdef USE_INSTANCING
        grainPos=(instanceMatrix*vec4(position,1.)).xyz;
      #endif
    `)
    const surface={
      bark:`vec2 st=vec2(p.x+p.z*.81,p.y*.14);
        float ridges=texture2D(uGrain,st*.88).g;
        float split=texture2D(uGrain,st*.24).r;
        diffuseColor.rgb*=.28+.92*ridges+.45*split;
        diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.087,.105,.05),.5*smoothstep(.52,.8,split));
        diffuseColor.rgb*=.46+.54*smoothstep(.04,.84,p.y);`,
      feather:`vec2 st=vec2(p.z+.34*p.x, p.x*.21+p.y);
        float barb=texture2D(uGrain,st*3.).g;
        diffuseColor.rgb*=.6+.72*barb;
        diffuseColor.rgb+=vec3(.016,.019,.022)*smoothstep(.6,.79,barb);`,
      cloth:`float weave=texture2D(uGrain,uvGrain*3.7).b;
        diffuseColor.rgb*=.68+.41*grain+.19*weave;`,
      wood:`float vein=texture2D(uGrain,vec2(p.y+p.z,p.x*.14)*1.8).g;
        diffuseColor.rgb*=.39+.84*vein+.32*grain;`,
      ground:`float fines=texture2D(uGrain,p.xz*.79).r;
        float soilPatch=texture2D(uGrain,p.xz*.042).r;
        diffuseColor.rgb*=.21+.71*fines+.65*soilPatch+.22*grain;
        diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.089,.076,.044),.41*smoothstep(.55,.82,soilPatch));`,
      plaster:`diffuseColor.rgb*=.38+.81*grain+.29*texture2D(uGrain,uvGrain*1.91).r;
        diffuseColor.rgb*=.72+.28*smoothstep(1.35,2.5,p.y);`,
      roof:`vec2 q=vec2(p.x+p.z*.25,p.y*1.8+p.z*.13);
        float course=fract(q.y*3.);
        float joint=fract(q.x*4.+floor(q.y*3.)*.53);
        float fade=1.-smoothstep(.03,.33,fwidth(q.y*3.));
        diffuseColor.rgb*=(.47+.82*grain)*mix(1.,(.58+.50*course)*(.65+.35*smoothstep(.0,.06,joint)),fade);`
    }[kind]
    shader.fragmentShader='varying vec3 grainPos;uniform sampler2D uGrain;\n'+shader.fragmentShader.replace('#include <color_fragment>',`
      #include <color_fragment>
      vec3 p=grainPos;
      vec2 uvGrain=vec2(p.x+p.z*.67,p.y+p.z*.49);
      float grain=texture2D(uGrain,uvGrain*.328).r;
      ${surface}
    `)
  }
}
export function dress(scene,root,man,boat,paddle,bird,trees,lake,sun,renderer,mobile){
  renderer.shadowMap.enabled=!mobile
  renderer.shadowMap.type=T.PCFSoftShadowMap
  sun.castShadow=!mobile
  sun.shadow.mapSize.set(1536,1536)
  Object.assign(sun.shadow.camera,{left:-28,right:28,top:28,bottom:-28,near:5,far:210})
  sun.shadow.camera.updateProjectionMatrix()
  sun.shadow.normalBias=.029
  sun.shadow.bias=-.00028
  scene.add(sun.target)
  scene.traverse(o=>{
    if(!o.isMesh || !o.material.isMeshStandardMaterial&&!o.material.isMeshLambertMaterial)return
    o.receiveShadow=true
    o.castShadow=!o.material.map||o.material.alphaTest>0
    if(o.material.alphaTest>0)return
    if(o.material.map&&o.material.vertexColors)patina(o.material,'ground')
    else patina(o.material,o.material.userData.kind || 'plaster')
  })
  function apply(obj,kind){
    obj.traverse(o=>{
      if(!o.isMesh)return
      let m=o.material
      if(m.userData.patina===kind)return
      delete m.userData.patina
      patina(m,kind)
      if(m.name==='brass'||m.name==='iron'){m.metalness=.44;m.roughness=.39}
      if(kind==='wood')o.castShadow=true
      if(kind==='feather'){m.side=T.DoubleSide;m.roughness=.82}
    })
  }
  for(let [o,k] of [[man,'cloth'],[boat,'wood'],[paddle,'wood'],[bird,'feather'],[lake,'wood']]) apply(o,k)
  trees.forEach(o=>apply(o,'bark'))
}

function card(type) {
  const map=tile(512,(g,n)=>{
    g.lineCap='round'
    const stroke=(x,y,u,v,w,l)=>{
      g.strokeStyle='rgb('+l+','+l+','+l+')'
      g.lineWidth=w;g.beginPath();g.moveTo(x,y);g.lineTo(u,v);g.stroke()
    }
    if(type==='crown'){
      for(let j=0;j<135;j++){
        const a=random()*PI*2,r=213*Math.sqrt(random())
        const x=256+r*cos(a),y=256+r*sin(a)
        stroke(256,285,x,y,3,72)
        for(let i=0;i<57;i++){
          const angle=random()*PI*2,radius=41*Math.sqrt(random())
          const l=Math.round(82+random()*126+(256-y)*.19)
          g.fillStyle='rgb('+l+','+l+','+l+')'
          g.beginPath()
          g.ellipse(x+cos(angle)*radius,y+sin(angle)*radius,3+random()*5,7+random()*7,angle,0,2*PI)
          g.fill()
        }
      }
    }else if(type==='moss'){
      for(let j=0;j<142;j++){
        const x=65+random()*380,h=(151+random()*342)*(1-.002*Math.abs(x-255))
        let u=x
        for(let i=0;i<24;i++){
          const v=x+sin(i*.61+j)*7+i*1.6+random()*10
          stroke(u,i*h/24,v,(i+1)*h/24,2+random()*3,105+random()*150)
          u=v
        }
      }
    }else{
      for(let j=0;j<105;j++){
        const x=170+random()*167,h=122+random()*375,dx=(random()-.5)*335
        const l=Math.round(72+random()*182)
        g.fillStyle='rgb('+l+','+l+','+l+')'
        g.beginPath();g.moveTo(x,512);g.quadraticCurveTo(x+dx*.25,512-h*.72,x+dx,512-h)
        g.quadraticCurveTo(x+dx*.25+11,512-h*.72,x+9,512);g.fill()
        if(j%13===0)stroke(x+dx,512-h,x+dx*1.03,484-h,6,l)
      }
    }
  })
  return new T.MeshLambertMaterial({map,alphaTest:type==='moss'?.23:.32,side:T.DoubleSide})
}
function crossed(count){
  const p=[],uv=[],idx=[]
  for(let i=0;i<count;i++){
    const a=i*PI/count,x=.5*cos(a),z=.5*sin(a),k=i*4
    p.push(-x,-.5,-z,x,-.5,z,x,.5,z,-x,.5,-z)
    uv.push(0,0,1,0,1,1,0,1);idx.push(k,k+1,k+2,k,k+2,k+3)
  }
  const g=new T.BufferGeometry()
  g.setAttribute('position',new T.Float32BufferAttribute(p,3))
  g.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
  g.setIndex(idx);g.computeVertexNormals()
  return g
}
export function surfaceLibrary(geo){
  const lib={}
  for(const k of ['moss','crown','sedge']){
    geo[k]=crossed(k==='moss'?2:3)
    lib[k]=card(k)
  }
  for(const [k,kind] of Object.entries({flute:'bark',cone:'bark',log:'wood',planks:'wood',roof:'roof',earth:'ground'})){
    lib[k]=new T.MeshLambertMaterial()
    lib[k].userData.kind=kind
  }
  geo.roof=geo.planks=geo.earth=geo.box
  return lib
}
