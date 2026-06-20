/**
 * BaseStore<T> — shared state shape that all Zustand stores extend.
 * Zustand stores are plain objects/functions rather than classes, so this
 * is expressed as a TypeScript interface (the "abstract class" contract)
 * that every concrete store's state must satisfy, plus a helper for the
 * common loading/error setters.
 */
export interface BaseStoreState {
  isLoading: boolean;
  error: string | null;
}

export interface BaseStoreActions {
  setLoading: (loading: boolean) => void;
  setError: (message: string | null) => void;
}

export type BaseStore<T> = BaseStoreState & BaseStoreActions & T;

/** Reusable slice creator for the shared loading/error state + actions. */
export function createBaseSlice(
  set: (partial: Partial<BaseStoreState>) => void
): BaseStoreState & BaseStoreActions {
  return {
    isLoading: false,
    error: null,
    setLoading: (loading: boolean) => set({ isLoading: loading }),
    setError: (message: string | null) => set({ error: message }),
  };
}
