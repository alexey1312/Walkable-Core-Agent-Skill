export type Move<Node> = readonly [label: string, node: Node];

export type Report<Node> = {
  nodes: number;
  depth: number;
  /** The rule that failed, or null. */
  rule: string | null;
  /** The labels of the moves from the start to the violation. */
  trace: string[];
  /** The node after each move of the trace. */
  path: Node[];
  /** The goals that no node reached. A rule about a thing that never happens proves nothing. */
  missedGoals: string[];
  /** false when the walk stopped at the limit. Then "no violation" is not a result. */
  isComplete: boolean;
};

export type Walk<Node> = {
  start: Node;
  moves: (node: Node) => Move<Node>[];
  rules: Record<string, (node: Node) => boolean>;
  goals?: Record<string, (node: Node) => boolean>;
  limit?: number;
  /** Equal nodes must give equal keys. The default needs plain data with a fixed order of the fields. */
  key?: (node: Node) => string;
};

/**
 * Visits each node that the moves can reach, the nearest nodes first.
 * Thus the first violation has the shortest trace. Copy this file into the tests of a project.
 */
export function walk<Node>({ start, moves, rules, goals = {}, limit = 100_000, key = JSON.stringify }: Walk<Node>): Report<Node> {
  const nodes = [start];
  const seen = new Set([key(start)]);
  const origin: ({ parent: number; label: string } | null)[] = [null];
  const depths = [0];
  const report: Report<Node> = {
    nodes: 0, depth: 0, rule: null, trace: [], path: [], missedGoals: Object.keys(goals), isComplete: false,
  };

  const check = (index: number): boolean => {
    const node = nodes[index]!;
    report.nodes = nodes.length;
    report.depth = Math.max(report.depth, depths[index]!);
    report.missedGoals = report.missedGoals.filter((name) => !goals[name]!(node));
    const broken = Object.entries(rules).find(([, holds]) => !holds(node));
    if (!broken) return true;
    report.rule = broken[0];
    let current = index;
    for (let step = origin[current]; step; step = origin[current]) {
      report.trace.unshift(step.label);
      report.path.unshift(nodes[current]!);
      current = step.parent;
    }
    return false;
  };

  if (!check(0)) return report;
  for (let next = 0; next < nodes.length; next++) {
    for (const [label, node] of moves(nodes[next]!)) {
      const id = key(node);
      if (seen.has(id)) continue;
      if (nodes.length >= limit) return report;
      seen.add(id);
      nodes.push(node);
      origin.push({ parent: next, label });
      depths.push(depths[next]! + 1);
      if (!check(nodes.length - 1)) return report;
    }
  }
  report.isComplete = true;
  return report;
}
