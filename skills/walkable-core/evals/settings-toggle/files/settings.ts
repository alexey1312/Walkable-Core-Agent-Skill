export type State = { theme: "light" | "dark" | "system"; isCompact: boolean };
export type Event = { type: "setTheme"; theme: State["theme"] } | { type: "setCompact"; isCompact: boolean };

export const initial: State = { theme: "system", isCompact: false };

export function update(state: State, event: Event): State {
  switch (event.type) {
    case "setTheme": return { ...state, theme: event.theme };
    case "setCompact": return { ...state, isCompact: event.isCompact };
  }
}

export const save = (state: State) => localStorage.setItem("settings", JSON.stringify(state));
