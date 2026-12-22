// All dimensions are in metres. Local forward is -Z.
import * as T from 'three'
const {sin,cos,PI}=Math, tau=PI*2
const V=(...p)=>new T.Vector3(...p)
const leather=0x39291f, dark=0x252323, brass=0xb78c46, linen=0xd7c8a9, walnut=0x673e27
// Indexed, vertex-coloured geometry for repeated small models. No per-part draws.
export class Builder {
  p=[];c=[];idx=[]
  point(x,y,z,col,s=1){
    this.p.push(x,y,z)
    const k=new T.Color(col).multiplyScalar(s)
    this.c.push(k.r,k.g,k.b)
  }
  rings(col,rows,n=8,wrinkle=0) {
    const off=this.p.length/3
    rows.forEach(([y,w,d=w,x=0,z=0],j)=>{
      for(let i=0;i<n;i++){
        const a=tau*i/n, r=1+wrinkle*sin(5*a+11*y)
        this.point(x+cos(a)*r*w,y,z+sin(a)*r*d,col,(j===0?.68:.99)+wrinkle*sin(3*a+2*y))
        const k=off+j*n+i,l=off+j*n+(i+1)%n
        if(j)this.idx.push(k-n,k,l,l,l-n,k-n)
      }
    })
    const top=off+(rows.length-1)*n
    for(let i=1;i<n-1;i++)this.idx.push(off,off+i,off+i+1,top,top+i+1,top+i)
  }
  oval(col,x,y,z,w,h,d,n=7){
    this.rings(col,[-1,-.6,.1,.73,1].map(f=>{
      let k=Math.sqrt(1-.985*f*f)
      return [y+f*h,w*k,d*k,x,z]
    }),n)
  }
  rod(col,start,end,r,endR=r,n=6){
    const a=V(...start),b=V(...end),dir=b.clone().sub(a).normalize()
    const u=V(0,1,0)
    if(Math.abs(dir.y)>.94)u.set(1,0,0)
    u.cross(dir).normalize()
    const v=dir.clone().cross(u)
    const off=this.p.length/3
    for(let j=0;j<=1;j++)for(let i=0;i<n;i++){
      const k=off+i,l=off+(i+1)%n,s=tau*i/n,rad=j?endR:r
      const q=(j?b:a).clone().addScaledVector(u,cos(s)*rad).addScaledVector(v,sin(s)*rad)
      this.point(q.x,q.y,q.z,col,.92+.08*j)
      if(j)this.idx.push(k,l,l+n,l+n,k+n,k)
    }
    for(let i=1;i<n-1;i++)this.idx.push(off,off+i+1,off+i,off+n,off+n+i,off+n+i+1)
  }
  geo(){
    let g=new T.BufferGeometry()
    g.setAttribute('position',new T.Float32BufferAttribute(this.p,3))
    g.setAttribute('color',new T.Float32BufferAttribute(this.c,3))
    g.setIndex(this.idx)
    g.computeVertexNormals()
    return g
  }
}
const cache=new Map()
function cached(name,build){
  if(!cache.has(name)){
    const g=new Builder()
    build(g)
    cache.set(name,g.geo())
  }
  return cache.get(name)
}
export function person(coat,skin,role,hat=dark){
  return cached([coat,skin,role,hat].join('/'),g=>{
    const soldier=role==='line'||role==='defender', crew=role==='crew'||role==='rower'
    const dressed=role==='gown', british=coat===0xac3121
    g.rings(coat,[[.78,.193,.138],[.91,.18,.137],[1.04,.151,.116],[1.25,.199,.138],[1.346,.221,.117],[1.39,.171,.105],[1.435,.073,.066]],10,.036)
    g.rings(soldier?leather:0x79392d,[[.963,.181,.138],[1.027,.175,.131]],10)
    g.rings(soldier?0x383a49:linen,[[1.388,.108,.095],[1.47,.086,.081]],9)
    g.rings(skin,[[1.443,.058,.058],[1.481,.049,.064,0,-.038],[1.52,.073,.088,0,-.024],[1.589,.085,.099,0,-.012],[1.672,.078,.092],[1.704,.039,.055]],9)
    g.oval(skin,0,1.551,-.111,.016,.028,.023,5)
    g.oval(0x402c20,0,1.606,.042,.092,.109,.074)
    for(const a of [-1,1]){
      if(!crew){
        g.oval(dark,.033*a,1.586,-.104,.013,.005,.005,5)
        g.oval(skin,.082*a,1.547,-.002,.014,.027,.021,5)
      }
      let elbow=[a*.254,1.103,crew?-.082:.015]
      let hand=[a*.226,.891,-.094]
      if(role==='rower')hand=[a*.193,1.094,-.30]
      if(role==='line') hand=[a>0?.223:.138,a>0?1.032:1.29,a>0?-.164:-.28]
      if(role==='defender')hand=[a>0?.178:.14,a>0?1.329:1.285,a>0?-.226:-.481]
      if(role==='defender'&&a<0)elbow=[-.054,1.11,-.256]
      g.rod(coat,[a*.179,1.344,0],elbow,.082,.059)
      g.rod(coat,elbow,hand,.063,.046)
      let mid=V(...hand).lerp(V(...elbow),.24).toArray()
      g.rod(soldier?0x293447:linen,mid,hand,.061,.05)
      g.oval(skin,...hand,.042,.063,.046,6)
      if(soldier) {
        g.rod(linen,[a*.151,1.398,-.083],[-a*.126,1.005,-.131],.026,.026,4)
        g.rod(linen,[a*.151,1.398,.074],[-a*.12,1.005,.114],.024,.024,4)
        g.rod(linen,[a*.151,1.398,.074],[a*.151,1.398,-.083],.024,.024,4)
      }
      if(!soldier&&!dressed&&role!=='rower') {
        g.rod(crew?linen:0x6e5b49,[a*.091,.89,0],[a*.106,.411,.01],.099,.068)
        g.rod(leather,[a*.106,.444,.01],[a*.112,.063,0],.074,.055)
        g.oval(leather,a*.112,.062,-.053,.068,.064,.13)
      }
    }
    if(soldier){
      g.rings(hat,[[1.634,.103,.116],[1.823,.123,.135],[1.845,.12,.133]],10)
      g.rings(dark,[[1.624,.103,.112,0,-.046],[1.641,.11,.115,0,-.046]],9)
      g.rings(brass,[[1.794,.126,.138],[1.81,.126,.138]],10)
      g.oval(brass,0,1.72,-.128,.031,.043,.007,6)
      g.oval(british?0xf0e4c6:0xbd5443,.084,1.853,-.034,.035,.062,.035)
      g.oval(brass,0,1.001,-.14,.039,.028,.009,6)
      g.rings(0x473a2a,[[1.004,.156,.065,0,.158],[1.308,.15,.07,0,.162]],6)
      const a=role==='line'?[.244,.741,-.031]:[.19,1.367,.003]
      const b=role==='line'?[.109,2.019,-.606]:[.14,1.31,-1.35]
      const along=f=>V(...a).lerp(V(...b),f).toArray()
      g.rod(walnut,a,along(.87),.042,.015)
      g.rod(0x535452,along(.23),b,.019,.015)
      for(const f of [.38,.58,.82])g.rod(brass,along(f),along(f+.018),.027)
      g.rod(0x929394,b,along(1.21),.012,.001,4)
    }else{
      if(dressed)g.rings(coat,[[.042,.319,.308],[.13,.312,.285],[.8,.202,.167],[.998,.151,.131]],14,.066)
      if(role==='rower') for(const s of [-1,1]){
        g.rod(linen,[s*.084,.854,0],[s*.094,.806,-.34],.091,.067)
        g.rod(0x615342,[s*.094,.806,-.34],[s*.115,.434,-.25],.068,.041)
      }
      g.rings(hat,[[1.617,.105,.123],[1.629,crew?.149:.203,crew?.151:.209],[1.644,.108,.121],[1.724,.095,.109]],10)
      g.rings(0x2e2421,[[1.643,.11,.125],[1.666,.11,.122]],10)
    }
  })
}
export function gaiter(trouser,dir){
  return cached('leg'+trouser+dir,g=>{
    g.rings(trouser,[[-.49,.065,.072],[-.411,.078,.077],[-.29,.081,.087],[0,.096,.11]],7,.04)
    g.rings(leather,[[-.865,.049,.063],[-.777,.06,.07],[-.555,.069,.082],[-.448,.073,.078]],7,.036)
    g.oval(dark,0,-.837,dir*.04,.069,.056,.126)
  })
}
export function artillery(){
  return cached('field piece',g=>{
    const iron=0x383533,wood=0x655539
    g.rod(iron,[-1,0,0],[1,0,0],.092)
    for(let a of [-1,1]){
      for(let i=0;i<18;i++){
        const p=j=>[.87*a,.62*sin(j*tau/18),.62*cos(j*tau/18)]
        if(i%2===0)g.rod(wood,[.87*a,0,0],p(i),.04,.03,5)
        g.rod(wood,p(i),p(i+1),.062)
        g.rod(iron,p(i).map((v,j)=>j?v*1.095:v),p(i+1).map((v,j)=>j?v*1.095:v),.03)
      }
      g.rod(wood,[a*.72,0,0],[a*1.02,0,0],.161,.106)
      g.rod(wood,[a*.35,.332,.33],[a*.28,-.49,-1.8],.166,.1,4)
      g.rod(iron,[a*.41,.37,.13],[a*.21,.37,.13],.096)
    }
    g.rod(iron,[0,.343,-.79],[0,.536,1.675],.24,.153,16)
    for(const z of [-.74,-.61,-.14,.58,1.55]){
      const y=.405+.079*z
      g.rod(0x454337,[0,y,z],[0,y+.007,z+.095],.247-.034*z,undefined,16)
    }
    g.oval(iron,0,.322,-.83,.113,.112,.14)
    g.rod(0x100f0c,[0,.535,1.667],[0,.535,1.682],.104,.104,16)
  })
}
export function barrique(){
  return cached('cask',g=>{
    g.rings(0x99653a,[[-.51,.344],[-.34,.387],[0,.415],[.34,.387],[.51,.344]],16)
    for(let y of [-.435,-.288,.288,.435])g.rings(0x443b30,[[y-.029,Math.abs(y)>.4?.377:.405],[y+.029,Math.abs(y)>.4?.377:.405]],16)
    for(let i=0;i<16;i++){
      let a=tau*i/16
      for(let d of [-1,1])g.rod(0x5e4028,[.415*cos(a),0,.415*sin(a)],[.348*cos(a),.51*d,.348*sin(a)],.008,.006,3)
    }
  })
}
