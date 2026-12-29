import { initial, makeUpdate, type Answer, type Event, type State, type Version } from "./checkout.ts";
import { walk, type Move, type Report } from "./walker.ts";

type Request = {
  /** The server took the order. The app does not know it yet. */
  readonly isAccepted: boolean;
  /** The app still waits. A cancel ends the wait, and it does not stop the server. */
  readonly isHeard: boolean;
};

/**
 * The state of the screen and of the things around it: the requests and the server.
 * `update` is the real one. Only the answers of the opaque effects are written by hand.
 */
export type World = {
  readonly state: State;
  readonly requests: readonly Request[];
  /** The app got an answer, or gave up, and did not tell the person about an accepted order. */
  readonly isSilent: boolean;
  /** An answer to an old request changed the screen of a different order. */
  readonly isMixedUp: boolean;
};

export const noLostOrder = "no order is lost";
export const oneRequest = "one request at a time";
export const noMixUp = "a late answer changes nothing";

const rules: Record<string, (world: World) => boolean> = {
  [noLostOrder]: (world) => !world.isSilent && !world.requests.some((it) => it.isAccepted && !it.isHeard),
  [oneRequest]: (world) => world.requests.filter((it) => it.isHeard).length <= 1,
  [noMixUp]: (world) => !world.isMixedUp,
};

const events: [string, Event][] = [
  ["open A", { type: "open", order: "A" }],
  ["open B", { type: "open", order: "B" }],
  ["confirm", { type: "confirm" }],
  ["cancel", { type: "cancel" }],
];

/** Set `deliversLateAnswers` when the runtime can deliver the answer of a cancelled effect. */
export function walkCheckout(
  version: Version,
  { deliversLateAnswers = false, only }: { deliversLateAnswers?: boolean; only?: string } = {},
): Report<World> {
  const update = makeUpdate(version);

  /** Calls the real `update` and notes the effects by their identifiers. */
  const apply = (world: World, event: Event): World => {
    const [state, effects] = update(world.state, event);
    let requests = world.requests;
    for (const effect of effects) {
      requests = effect.type === "run"
        ? [...requests, { isAccepted: false, isHeard: true }]
        : requests.map((it) => ({ ...it, isHeard: false }));
    }
    return { ...world, state, requests };
  };

  /** Each thing that can happen now. The order decides between traces of the same length. */
  const moves = (world: World): Move<World>[] => {
    const result: Move<World>[] = [];
    world.requests.forEach((request, index) => {
      if (request.isAccepted) return;
      const requests = world.requests.map((it, at) => (at === index ? { ...it, isAccepted: true } : it));
      result.push(["server accepts", { ...world, requests }]);
    });
    world.requests.forEach((request, index) => {
      if (!request.isHeard && !deliversLateAnswers) return;
      // The answer must agree with the server, but a lost connection is always possible.
      const answers: Answer[] = [request.isAccepted ? "accepted" : "rejected", "no answer"];
      for (const answer of answers) {
        const rest = { ...world, requests: world.requests.filter((_, at) => at !== index) };
        const next = apply(rest, { type: "answer", answer });
        if (request.isHeard) {
          const told = next.state.notice === "sent" || next.state.notice === "unknown";
          result.push([`answer: ${answer}`, { ...next, isSilent: next.isSilent || (request.isAccepted && !told) }]);
        } else {
          const changed = JSON.stringify(next.state) !== JSON.stringify(world.state);
          result.push([`late answer: ${answer}`, { ...next, isMixedUp: next.isMixedUp || changed }]);
        }
      }
    });
    for (const [label, event] of events) result.push([label, apply(world, event)]);
    return result;
  };

  return walk<World>({
    start: { state: initial, requests: [], isSilent: false, isMixedUp: false },
    moves,
    rules: only ? { [only]: rules[only]! } : rules,
    goals: {
      "an order is sent": (world) => world.state.notice === "sent",
      "the person sees the warning": (world) => world.state.notice === "unknown",
    },
  });
}

// Usage: node world.ts buggy|fixed
if (import.meta.main) {
  const report = walkCheckout(process.argv[2] === "fixed" ? "fixed" : "buggy");
  console.log(JSON.stringify({ states: report.nodes, complete: report.isComplete, rule: report.rule, trace: report.trace }));
}
