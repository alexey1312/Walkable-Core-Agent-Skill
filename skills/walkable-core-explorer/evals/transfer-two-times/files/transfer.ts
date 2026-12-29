export type State = {
  amount: number | null;
  phase: "editing" | "sending" | "done";
  error: string | null;
};

export type Event =
  | { type: "setAmount"; amount: number }
  | { type: "submit" }
  | { type: "response"; result: "ok" | "declined" | "timeout" }
  | { type: "reset" };

export type Effect = { type: "run"; id: string; work: () => Promise<Event> };

export const initial: State = { amount: null, phase: "editing", error: null };

/** `api` posts the transfer to the bank. It waits 10 seconds for the answer. */
export function makeUpdate(api: (amount: number) => Promise<"ok" | "declined" | "timeout">) {
  return (state: State, event: Event): [State, Effect[]] => {
    switch (event.type) {
      case "setAmount":
        if (state.phase !== "editing") return [state, []];
        return [{ ...state, amount: event.amount, error: null }, []];
      case "submit": {
        const amount = state.amount;
        if (amount === null || state.phase !== "editing") return [state, []];
        return [
          { ...state, phase: "sending", error: null },
          [{ type: "run", id: "transfer", work: async () => ({ type: "response", result: await api(amount) }) }],
        ];
      }
      case "response":
        if (event.result === "ok") return [{ ...state, phase: "done" }, []];
        return [{ ...state, phase: "editing", error: "Transfer failed. Try again." }, []];
      case "reset":
        return state.phase === "sending" ? [state, []] : [initial, []];
    }
  };
}
