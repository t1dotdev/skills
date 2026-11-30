---
name: motion-scenes
description: Looping motion-graphic scenes. An animated illustration in a landing page's hero or feature cards that acts out what the product does, as miniature UI moved by CSS. Use to build a scene, extend one or retime one.
---

# Motion scenes

A **scene** is a small illustration that acts out one thing the product does, on a loop: a file is tossed into a drop zone, a bar fills, a row appears in a list, a green mark lands. It is the product's own UI drawn in miniature, it moves by CSS alone, and one drawing fits a phone and a desktop.

Its words:

- **Take**: one play of the story. The scene loops by starting the next take.
- **Beat**: the moment in a take, in ms, when one element moves.
- **Verb**: one way of moving, a class in `scene.css` (`scene-pop`, `scene-toss-x`).
- **Rest frame**: the finished take, standing still. Every verb ends on its element's own style, so a scene with nothing running is its rest frame; a browser with no script, or with reduced motion, shows exactly that.
- **Base layer**: what is there before a take and between takes, in its waiting state. **Take layer**: everything one take adds.

In this skill's base directory (`<base>` below): `scene.css` (the verbs, each with what it needs of its element), `scene.tsx` (`useLoop`, `useMounted`, `delay`, and the parts `Tap`, `Mark`, `Rays`), `example.tsx` (a whole scene to copy the shape of) and `film.mjs` (films a scene into stills).

## 1. Write the take

Read the product's code for the behaviour the scene shows. Then write the take as one sentence whose clauses are its beats, and keep it as the comment over the scene's constants:

> One take: the SMS arrives, a band reads it, the code is found, each digit is tossed to its slot, the order turns delivered, then the take fades.

- One scene, one behaviour. A second behaviour is a second scene.
- Each effect has a cause the eye can see: a press, an arrival, a wait running out.
- Something travels. The thing the product moves (a code, a coin, a file) crosses from where it comes from to where it is wanted.
- The last clause before the fade is the outcome the scene's caption promises.

Done when the sentence has three to six clauses and each names one element and what it does.

## 2. Bring the kit

A project with no `scene.css` gets `scene.css` and `scene.tsx` copied from here to beside its components, and one `@import` of `scene.css` in its global stylesheet. Then read `example.tsx` whole. The example is written in Tailwind; in plain CSS `@container` is `container-type: inline-size` and every other class is a position or a size.

Outside React the loop is the same trick: every take, replace the take layer's node with a clone of itself.

## 3. Draw the rest frame

Draw the finished take as a still picture first, with no verb on anything.

- **Stage**: a container (`@container`, capped by a `max-w-*`) holding one `relative` box. The box's height in `cqw` sets the aspect; its font size in `cqw` and `leading-none` set the type.
- **Everything in `cqw`**: each element is `absolute`, and its top, left, width, height, radius and font size are `cqw` numbers. A row of like things steps by a named pitch: `left: ${4 + STEP * i}cqw`.
- **Miniature UI**: build it from the project's own tokens and components (its card surface, its status colours, its logo), so the scene reads as the product. Real text is for what the story is about: the number, the code, a button's label. Every other line of text is a bar (`BAR` in the example).
- **Base layer**: the actors, waiting: empty slots, a dashed placeholder, a waiting light.
- **Take layer**: one `absolute inset-0` box after the base, holding everything the take adds, each element styled as it stands when the take is over.
- **Cover**: a change of state is its own element in the take layer, laid over the old state on the base: the done light over the waiting light, a hair larger; the typed value on an opaque ground over its blank bar; the filled slot over the empty one. Fading the take layer then rewinds the scene for nothing.

Done when a still at 390 wide and one at 1440 wide (`film.mjs` in step 6, with `--frames 1`) read as the end of the story with nothing clipped or overlapping, and the same two stills with the take layer commented out read as its start.

## 4. Set it in motion

Name every beat as a constant in ms above the scene, each derived from the one it follows (`CODE_AT = SMS_AT + LANDS`). Then give each element of the take layer its verb and its beat: `className="scene-pop"`, `style={delay(CODE_AT)}`.

| To show | Verb |
|---|---|
| A thing appears | `scene-pop`; `scene-bounce` for a small object landing; `scene-fade` for a label |
| A thing travels from one place to another | `scene-toss-x` around `scene-toss-y` |
| A press | `Tap`, with `scene-pulse` on the control |
| Text is typed, or a bar fills | `scene-type` |
| A value is replaced in its box | `scene-drop-out`, then `scene-drop-in` |
| A thing goes away | `scene-out` |
| Something is read | `scene-scan` |
| A wait runs out | `scene-timer` |
| A retry | `scene-spin` |
| A light that is on | `scene-led`, the one verb that loops by itself |
| A line draws itself | `scene-draw` |
| It worked | `Mark`; `Rays` alone where something lands |

An element carries one verb; combine verbs by nesting elements. A thing that shows only for a while is an arrival inside a `scene-out`. A motion the table lacks is a new verb in `scene.css`, in the shape of the others: a keyframe that names only where the move starts, filling both ways, moving `translate`, `scale`, `rotate`, `opacity`, `clip-path` or a stroke's dash.

Timing that reads:

- The first beat comes 200 to 900ms in, so the waiting base is seen.
- A press is a `Tap` on the control; what it causes follows 150 to 250ms later.
- A toss lands 640ms after it starts; what the landing causes waits for it.
- One thing moves at a time: a beat starts once the one before it has landed.
- Siblings go in a stagger: 90 to 130ms apart when they travel, 40ms apart for a wash of colour.
- `Mark` is the last beat, 150 to 350ms after the final state.
- The finished take holds 1.5 to 3 seconds before it leaves. A whole take is 6 to 9 seconds.

## 5. Close the loop

```tsx
const run = useLoop(TAKE);
const live = useMounted();
// …
<div
  className={`absolute inset-0 ${live ? "scene-leave" : ""}`}
  key={run}
  style={delay(TAKE - 700)}
>
```

`key={run}` remounts the take layer, which restarts its verbs. `scene-leave` fades it 700ms before that, leaving the base. `live` keeps a page whose script never runs on its finished take.

- **Variety**: pick content by `run % n`, so each take brings a different file, brand or code. A base element that changes with the take gets `key={run}` and `scene-pop`.
- **A take that ends where the next begins** (a value replaced by a newer one): key the whole stage on `run`, draw the last take's value leaving (`scene-drop-out`) and the new one arriving (`scene-drop-in`) in the same box, and let only the `Mark` leave.
- **Several scenes on a page**: each runs its own `useLoop`, its take as long as its own story.
- **The frame around it**: the scene's panel is `aria-hidden` and a caption beside it carries the meaning. Made-up data in a scene is named as an example in a line under it.

## 6. Film it

A scene is judged from stills. `film.mjs` needs Node 22 and Chrome (`CHROME` names the binary when it is not found); `<url>` is the scene's page on the project's dev server and `<selector>` its panel:

```bash
node <base>/film.mjs <url> <selector> --out <dir>               # 24 frames over 12s, desktop
node <base>/film.mjs <url> <selector> --out <dir> --width 390   # as a phone
node <base>/film.mjs <url> <selector> --out <dir> --reduced     # reduced motion
```

Read each `filmstrip.png`; `--every 250 --scale 1` looks closer at one move. Done when all of these hold:

- Every clause of the take shows, in order.
- Each tossed thing lands on its target, and each cover hides what it covers, with no old colour round its edge.
- The frames before a new take show the base layer alone.
- At 390 wide nothing is clipped and the real text is legible.
- Under `--reduced` every frame is the same rest frame.

Fix and film again until they do.
