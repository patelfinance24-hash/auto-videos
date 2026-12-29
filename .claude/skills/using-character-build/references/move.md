# Moving a person

A clip file sets `duration` and has `setup(C)`, which loads people and returns `anim(t)`. `anim` is called once per frame with the time in seconds and says where everything is **at that moment**. Nothing is remembered between frames, so any moment can be tested alone.

```python
duration=4
def setup(C):
    a=C('meena'); studio(); a.say('line1.json',1.0)     # voice starts at second 1
    def anim(t):
        a.place(0,0,10)                                  # x, y, turn in degrees
        mood(a,'worry',ss(.5,1,t)); talk_hands(a,t,'R',pulse(1,1.4,3.2,3.7,t))
        cam((.3,-1.9,1.5),(0,0,1.4),62)                  # camera at, looking at, lens
    return anim
```

Timing helpers: `ss(a,b,t)` goes smoothly 0 to 1 between seconds a and b. `pulse(a,b,c,d,t)` rises a-b, falls c-d. `nz(t,seed,speed)` smooth random -1 to 1. Multiply any move's `k` by these to ease it in and out.

## Ready-made moves
| Call | Does |
|---|---|
| `walk(c,t,start,x,y,heading,speed,stop)` | walks from (x,y), planted feet; heading 0 to the front (-Y), 90 towards +X, 180 away. Covers speed x (stop - start - 0.5) metres. .7 slow, 1.1 normal, 1.6 fast |
| `mood(c,name,k)` | happy, sad, fear, scream, angry, worry, suspicious |
| `talk_hands(c,t,'R',k)` | natural hand while speaking |
| `raise_arm(c,'R',k)` | open hand forward: offer, ask, show |
| `point(c,'R',k,to=(x,y,z))` | points at a place, or straight ahead |
| `hand_to_face(c,'R',k)` | shock |
| `hug(c,k,t)` | arms wrapped round the body: cold, scared |
| `nod(c,t,at)`, `shake(c,t,at)` | yes, no, starting at second `at` |
| `fist(c,'L',deg)` | curls the fingers: 15 relaxed, 70 fist |

## Building new moves
Everything adds up, so combine freely.
- **Hands**: `c.hand_to('R',out,fwd,up,k,palm=(x,y,z))` in arm lengths from the shoulder (0,.6,-.3 is chest height in front). `c.hand_at('R',(x,y,z),k)` goes to a point in the scene, such as a door handle; call it after `place`/`walk`. `palm` is the way the palm faces: (0,0,1) up, (0,1,0) forward, (-1,0,0) inward.
- **Head and eyes**: `c.head(nod,tilt,turn)` in degrees; `c.gaze=(side,up)` for the eyes only. Move the eyes about 0.15 s before the head.
- **Face**: `c.x(jawOpen=.5,browInnerUp=.8)`. A name without Left/Right does both sides.
- **Any joint**: `c.p('spine03',lean,tilt,turn)`, degrees added to rest. Lean forward is +x.
- **Legs** stay planted by themselves. Posing `upperleg01`, `lowerleg01` or `foot` by hand (sitting, kneeling) turns that off for the frame; then set the height yourself with `place(x,y,turn,z)`.
- **Feet only**: `c.feet['L']=(forward,up,pitch)` in metres and degrees.
- **Tension**: `c.life=.3` calms breathing and sway (unnaturally still is frightening), `c.blinks=False` stops blinking, `c.wind=.012` stirs long hair.

What makes it believable: something always moves; actions overlap instead of taking turns; a small move the opposite way comes before a big one; reactions come 0.2-0.4 s after the cause; listeners also move (blink, nod, shift their gaze).

## Names
Expressions (0 to 1):
browDown, browInnerUp, browOuterUp, cheekPuff, cheekSquint, eyeBlink, eyeLookDown, eyeLookIn, eyeLookOut, eyeLookUp, eyeSquint, eyeWide, jawForward, jawLeft, jawRight, jawOpen, mouthLeft, mouthRight, mouthClose, mouthDimple, mouthFrown, mouthFunnel, mouthLowerDown, mouthPress, mouthPucker, mouthRollLower, mouthRollUpper, mouthShrugLower, mouthShrugUpper, mouthSmile, mouthStretch, mouthUpperUp, noseSneer, tongueOut

Mouth shapes for speech, set by `say()`: CH, DD, E, FF, I, O, PP, RR, SS, TH, U, aa, kk, nn, sil

Bones worth posing (`.*` is `.L` or `.R`; in fingers and toes the first number is the digit, 1 = thumb, the second the joint from the root):
spine05 (hips) up to spine01 (chest), neck01-03, head, jaw, eye.*, clavicle.*, shoulder01.*, upperarm01.*, lowerarm01.*, lowerarm02.* (forearm twist), wrist.*, finger1-1.* to finger5-3.*, upperleg01.*, lowerleg01.*, foot.*, toe1-1.* to toe5-3.*
