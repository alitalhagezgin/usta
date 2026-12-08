# Concept cards: state management

Where data lives in the UI, who can change it, and how it stays in sync with
the server. Mostly React; the ideas apply to any client.

Card fields: **What** · **Signals** · **Common mistakes** · **Alternatives** ·
**Related** (decisions-catalog IDs).

## Contents

1. Local component state
2. Lifting state and prop drilling
3. Context
4. Global stores (Zustand, Redux Toolkit, Jotai)
5. Server state and caching
6. URL state
7. Form state
8. Optimistic updates
9. Derived state
10. Persisted state

---

## 1. Local component state

- **What:** state owned by one component (`useState`, `useReducer`). Only that component and its children see it.
- **Signals:** `useState(`, `useReducer(` inside components.
- **Common mistakes:** copying props into state (goes stale); state for values that can be computed (card 9); mutating arrays or objects instead of replacing them.
- **Alternatives:** lift it (card 2) when siblings need it.
- **Related:** D14.

## 2. Lifting state and prop drilling

- **What:** moving state up to the nearest common parent and passing it down as props. Drilling is passing it through many layers that do not use it.
- **Signals:** props passed unchanged through 3+ components; callback props like `onChange` threaded down.
- **Common mistakes:** reaching for a global store at the first sign of drilling; drilling through 6 levels instead of composing components.
- **Alternatives:** component composition (pass children); Context; a store.
- **Related:** D14.

## 3. Context

- **What:** React's way to make a value available to a whole subtree without props.
- **Signals:** `createContext`, `useContext`, `<XProvider>` in layouts or `App`.
- **Common mistakes:** one big context for everything (every consumer re-renders on any change); putting fast-changing values in context; a new object as `value` on every render.
- **Alternatives:** several small contexts; a store with selectors.
- **Related:** D14.

## 4. Global stores (Zustand, Redux Toolkit, Jotai)

- **What:** state outside the component tree that any component can read with a hook and change through actions.
- **Signals:** `create(` from `zustand`, `configureStore`/`createSlice`, `atom(` from `jotai`, a `store/` folder, `useXStore`.
- **Common mistakes:** storing server data with no refresh or invalidation; actions that call `fetch` without checking `res.ok`; selecting the whole store (extra re-renders).
- **Alternatives:** Context for rarely changing values; a server-state library for server data.
- **Related:** D14, D15.

## 5. Server state and caching

- **What:** data owned by the server and only borrowed by the client. It needs fetching, caching, refetching and invalidation.
- **Signals:** `useQuery`, `useSWR`, `queryClient.invalidateQueries`; server components that fetch; `revalidatePath`/`revalidateTag`.
- **Common mistakes:** treating it as client state (stale lists after edits); no loading or error state; double fetching on server and client.
- **Alternatives:** server components with revalidation; a store with manual refresh (more code).
- **Related:** D15.

## 6. URL state

- **What:** state stored in the path or query string (filters, tabs, page number), so it survives reloads and can be shared.
- **Signals:** `useSearchParams`, `searchParams` props, `?page=`, `useParams`, React Router loaders.
- **Common mistakes:** filters in local state that vanish on reload; trusting URL values without validation; redirect targets taken from the URL without checks (open redirect).
- **Alternatives:** local state for throwaway UI; persisted state (card 10).
- **Related:** D23.

## 7. Form state

- **What:** field values, touched/dirty flags, validation errors and submit status.
- **Signals:** controlled inputs, `useForm`, `useActionState`, `<form action=...>`.
- **Common mistakes:** validation only on the client; no pending state (double submits); error messages lost on failed submit.
- **Alternatives:** native forms with server actions; a form library with a schema resolver.
- **Related:** D17, D20.

## 8. Optimistic updates

- **What:** changing the UI before the server confirms, then rolling back if the request fails.
- **Signals:** `set(...)` before `await fetch`; `onMutate` in TanStack Query; `useOptimistic`.
- **Common mistakes:** no rollback; no `res.ok` check, so a 401 or 500 looks like success; the server response never reconciled with local state.
- **Alternatives:** wait for the server and show a pending state; refetch after mutation.
- **Related:** D18.

## 9. Derived state

- **What:** values computed from other state (counts, filtered lists, totals) instead of stored separately.
- **Signals:** `.filter`/`.reduce` in render; selectors; `useMemo`.
- **Common mistakes:** storing a derived value in state and forgetting to update it; `useEffect` that sets state from other state.
- **Alternatives:** compute during render; memoise only when measurably slow.
- **Related:** D14.

## 10. Persisted state

- **What:** state saved in the browser (`localStorage`, `sessionStorage`, IndexedDB, cookies) to survive reloads.
- **Signals:** `localStorage.setItem`, Zustand `persist` middleware, `redux-persist`.
- **Common mistakes:** tokens or personal data in `localStorage` (XSS can read it); hydration mismatches in server-rendered apps; no versioning when the shape changes.
- **Alternatives:** server-side storage; URL state; `HttpOnly` cookies for anything sensitive.
- **Related:** D24.
