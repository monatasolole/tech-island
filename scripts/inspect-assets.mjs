import fs from 'node:fs';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { Box3, Vector3, Raycaster, AnimationMixer } from 'three';
import assert from 'node:assert/strict';
globalThis.ProgressEvent ??= class ProgressEvent extends Event { constructor(type, data) { super(type); Object.assign(this, data); } };

const files = process.argv.includes('--duck') ? ['characters/duck_walk_free.glb'] : ['characters/pinguin_boby.glb', 'maps/jujutsu_shenanigans_map.glb'];
for (const file of files) {
  const buffer = fs.readFileSync(new URL('../public/models/' + file, import.meta.url));
  const jsonSize = buffer.readUInt32LE(12);
  const json = JSON.parse(buffer.subarray(20, 20 + jsonSize).toString());
  // Diagnostic geometry load only; skip browser-only texture decoding.
  json.images = []; json.textures = [];
  json.materials = (json.materials ?? []).map(m => ({ name: m.name, pbrMetallicRoughness: { baseColorFactor: m.pbrMetallicRoughness?.baseColorFactor } }));
  const binary = buffer.subarray(20 + jsonSize + 8);
  json.buffers = [{ byteLength: binary.length, uri: 'data:application/octet-stream;base64,' + binary.toString('base64') }];
  const gltf = await new GLTFLoader().parseAsync(JSON.stringify(json), '');
  gltf.scene.updateMatrixWorld(true);
  const bounds = new Box3().setFromObject(gltf.scene);
  console.log(file, 'bounds', bounds.min.toArray(), bounds.max.toArray(), 'size', bounds.getSize(new Vector3()).toArray());
  if (process.argv.includes('--duck')) {
    const snapshot = () => {
      const values = [];
      gltf.scene.traverse(node => values.push(...node.position.toArray(), ...node.quaternion.toArray(), ...node.scale.toArray()));
      return values;
    };
    const original = snapshot();
    const mixer = new AnimationMixer(gltf.scene);
    const action = mixer.clipAction(gltf.animations.find(clip => clip.name === 'walk'));
    action.play(); mixer.update(0.3);
    assert.notDeepEqual(snapshot(), original, 'Walking must animate the model');
    mixer.stopAllAction();
    const restored = snapshot();
    assert.ok(restored.every((value, i) => Math.abs(value - original[i]) < 0.000001), 'Stopping must restore the exported static pose');
    action.reset().play(); mixer.update(0.3);
    assert.notDeepEqual(snapshot(), original, 'Walking must restart after static pose');
    console.log('Duckey animation toggle verified: walk -> static pose -> walk');
  }
  if (file.startsWith('maps')) {
    const size = bounds.getSize(new Vector3());
    const scale = 24 / Math.max(size.x, size.z);
    const center = bounds.getCenter(new Vector3());
    gltf.scene.scale.setScalar(scale);
    gltf.scene.position.set(-center.x * scale, -bounds.min.y * scale, -center.z * scale);
    gltf.scene.updateMatrixWorld(true);
    if (process.argv.includes('--roads')) {
      gltf.scene.traverse(child => {
        if (!child.isMesh) return;
        const box = new Box3().setFromObject(child);
        if (child.name.includes('Part215Mtl')) console.log(child.name, box.min.toArray().map(n=>+n.toFixed(3)), box.max.toArray().map(n=>+n.toFixed(3)));
      });
      continue;
    }
    const ray = new Raycaster();
    console.log('scale/position', scale, gltf.scene.position.toArray());
    const heights = new Map();
    for (let z = -3; z <= -3; z += 1) {
      let row = '';
      for(let x = -10; x <= 10; x += 0.5) {
        ray.set(new Vector3(x, 30, z), new Vector3(0,-1,0));
        const hit = ray.intersectObject(gltf.scene, true)[0];
        const y = hit ? Math.round(hit.point.y * 10) / 10 : null;
        if(y !== null) heights.set(y, (heights.get(y) ?? 0) + 1);
        if (x >= -6.5 && x <= 6.5) console.log('road sample', x, z, hit?.point.y, hit?.object.name);
        row += !hit ? ' ' : hit.point.y > 3.5 ? '#' : hit.point.y > 3 ? '+' : '.';
      }
      console.log(z.toFixed(1), row);
    }
    console.log('heights', [...heights].sort((a,b)=>b[1]-a[1]).slice(0,12));
  }
}
