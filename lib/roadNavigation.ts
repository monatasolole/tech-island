import type { RoadNetwork } from "@/types/island";

export const roadKey = (a: string, b: string) => [a, b].sort().join("|");

export function buildRoadGraph(network: RoadNetwork) {
  const graph = new Map<string, string[]>();
  for (const id of Object.keys(network.nodes)) graph.set(id, []);
  for (const [a, b] of network.edges) {
    const from = network.nodes[a];
    const to = network.nodes[b];
    if (!from || !to || a === b || from.every((value, i) => value === to[i])) continue;
    if (!graph.get(a)!.includes(b)) graph.get(a)!.push(b);
    if (!graph.get(b)!.includes(a)) graph.get(b)!.push(a);
  }
  return graph;
}

// Random tie breaking with a preference for less-visited streets. Avoid
// immediate U-turns when another exit exists; reverse at dead ends.
export function chooseNextRoad(graph: Map<string, string[]>, current: string, previous: string | null, visits: Map<string, number>, random = Math.random) {
  const exits = graph.get(current) ?? [];
  const forward = exits.filter(id => id !== previous);
  const choices = forward.length ? forward : exits;
  if (!choices.length) return null;
  const leastVisits = Math.min(...choices.map(id => visits.get(roadKey(current, id)) ?? 0));
  const candidates = choices.filter(id => (visits.get(roadKey(current, id)) ?? 0) === leastVisits);
  return candidates[Math.min(candidates.length - 1, Math.floor(random() * candidates.length))];
}
