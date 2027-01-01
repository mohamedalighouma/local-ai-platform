# Cluster City environment guide

All five sets are drawn from original vector geometry in `sets.cjs`. They share navy outlines, cyan power conduits, amber navigation lights and the same ribbed beacon lens. Building details come from a deterministic seed. No linked backgrounds, textures, fonts or external artwork are needed.

| Set ID | Purpose | Staging at 1920 × 1080 |
| --- | --- | --- |
| `city` | High above the cloud deck, turbine districts are connected by rails. | The moon sits high on the right. Stage a flight between the tall left spire and the smaller right district. |
| `bridge` | The observation bubble frames the distant skyline. | The outer control bays leave the center clear. Waist-up two-shots work between x 420 and 1500. |
| `station` | Pip's lighthouse workshop doubles as a machine room. | Center the lens at (960, 410). Place feet near y 915 on the circular maintenance platform. |
| `tunnel` | The team speeds down a conduit. | Follow the vanishing point at (960, 541). Keep the vehicle silhouette clear of the innermost halo for readability. |
| `harbor` | A wider view of Pip's tower at sunrise. | The lamp is at (1453, 375). The dock floor is at y 945. The left sky leaves room for an approaching ferry. |

## Directing a shot

```js
const {createCanvas} = require('@napi-rs/canvas');
const {drawSet} = require('./sets.cjs');
const canvas = createCanvas(1920,1080);
const ctx = canvas.getContext('2d');
const t = 2.5;
drawSet(ctx,'station',t,{drift:0.3, panic:0.15, power:0.8});
```

Supply time in seconds. Use `drift` between −1 and 1 for lateral movement. Add `Math.round(51*drift)` to the lens x coordinate in either lighthouse view. The tunnel center shifts by `Math.round(58*drift)`. Apply camera transforms before drawing each set and its actors. The renderer restores the inherited context state.

- Raise `panic` gradually from 0 to 1 for red warning light. The cycle runs at approximately 0.83 Hz.
- Raise `power` from 0 to 1 for the swept golden light. Harbor defaults to full power, the workshop defaults to dark.
- The default mode caches a full painting per location and animates the moving details separately. A slow camera drift, lens sweeps and illuminated dust keep even close dialogue cuts alive.
- Set `layers: true` for separate planes with stronger parallax on faster machines. Keep one mode throughout a continuous shot. The five default caches hold about 42 MiB of raw pixels. Actual process memory is higher because of the canvas runtime, output buffers and other assets.

The station and harbor share a lens drawing. The tower in the last act should be recognizable from that shape even before the beam turns. Keep floating districts distinct from pods and preserve amber as the signal for a safe route.

## Verification

The five sets were previewed in both modes. Tests at opposing drift limits confirmed full opacity across the frame. Returning to the same time and settings produced identical raw-frame checksums for every set in each mode. The same test also confirmed different frames at the two sample times. These checks cover environment drawing alone.
