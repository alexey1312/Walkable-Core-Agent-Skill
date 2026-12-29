// The screen that sends one order. This file is the code under test, not a model of it.
export type Order = "A" | "B";

/** What the app knows after a request. After "no answer", the server can have the order. */
export type Answer = "accepted" | "rejected" | "no answer";

export type State = {
  readonly order: Order | null;
  readonly isSending: boolean;
  /** "unknown" warns the person: the server can have the order. */
  readonly notice: "sent" | "rejected" | "unknown" | null;
};

export type Event =
  // What a person does.
  | { type: "confirm" }
  | { type: "cancel" }
  // What the app receives.
  | { type: "open"; order: Order }
  | { type: "answer"; answer: Answer };

/** Work that the runtime does after the state change. The function is opaque: a test sees only the identifier. */
export type Effect =
  | { type: "run"; id: string; work: () => Promise<Event> }
  | { type: "cancel"; id: string };

export type Version = "buggy" | "fixed";

export const initial: State = { order: null, isSending: false, notice: null };

/** The only function that changes the state. */
export function makeUpdate(version: Version, send: (order: Order) => Promise<Answer> = async () => "no answer") {
  return (state: State, event: Event): [State, Effect[]] => {
    switch (event.type) {
      case "open":
        if (state.order === event.order) return [state, []];
        // The server can have the order already. A cancel stops only the wait for the answer.
        if (version === "fixed" && state.isSending) return [state, []];
        return [{ ...initial, order: event.order }, [{ type: "cancel", id: "send" }]];
      case "confirm": {
        const order = state.order;
        if (order === null || state.isSending) return [state, []];
        const work = async (): Promise<Event> => ({ type: "answer", answer: await send(order) });
        return [{ ...state, isSending: true, notice: null }, [{ type: "run", id: "send", work }]];
      }
      case "cancel":
        return [state.isSending ? state : initial, []];
      case "answer":
        if (event.answer === "accepted") return [{ ...initial, notice: "sent" }, []];
        return [{ ...state, isSending: false, notice: event.answer === "rejected" ? "rejected" : "unknown" }, []];
    }
  };
}
