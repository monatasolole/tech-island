import assert from 'node:assert/strict';
import fs from 'node:fs';
import { AnimationMixer, Texture } from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { clone } from 'three/examples/jsm/utils/SkeletonUtils.js';
import { defaultDoctorAppearance, doctorMeshAppearance, doctorParts } from '../config/doctorAppearance.ts';
import { applyMeshAppearance } from '../lib/meshAppearance.ts';

globalThis.ProgressEvent ??= class extends Event {};
const buffer = fs.readFileSync(new URL('../public/models/characters/Doctor.glb', import.meta.url));
const length = buffer.readUInt32LE(12);
const json = JSON.parse(buffer.subarray(20, 20 + length));
// Geometry/skeleton checks do not require browser texture decoding.
json.images = []; json.textures = [];
json.materials = json.materials.map((material) => ({ name: material.name, pbrMetallicRoughness: { roughnessFactor: 0.77 } }));
const binary = buffer.subarray(28 + length);
json.buffers = [{ byteLength: binary.length, uri: 'data:application/octet-stream;base64,' + binary.toString('base64') }];
const gltf = await new GLTFLoader().parseAsync(JSON.stringify(json), '');
const texture = new Texture();
gltf.scene.traverse((object) => { if (object.isMesh) object.material.map = texture; });
const instance = clone(gltf.scene);
const untouched = clone(gltf.scene);
for (const names of Object.values(doctorParts)) for (const name of names) {
  assert.ok(instance.getObjectByName(name)?.isSkinnedMesh, `Missing skinned part: ${name}`);
}
const coat = instance.getObjectByName(doctorParts.coat[0]);
const sharedMaterial = coat.material;
let disposed = false;
let restore = applyMeshAppearance(instance, doctorMeshAppearance({
  ...defaultDoctorAppearance, hairstyle: 'bald', coatColor: 'sea-green',
  shirtColor: 'rose', wearTie: false, wearStethoscope: false, wearBadge: false,
}));
coat.material.addEventListener('dispose', () => { disposed = true; });
for (const name of doctorParts.coat) {
  const part = instance.getObjectByName(name);
  assert.equal(part.material.color.getHexString(), '55968d');
  assert.equal(part.material.map, null);
  assert.notEqual(part.material, sharedMaterial);
}
assert.equal(instance.getObjectByName(doctorParts.shirt[0]).material.color.getHexString(), 'b97e87');
for (const group of ['hair', 'tie', 'stethoscope', 'badge']) for (const name of doctorParts[group]) {
  assert.equal(instance.getObjectByName(name).visible, false);
  assert.equal(untouched.getObjectByName(name).visible, true, 'A second instance must remain unchanged');
}
assert.equal(sharedMaterial.map, texture, 'Cached atlas must not be changed/disposed');
// All four rigged clips remain usable after appearance edits.
const mixer = new AnimationMixer(instance);
for (const name of ['Walk', 'Idle', 'Run', 'Wave']) {
  const clip = gltf.animations.find((item) => item.name === name);
  assert.ok(clip);
  const action = mixer.clipAction(clip).play();
  mixer.update(0.2);
  assert.ok(action.isRunning());
  action.stop();
}
restore();
assert.ok(disposed, 'Replaced instance materials must be disposed on cleanup');
assert.equal(coat.material, sharedMaterial);
assert.equal(coat.material.map, texture);
restore = applyMeshAppearance(instance, doctorMeshAppearance(defaultDoctorAppearance));
for (const name of [...doctorParts.hair, ...doctorParts.tie, ...doctorParts.stethoscope, ...doctorParts.badge]) assert.equal(instance.getObjectByName(name).visible, true);
assert.equal(coat.material, sharedMaterial, 'Original restores the exact original material');
restore();
console.log('Doctor appearance OK: actual GLB parts, coat/sleeve colors, atlas isolation, accessories, four animations and reset cleanup.');
