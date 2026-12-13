import assert from 'node:assert/strict';
import { cityRoads } from '../config/roads.ts';
import { buildRoadGraph, chooseNextRoad, roadKey } from '../lib/roadNavigation.ts';

const graph = buildRoadGraph(cityRoads);
const reachable = new Set([cityRoads.start]);
const queue = [cityRoads.start];
for (const node of queue) for (const neighbor of graph.get(node)) {
  if (!reachable.has(neighbor)) { reachable.add(neighbor); queue.push(neighbor); }
}
assert.equal(reachable.size, Object.keys(cityRoads.nodes).length, 'Every street junction must be reachable');
for (const [a, b] of cityRoads.edges) {
  const from = cityRoads.nodes[a], to = cityRoads.nodes[b];
  assert.ok(from && to, 'Edge endpoints must exist');
  assert.ok(from[0] === to[0] || from[2] === to[2], 'Streets must not cut diagonally across a block');
}
for (let seed = 1; seed <= 20; seed++) {
  let state = seed;
  const random = () => ((state = (Math.imul(state, 1664525) + 1013904223) >>> 0) / 4294967296);
  const visits = new Map();
  let current = cityRoads.start, previous = null;
  for (let i = 0; i < 2000; i++) {
    const next = chooseNextRoad(graph, current, previous, visits, random);
    assert.ok(graph.get(current).includes(next), 'Boby must stay on a connected road');
    if (graph.get(current).length > 1) assert.notEqual(next, previous, 'No immediate U-turn at a junction');
    const key = roadKey(current, next);
    visits.set(key, (visits.get(key) ?? 0) + 1);
    previous = current; current = next;
  }
  assert.equal(visits.size, cityRoads.edges.length, `All streets should be explored (seed ${seed})`);
}
const deadEnd = new Map([['a', ['b']], ['b', ['a']], ['isolated', []]]);
assert.equal(chooseNextRoad(deadEnd, 'b', 'a', new Map()), 'a');
assert.equal(chooseNextRoad(deadEnd, 'isolated', null, new Map()), null);
console.log(`Road navigation OK: ${graph.size} junctions, ${cityRoads.edges.length} streets, all covered across 20 seeded walks.`);
