# Building a person

A cast function builds one person at the origin, facing -Y, in metres. Its name, the name given to `human()` and the file name are the same.

```python
from human import *
def meena():
    h=human('meena', dict(gender=0,age=.6,muscle=.45,weight=.5,proportions=.6,height=.5), (.34,.46,.20), '<skin>', [(target,amount),...], brow='<eyebrow>', skin_kw=dict(...))
    arms_down(h,38)            # always, before clothes and hair
    ...clothes, hair, jewellery, expression...
    return h
```

## Contents
Body, face, skin, eyes and brows, clothes, hair, jewellery, resting expression, order.

## Body: the second argument
All 0 to 1. `gender` 0 female, 1 male. `age` .5 is about 25, .7 about 47, .84 about 65, .97 about 85; stay at .5 or above (adults). `muscle`, `weight` .5 average. `proportions` 1 idealised, .4-.5 ordinary. `height` .5 average.

Third argument: blend of the three base face types (asian, caucasian, african), adding up to 1. The examples use (.34,.46,.20) with a brown skin tone for South Asian faces; vary it between people.

## Face: the list of targets
`(name, amount)`, amount 0-1. List names with `library.py targets <folder>`: head, eyes, nose, mouth, chin, cheek, forehead, ears, eyebrows, neck and more. `*` means both sides, for example `('eyes/*eye-bag-incr',.5)`; leave it out for one side with `l-`/`r-` to get a natural asymmetry.
What sells a real face is 7-10 small changes, 0.2-0.6 each, with some that are not flattering: bags, laugh lines, a wide nose, large ears.

## Skin: `skin_kw`
| Key | Meaning |
|---|---|
| `val`, `sat`, `tint` | brightness, colour strength, colour cast. Brown South Asian tones: val .50-.68, sat 1.12, tint (1,.85,.69) |
| `rough` | shine: .46 young, .55 old and dry |
| `wrinkle`, `pore` | relief: .15 young, .45 middle age, .8 old; pore .12-.2 |
| `sss` | light glow through skin, default .12; less looks dead |
| `veins`, `dirt` | 0-1, for illness, ghosts, horror |
| `spots` | [((x,y,z), radius, (r,g,b)), ...] stains, for example dark eye sockets |

Pick a skin of the right age and sex with `library.py skins`. A ghost or monster: a pale `val`/`sat`, `veins`, `dirt`, hollow cheeks (`cheek/*cheek-inner-decr`), `eyes='ice'`.

## Eyes and brows
`eyes=` brown, brownlight, blue, green, grey, ice and others. `brow=`, `lash=` from the library. `recolor(h,'Eyebrows',(r,g,b))` afterwards: near black .01, grey .16. `kajal(h,skin,skin_kw)` darkens the eyelids like eyeliner; give the same skin values.

## Clothes
- `clothes(h,'shirt','male_casualsuit01',tint=(1,.9,.7),val=.8,sat=.5)` fits a library garment and returns it. `val`/`sat`/`tint` recolour it. `over='pants'` when it hangs over another part. Shoes and leather: `weave=0,bump=0,rough=.5`.
- `garment(h,name,material,keep)` cuts a tight garment out of the body's own shell. `keep(c)` says which points belong to it; heights are measured from the neck: -.10 collar, -.45 waist, about -.9 knee.
- `skirt(h,material,lo=-.40)` ankle-length skirt from height `lo`. Let the top reach about .06 below `lo`.
- `saree(h,colour,blouse_colour,skin_waist=(-.485,-.44))` blouse, pleated skirt and a draped end over the shoulder. Returns the three parts. These numbers close the waist.
- `shawl(h,material,[top])` cloth over the head and shoulders, simulated. Call it after the hair.
- `drape(h,name,material,fn,nu,nv,[h.b],pin=...)` the simulation underneath, for other shapes: `fn(u,v)` is the sheet's starting shape, already lying close around the body on every side it should cover; `pin(u,v)` marks what stays fixed. `follow_arms=True` if it should go with the arms. See `shawl` and `saree` in `scripts/human.py` for shapes that work.
- `cloth_mat(name,(r,g,b),rough,scale,bump,sheen)` plain woven cloth; `zari(material,'Z',.13,9)` returns it with gold dots and a gold hem 13 cm above the floor; use that form on skirts.

## Hair
`grow(h,[h.b,shirt],style,n=16000,L=.42,mat=hair_mat('dark'))`. Length `L` in metres. `style(p,s,r,sd)` returns the direction a strand grows next: `p` current point relative to the crown, `s` length so far, `r` root relative to the crown, `sd` a random number per strand. Copy a style from the examples and bend it.
- `clump`, `cl` locks and how tight; `jitter` mess; `lenvar` uneven ends; `layer` thickness; `wet` 0-1.
- `lens=lambda p:` multiplies length by position (short sides, long top).
- `hair_mat(name,mel)`: .95 black, .6 brown; grey or white with `col=(r,g,b)`.
- `scalp_tint(h,colour)` always, or the scalp shines through. `beard(h,material,n=8000,L=.006)`.

## Jewellery
`g=jewel_mat('gold')` or `jewel_mat('silver',(.75,.75,.78))`. Then `jhumka(h,g)` earrings, `bangles(h,[m1,m2])`, `necklace(h,g,drop=.14)` (over a top: `colliders=[h.b,top]`), `bindi(h,red)`. Anything else: make a mesh in place and `attach(h,obj,'head')` to the bone it follows.

## Resting expression
`keys(h,browInnerUp=.1,eyeSquint=.1)`. Keep it slight: it stays under every later expression. A small worry or squint gives a character a personality.

## Order that works
human, arms_down, brows, trousers, top, shoes, hair (with garments as obstacles), scalp tint, beard, jewellery, expression, return h.
