# Raghu walks in, stops, looks up and talks with his hands. Available here: C, cam, light, studio and everything in character.py
import os
duration=6
LINE=os.environ.get('LINE') # a .json made by voice.py; without it he moves silently
def setup(C):
    r=C('raghu'); studio((0,0))
    if LINE: r.say(LINE,2.4)
    def anim(t):
        walk(r,t,0,0,2.2,heading=0,speed=1.1,stop=2.1)
        k=ss(2.3,2.8,t); talk_hands(r,t,'R',k*(1-ss(4.4,4.9,t))); 
        mood(r,'worry',k); r.head(8-10*k,0,14*ss(3.4,3.8,t)); r.gaze=(0,-6*(1-k))
        u=ss(1.6,3,t); cam((.5-.3*u,-4.4+2.0*u,1.3+.22*u),(0,0,.98+.42*u),52)
    return anim
