import {
  type CSSProperties,
  useEffect,
  useState,
  useSyncExternalStore,
} from "react";

/**
 * The scenes' React kit; the verbs are the classes in `scene.css`.
 *
 * A scene is a drawing in `cqw`, so one drawing fits a phone and a desktop,
 * and it plays in takes: what a take adds sits on a take layer keyed on
 * `useLoop`, so each take remounts it and its CSS animations restart.
 */

/** An element's beat: when in the take it moves, in ms. */
export const delay = (ms: number): CSSProperties => ({
  animationDelay: `${ms}ms`,
});

/**
 * Counts a scene's takes, one every `ms`. Put the count in a `key` and that
 * subtree remounts, restarting its CSS animations.
 */
export function useLoop(ms: number) {
  const [run, setRun] = useState(0);
  useEffect(() => {
    // Under reduced motion nothing moves, so nothing is swapped either.
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const id = setInterval(() => setRun((r) => r + 1), ms);
    return () => clearInterval(id);
  }, [ms]);
  return run;
}

const subscribe = () => () => {
  // Nothing to unsubscribe from: the value flips once, at hydration.
};

/**
 * `false` on the server and through the hydrating render, `true` after it.
 * Only a page that can start the next take lets this one fade: gate
 * `scene-leave` on it, and a page whose script never runs keeps the finished
 * take.
 */
export function useMounted() {
  return useSyncExternalStore(
    subscribe,
    () => true,
    () => false,
  );
}

/** Eight rays round a 32-unit mark, from just outside it outward. */
const BURST = Array.from({ length: 8 }, (_, i) => {
  const a = (i * Math.PI) / 4 + Math.PI / 8;
  const at = (r: number) => [16 + r * Math.cos(a), 16 + r * Math.sin(a)];
  return [...at(21), ...at(30)].map((n) => Math.round(n * 10) / 10);
});

/** Rays thrown out of the centre of a `viewBox="0 0 32 32"` svg, in its ink. They rest gone. */
export function Rays({ at }: { at: number }) {
  return BURST.map(([x1, y1, x2, y2]) => (
    <line
      className="scene-burst"
      key={`${x1} ${y1}`}
      pathLength={1}
      stroke="currentColor"
      strokeDasharray="0.5 1.5"
      strokeDashoffset={-1.2}
      strokeLinecap="round"
      strokeWidth={2}
      style={delay(at)}
      x1={x1}
      x2={x2}
      y1={y1}
      y2={y2}
    />
  ));
}

/** The delivered mark: a disc pops in, its check draws, rays leave it. `className` places and sizes it. */
export function Mark({
  at,
  className = "",
}: {
  at: number;
  className?: string;
}) {
  return (
    <span className={`scene-mark scene-bounce ${className}`} style={delay(at)}>
      <svg viewBox="0 0 32 32">
        <Rays at={at + 200} />
        <circle cx={16} cy={16} fill="currentColor" r={16} />
        <path
          className="scene-draw"
          d="M9.5 16.5l4.5 4.5 8.5-9.5"
          pathLength={1}
          stroke="#fff"
          strokeDasharray="1 2"
          strokeLinecap="round"
          strokeLinejoin="round"
          strokeWidth={3}
          style={delay(at + 250)}
        />
      </svg>
    </span>
  );
}

/** A ring leaves the point that was just pressed. `className` centres it on that point. */
export function Tap({
  at,
  className = "",
}: {
  at: number;
  className?: string;
}) {
  return (
    <span className={`scene-tap scene-ripple ${className}`} style={delay(at)} />
  );
}
