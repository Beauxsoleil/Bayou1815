import * as T from 'three'
const down = new T.Vector3(0,-1,0)
const V = (...p)=>new T.Vector3(...p)
export function fitPlayer(model,body){
  // Blender rotations are neutral. Keep the authored joint origins.
  function attach(name,parent){
    const node=model.getObjectByName(name)
    const p=node.position.clone()
    parent.add(node)
    node.position.sub(parent.userData.origin || V(0,.89,0))
    node.userData.origin=p
    return node
  }
  const torso=attach('Coat',body)
  const head=attach('Head',torso)
  const limbs=['L','R'].map((side,i)=>{
    const leg=attach('Breeches'+side,body)
    const shin=attach('Boot'+side,leg)
    const arm=attach('Sleeve'+side,torso)
    const elbow=attach('Cuff'+side,arm)
    return {leg,shin,arm,elbow,s:i*2-1}
  })
  return (walk,sw,t,vel,paddle,orbit)=>{
    torso.rotation.set(walk?.065:.13+.068*sw,walk?.092*sw:-.22*sw,0)
    head.rotation.y=-torso.rotation.y*.72+T.MathUtils.clamp(-orbit*.46,-.7,.7)
    head.rotation.x=-torso.rotation.x*.71+.023*Math.sin(t*2.4)
    for(const {leg,shin,arm,elbow,s} of limbs){
      leg.rotation.x=walk?.49*sw*s:1.48
      shin.rotation.x=walk?-.64*Math.max(0,-sw*s):-.99
      if(walk){
        arm.rotation.set(-.44*sw*s+.045,0,s*.105)
        elbow.rotation.set(.23+.15*Math.max(0,-sw*s),0,0)
      }else{
        // Two-link arm solver. Grip targets live on the paddle shaft.
        const grip=V(0,0,s===1?-.105:-.777).applyQuaternion(paddle.quaternion)
        grip.add(paddle.position).sub(body.position).applyQuaternion(torso.quaternion.clone().invert())
        const aim=grip.sub(arm.position)
        const len=T.MathUtils.clamp(aim.length(),.10,.621)
        aim.normalize()
        const side=V(.76*s,-1,.44)
        side.addScaledVector(aim,-aim.dot(side)).normalize()
        const u=(.291**2-.335**2+len**2)/(2*len)
        const mid=aim.clone().multiplyScalar(u).addScaledVector(side,Math.sqrt(Math.max(0,.291**2-u*u)))
        arm.quaternion.setFromUnitVectors(down,mid.clone().normalize())
        const lower=aim.multiplyScalar(len).sub(mid).normalize().applyQuaternion(arm.quaternion.clone().invert())
        elbow.quaternion.setFromUnitVectors(down,lower)
      }
    }
  }
}
