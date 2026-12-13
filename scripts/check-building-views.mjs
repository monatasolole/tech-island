import fs from 'node:fs';
import assert from 'node:assert/strict';
import { Box3, Vector3, Spherical } from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { buildings } from '../config/buildings.ts';
import { chooseBuildingView, getVisibilityIndex } from '../lib/buildingVisibility.ts';

globalThis.ProgressEvent ??= class ProgressEvent extends Event { constructor(type, values) { super(type); Object.assign(this, values); } };
const building = { id: 'test', name: 'Test', category: 'store', position: [0, 1.75, 0], roofMesh: 'roof' };
const preferred = new Vector3(0, 6, 8);
const empty = { boxes: [], named: new Map() };
assert.ok(chooseBuildingView(empty, building, preferred).offset.distanceTo(preferred) < 1e-6);
const obstacle = { boxes: [new Box3(new Vector3(-2, 0, 2), new Vector3(2, 5, 4))], named: new Map() };
const rotated = chooseBuildingView(obstacle, building, preferred);
assert.ok(rotated.initialBlocked > 0);
assert.equal(rotated.blocked, 0, 'Camera must find an open side around a tall foreground obstacle');

// Read the map transform from the source config without importing Next aliases.
const config = fs.readFileSync(new URL('../config/island.ts', import.meta.url), 'utf8').split('characters:')[0];
const scale = Number(config.match(/scale:\s*([\d.]+)/)[1]);
const position = config.match(/position:\s*\[([^\]]+)\]/)[1].split(',').map(Number);
const buffer = fs.readFileSync(new URL('../public/models/maps/jujutsu_shenanigans_map.glb', import.meta.url));
const size = buffer.readUInt32LE(12);
const json = JSON.parse(buffer.subarray(20, 20 + size).toString());
json.images = []; json.textures = [];
json.materials = (json.materials ?? []).map(m => ({ name: m.name, pbrMetallicRoughness: { baseColorFactor: m.pbrMetallicRoughness?.baseColorFactor } }));
const binary = buffer.subarray(20 + size + 8);
json.buffers = [{ byteLength: binary.length, uri: 'data:application/octet-stream;base64,' + binary.toString('base64') }];
const gltf = await new GLTFLoader().parseAsync(JSON.stringify(json), '');
gltf.scene.scale.setScalar(scale); gltf.scene.position.set(...position);
const index = getVisibilityIndex(gltf.scene);
assert.equal(getVisibilityIndex(gltf.scene), index, 'Static map index should be cached');
let improved = 0;
for (const entry of buildings) {
  assert.ok(index.named.has(entry.roofMesh), `Missing roof mesh: ${entry.id}`);
  const checks = [];
  for (const theta of [0, Math.PI / 2, Math.PI, Math.PI * 1.5]) {
    const view = chooseBuildingView(index, entry, new Vector3().setFromSpherical(new Spherical(30, Math.PI / 4, theta)));
    assert.ok(view.blocked <= view.initialBlocked, `${entry.id} visibility must not get worse`);
    if (view.blocked < view.initialBlocked) improved++;
    checks.push(`${Math.round(view.initialBlocked * 100)}% -> ${Math.round(view.blocked * 100)}%`);
  }
  console.log(entry.id, checks.join(' | '));
}
assert.ok(improved > 0, 'Real map should exercise the occlusion correction');
console.log(`Visibility checks passed: synthetic obstacle + 36 real-map views; ${improved} improved. Bounds are conservative approximations, not pixel-level occlusion.`);
