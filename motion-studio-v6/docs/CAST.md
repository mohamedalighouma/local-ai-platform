# Cluster City cast and animation guide

The four original character rigs live in `cast.cjs`. They are drawn from vector paths on each frame. The palette, head shapes, clothes and pivot points stay fixed across shots. A shared dark outline (#121934) and reflected sea light (#7EF9EE) tie the cast together.

## Acting notes

| Role | Silhouette and recognition | What drives the performance |
| --- | --- | --- |
| Rin | Dark curls under a coral band, cheek microphone, freckles, cream suit, coral gloves | She protects the crew by slowing down when everyone wants to hurry. Let her hold a level gaze through the first half of a question, then tilt toward the clue. Her quiet approval should feel earned. |
| Sol | Swept blue-black hair, gold circular frames, ochre jacket, teal gloves | He makes jokes to keep the crew steady. Whenever the ferry gets closer to the rocks, let the smile fall first. His sister is at the wheel. |
| Luma | Floating lavender kite, split fins, independent compass jewel, pale eyes | The investigator likes being first with an answer. After the toaster mistake, play the embarrassment sincerely. Luma can read the relevant evidence and propose a change. The human reviewer and GitOps controller keep their own roles. |
| Pip | Mint capsule, orange scarf, little shoes and an amber lamp on a spring | The lamp keeper wants a wave back from the ferry. Use the small hand against an empty patch of sky so the audience can read it. The lamp on Pip’s head stays lit even when the district beacon goes dark. They are separate lights. |

## Staging

Draw the actor after positioning the local origin at the middle of the head. Human feet reach about 340 local units below the origin. Allow 165 units above it for hair and motion, and about 210 on the pointing side for a fully extended arm. Leave Pip about 145 units above and below the origin and 135 at either side. Allow Luma about 155 units at either side and 110 vertically. Leave additional space for running and camera movement.

```js
const {drawActor} = require('./cast.cjs')
ctx.save()
ctx.translate(720, 395)
ctx.scale(-1.35, 1.35)
drawActor(ctx, 'Pip', seconds, {
  pose: 'wave', mood: 'joy', mouth: amplitude, shape: 'wide', look: 0.8
})
ctx.restore()
```

A negative horizontal scale turns the actor toward screen left. The cheek mic and other asymmetric details mirror too. Keep screen direction consistent within a conversation. Supply continuous seconds so the lamp, fins, blinking and secondary motion carry through adjacent shots.

| Input | Allowed values and behavior |
| --- | --- |
| `id` | `Rin`, `Sol`, `Pip`, `Luma`. Any other ID raises an error. |
| `mood` | `neutral`, `joy`, `fear`, `think`, `sad`, `shock`, `angry`. Shock holds a small open mouth even when silent. |
| `pose` | `idle`, `point`, `wave`, `reach`, `run`, `hold`, `shrug`. The two nonhuman rigs use a subset. Pip gestures with one short arm. Luma gestures with the fins. |
| `mouth` | 0 to 1. Drive from the active voice only. An opening below 0.065 returns to a closed expression except in shock. |
| `shape` | `round`, `wide`, `rest`. Controls mouth width and whether the teeth show. |
| `look` | −1 to 1 in local coordinates. Varies iris position on the humans and the eye lights on Pip and Luma. |

## What to check in review

The pilot uses stylized limited animation. The mouth responds to the supplied opening and shape. It has no internal speech recognizer. Matching consonants more precisely would require phoneme timings and extra lip poses. The run cycle uses joint rotations, so travel speed and foot placement should be checked together. Pose changes are immediate. For a held shot, stage a gesture on a cut or add interpolated key poses to the appropriate joints.

A scratch render exercised all 588 role, mood, pose and mouth-shape combinations and checked that the canvas transform was unchanged after each call. Visual checks covered a cast contact sheet and five phases of Pip’s wave. Those checks cover the rigs alone. Review the final cuts separately for occlusion, timing and readability.
