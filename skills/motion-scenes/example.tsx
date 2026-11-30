import { type CSSProperties } from "react";

import { delay, Mark, Tap, useLoop, useMounted } from "./scene";

/**
 * A whole scene, to copy the shape of: "a file is dropped, it uploads, its
 * row appears in the list". Styled with Tailwind classes here; the method
 * only needs absolute positions and sizes in `cqw`.
 */

/**
 * One take, in ms: the file is tossed into the drop zone, the bar fills, the
 * first row of the list becomes the file, the mark lands, then the take fades.
 */
const TAKE = 6500;
const DROP_AT = 300;
/** A toss lands 85% of the way through its 750ms. */
const LANDS = 640;
const UPLOAD_AT = 1200;
const UPLOAD_MS = 1100;
const ROW_AT = UPLOAD_AT + UPLOAD_MS + 100;
const DONE_AT = ROW_AT + 700;
const LEAVE_AT = TAKE - 700;

/** The files the scene plays through, one a take. */
const NAMES = ["report.pdf", "slides.pdf", "photo.png"];

const CARD =
  "absolute rounded-[4cqw] bg-white ring-1 ring-black/5 dark:bg-neutral-900 dark:ring-white/10";
/** A line of text the scene does not need you to read. */
const BAR = "absolute h-[1.6cqw] rounded-full bg-current/10";

function UploadScene() {
  const run = useLoop(TAKE);
  // Only a page that can start the next take lets this one fade.
  const live = useMounted();
  const name = NAMES[run % NAMES.length] ?? "";

  return (
    // The stage: a container, then one box whose height sets the aspect.
    <div className="@container mx-auto w-full max-w-md">
      <div className="relative h-[56cqw] text-[length:3.4cqw] leading-none">
        {/* Base layer: what is there before a take and stays between takes. */}
        <div className="absolute top-[6cqw] left-[6cqw] h-[44cqw] w-[40cqw] rounded-[4cqw] border border-dashed border-current/25" />
        <svg
          className="absolute top-[17cqw] left-[21cqw] size-[10cqw] fill-none stroke-current opacity-30"
          strokeLinecap="round"
          strokeLinejoin="round"
          strokeWidth={2}
          viewBox="0 0 24 24"
        >
          <path d="M12 19V6M6 12l6-6 6 6" />
        </svg>
        <span className={`${BAR} top-[41cqw] left-[12cqw] w-[28cqw]`} />
        <div className={`${CARD} top-[6cqw] left-[54cqw] h-[44cqw] w-[40cqw]`}>
          {[0, 1, 2].map((i) => (
            <span key={i}>
              <span
                className="absolute left-[4cqw] size-[7cqw] rounded-[1.6cqw] bg-current/10"
                style={{ top: `${5 + 12.5 * i}cqw` }}
              />
              <span
                className={`${BAR} left-[14cqw] w-[18cqw]`}
                style={{ top: `${7.7 + 12.5 * i}cqw` }}
              />
            </span>
          ))}
        </div>

        {/*
          Take layer: everything one take adds. Keyed on `run`, so a new take
          remounts it and its animations restart; it fades just before. Each
          part is styled as it looks when the take is over; its verb and its
          beat say how and when it gets there.
        */}
        <div
          className={`absolute inset-0 ${live ? "scene-leave" : ""}`}
          key={run}
          style={delay(LEAVE_AT)}
        >
          {/* The file is tossed in: x on the outer span, y on the inner. It covers the arrow. */}
          <span
            className="scene-toss-x absolute top-[14cqw] left-[19cqw] h-[18cqw] w-[14cqw]"
            style={{ ...delay(DROP_AT), "--toss-x": "-12cqw" } as CSSProperties}
          >
            <span
              className="scene-toss-y block size-full origin-bottom rounded-[2.4cqw] bg-white shadow-sm ring-1 ring-black/10 dark:bg-neutral-800 dark:ring-white/15"
              style={
                {
                  ...delay(DROP_AT),
                  "--toss-y": "34cqw",
                  "--toss-top": "-9cqw",
                } as CSSProperties
              }
            >
              <span className={`${BAR} top-[4cqw] left-[3cqw] w-[8cqw]`} />
              <span className={`${BAR} top-[8cqw] left-[3cqw] w-[5cqw]`} />
            </span>
          </span>
          <Tap
            at={DROP_AT + LANDS}
            className="top-[13cqw] left-[16cqw] size-[20cqw]"
          />

          {/* The bar fills: the typing verb with a linear timing function. */}
          <span
            className="scene-type absolute top-[41cqw] left-[12cqw] h-[1.6cqw] w-[28cqw] rounded-full bg-blue-500"
            style={{
              ...delay(UPLOAD_AT),
              animationDuration: `${UPLOAD_MS}ms`,
              animationTimingFunction: "linear",
            }}
          />

          {/* The first row becomes the file: each part covers the blank it replaces. */}
          <span
            className="scene-pop absolute top-[11cqw] left-[58cqw] size-[7cqw] rounded-[1.6cqw] bg-blue-500"
            style={delay(ROW_AT)}
          />
          <span
            className="scene-type absolute top-[11cqw] left-[67cqw] flex h-[7cqw] w-[20cqw] items-center bg-white pl-[1cqw] font-medium whitespace-nowrap dark:bg-neutral-900"
            style={{
              ...delay(ROW_AT + 100),
              animationDuration: "500ms",
              animationTimingFunction: `steps(${name.length}, end)`,
            }}
          >
            {name}
          </span>
          <Mark at={DONE_AT} className="top-[12cqw] left-[87cqw] size-[5cqw]" />
        </div>
      </div>
    </div>
  );
}

/** The scene in its panel, with the caption that carries its meaning. */
export function UploadTile() {
  return (
    <div>
      {/* Decorative, so hidden from assistive tech. */}
      <div
        aria-hidden
        className="rounded-3xl bg-neutral-100 p-6 dark:bg-neutral-950"
      >
        <UploadScene />
      </div>
      <h3>Drop a file, get a link</h3>
      <p>The caption carries the meaning; the scene shows it happening.</p>
    </div>
  );
}
