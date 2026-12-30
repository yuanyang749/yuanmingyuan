// SPDX-FileCopyrightText: 2026 Delroy
// SPDX-License-Identifier: MIT
import * as T from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js'

const canvas = document.querySelector('canvas')
const next = document.querySelector('#next'), reset = document.querySelector('#reset')
const renderer = new T.WebGLRenderer({ canvas, antialias: true })
renderer.toneMapping = T.ACESFilmicToneMapping
renderer.shadowMap.enabled = true
renderer.shadowMap.type = T.PCFSoftShadowMap
const scene = new T.Scene()
const camera = new T.PerspectiveCamera(36, 1, .01, 12)
const controls = new OrbitControls(camera, canvas)
controls.target.set(0, .118, 0)
controls.minDistance = .34
controls.maxDistance = 1.5
controls.minPolarAngle = .1
controls.maxPolarAngle = Math.PI * .49
controls.enablePan = false
scene.background = new T.Color(0x0e2329)
scene.fog = new T.FogExp2(scene.background, .49)
const pmrem = new T.PMREMGenerator(renderer)
const room = new RoomEnvironment()
scene.environment = pmrem.fromScene(room, .04).texture
scene.environmentIntensity = .47
room.dispose()
pmrem.dispose()
const key = new T.DirectionalLight(0xffebce, .95)
key.position.set(-.45, .86, .48)
key.castShadow = true
key.shadow.mapSize.set(1536, 1536)
Object.assign(key.shadow.camera, { left: -.45, right: .45, bottom: -.45, top: .45, near: .05, far: 2 })
key.shadow.normalBias = .00065
key.shadow.bias = -.00008
const floor = new T.Mesh(new T.PlaneGeometry(12, 12),
  new T.MeshStandardMaterial({color:0x163b43, roughness:.75}))
floor.rotation.x = -Math.PI / 2
floor.receiveShadow = true
const rim = new T.SpotLight(0xffecd9, 2.7, 2, .69, 1)
rim.position.set(.39, .56, -.35)
scene.add(floor, key, rim)

const {scene: model} = await new GLTFLoader().loadAsync('./case.glb')
model.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true })
scene.add(model)
const [lid, jade, rest, grip] = ['LidPivot','Jade','Rest','Grip'].map(name => model.getObjectByName(name))
if (!lid || !rest || !jade || jade.parent !== rest.parent || !grip || grip.parent !== jade) {
  document.querySelector('#notice').textContent = '请用 game_prop.py 生成玉匣，检查铰链、玉璧、归位点和抓取点。'
  throw Error('Invalid case hierarchy')
}
const labels = ['开匣', '取璧', '放回', '合匣']
const closed = lid.quaternion.clone(), axis = new T.Vector3(1, 0, 0)
const render = () => renderer.render(scene, camera)
let state = 0, animation = 0
function pose(open, lift) {
  lid.quaternion.copy(closed)
  lid.rotateOnAxis(axis, -open * 100 * Math.PI / 180)
  jade.position.copy(rest.position)
  jade.quaternion.copy(rest.quaternion)
  // Keep the disk level until its bottom edge clears the rim.
  const turn = T.MathUtils.smoothstep(lift, .4, 1)
  jade.position.y += lift * .155
  jade.position.z += turn * .095
  jade.rotateOnAxis(axis, turn * 1.08)
  render()
}
function ready(index) {
  state = index
  next.textContent = labels[state] + '  E'
  next.disabled = false
  animation = 0
}
function advance() {
  if (animation) return
  next.disabled = true
  const start = performance.now()
  function step(now) {
    const u = T.MathUtils.clamp((now - start) / (state % 2 ? 820 : 940), 0, 1)
    const t = T.MathUtils.smootherstep(u, 0, 1)
    const open = [t, 1, 1, 1 - t][state]
    const lift = [0, t, 1 - t, 0][state]
    pose(open, lift)
    if (u < 1) animation = requestAnimationFrame(step)
    else ready((state + 1) % labels.length)
  }
  animation = requestAnimationFrame(step)
}
function restart() {
  cancelAnimationFrame(animation)
  ready(0)
  camera.position.set(.325, .414, .596)
  controls.update()
  pose(0, 0)
}
function resize() {
  camera.aspect = innerWidth / innerHeight
  camera.fov = Math.max(43, 2 * Math.atan(.316 / camera.aspect) * 180 / Math.PI)
  camera.updateProjectionMatrix()
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2))
  renderer.setSize(innerWidth, innerHeight)
  render()
}
controls.addEventListener('change', render)
next.onclick = advance
reset.onclick = restart
addEventListener('keydown', e => {
  if (e.repeat || e.ctrlKey || e.altKey || e.metaKey) return
  if (e.code === 'KeyE') advance()
  if (e.code === 'KeyR') restart()
})
addEventListener('resize', resize)
document.querySelector('#notice').hidden = true
reset.disabled = false
resize()
restart()
