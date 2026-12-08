"""WHY DO FINAL BOSSES LET YOU HEAL MID-FIGHT? (Boss Heal, 7 Dec 2026, Enes's spec) - brief: briefs/boss_heal.md.
Dry meta comedy, 30.5-32.0 s, 9:16, 24 fps, PS1 180x320 x6. One take: the camera glides / whips between the beats, the only cut is the loop.
Reuses (imports, never copies): examples/final_boss.py (arena + throne dais, torches, gate, the knight, the giant boss + sword) and the boss
cape of examples/skip_speech_v2_31s.py. New: red potions (+ the growing pile of empties), cheese wheels, the PAIN RELIEF bottle, the bag,
HUD (BOSS HP / HERO HP / POTIONS), +20 HP floaters, CRACK!, the stat card, the PAIN RELIEF tag, the closing question.
Voice: tools/tts/bh2.py (Enes clone narrator; NOT tools/tts/bh.py = the posted Boss Waits voice). Every SENTENCE is placed on its own
(SENT_T): tight gaps (wav air + GAP_S >= 0.08 s clean), a few short beats (EXTRA) where the picture needs a breath (CRACK, painkillers).
Run: TEST=0,3,13.3 python examples/boss_heal.py | PART=times | PART=qa [STEP=2] | PART=a:b | PART=audio [MIXREPORT=1]
     python tools/render_parts.py examples/boss_heal.py --prefix bh2 --audio boss_heal.wav --out ../renders/boss_heal/<name>.mp4"""
import os, sys, math, json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
TTS_DIR=os.environ.get('TTS_DIR',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tts'))
import numpy as np
from PIL import Image, ImageDraw
from nightkit.engine import Renderer, Camera, quad
from nightkit import motion, post, font, look, cta
from nightkit.zraster import zrender
from nightkit.audio import Sound, duck_envelope, soft_fire
import final_boss as FB
import skip_speech_v2_31s as SS            # the boss cape (bT / boss_cape / dq): one source of truth

OUT='out'; os.makedirs(OUT,exist_ok=True)
FPS=24; W,H,S=180,320,6; F=1.0/FPS
PI=math.pi; sm=motion.smooth
def seg01(t,a,b): return max(0.0,min(1.0,(t-a)/(b-a))) if b>a else (1.0 if t>=b else 0.0)
def lerp(a,b,u): return a+(b-a)*u
def lerp3(a,b,u): return tuple(a[i]+(b[i]-a[i])*u for i in range(3))
def win(t,a,b,r=0.2): return sm(seg01(t,a,a+r))*(1-sm(seg01(t,b-r,b)))
box=FB.box; seg=FB.seg
WHT=(242,238,226); YEL=(255,210,60); RED=(240,50,40); GRN=(80,230,90); GRAY=(150,150,160)

# ======================= voice: one placement per sentence =======================
VOICE='bh2'
SCR=json.load(open(os.path.join(TTS_DIR,VOICE,'script.json')))
ORDER=[(k,i) for k in ('1','2','3','4','5','6','7') for i in range(len(SCR['sent'][k]))]
GAP_S=0.08                                   # between two lines (the wav already has ~0.03 s of air at each end)
EXTRA={('4',1):0.42,('5',0):0.62,('5',2):0.30,('6',0):0.32,('7',0):0.25}   # breaths for the picture: CRACK, cut to the sneak, pill, recovery, loop
def _lead(k):
    import soundfile as _sf
    y,sr=_sf.read(os.path.join(TTS_DIR,VOICE,f'{k}.wav')); y=y if y.ndim==1 else y.mean(1); fr=int(0.01*sr); n=len(y)//fr
    db=20*np.log10(np.sqrt((y[:n*fr].reshape(n,fr)**2).mean(1))+1e-9); return float(np.argmax(db>-40))/100
def _place():
    t=round(0.10-_lead('1'),3); out={}; prev=None
    for k,i in ORDER:
        a,b,_=SCR['sent'][k][i]
        if prev is not None:
            pk,pi_=prev; pa,pb,_=SCR['sent'][pk][pi_]
            gap=(a-pb) if pk==k else GAP_S                   # inside a line: the pause the voice was built with
            t=out[prev]+(pb-pa)+gap+EXTRA.get((k,i),0.0)
        out[(k,i)]=round(t,3); prev=(k,i)
    return out
SENT_T=_place()
def ws(k,i=0): return SENT_T[(k,i)]
def we(k,i=0): a,b,_=SCR['sent'][k][i]; return SENT_T[(k,i)]+(b-a)
def word_t(k,word,n=0):
    """time a word of line k starts (n-th match)"""
    m=[w for w in SCR['words'][k] if w[2].lower().strip('.,!?')==word.lower()]
    a=m[n][0]
    for i,(sa,sb,_) in enumerate(SCR['sent'][k]):
        if sa-0.02<=a<sb: return SENT_T[(k,i)]+a-sa
    raise ValueError(word)
END_PAD=0.18                                  # the last word, then <= 0.2 s, then the loop cut
_last=SCR['words']['7'][-1][1]
DUR=round(ws('7')+_last+END_PAD,2); N=int(round(DUR*FPS))
# a sub-script with one key per sentence (word-pop subtitles + the audio placement)
SCRX={'words':{},'dur':{}}
for (k,i),t0 in SENT_T.items():
    a,b,_=SCR['sent'][k][i]; SCRX['words'][f'{k}.{i}']=[[wa-a,wb-a,w] for wa,wb,w in SCR['words'][k] if a-0.02<=wa<b]; SCRX['dur'][f'{k}.{i}']=b-a

# ======================= story timeline (all from the voice) =======================
T_FREEZE=0.42                                  # the sword stops in mid-air
POT_D=[0.44,0.36,0.30,0.26,0.22,0.20,0.18,0.17,0.17,0.17,0.17,0.17]      # 12 potions, faster and faster
P_START=ws('2',1)-0.3
POT_T=[P_START+sum(POT_D[:i]) for i in range(12)]; P_END=POT_T[-1]+POT_D[-1]
BG_POT=[ws('4',1)+0.5,ws('4',2)-0.35]          # two more lazy potions in the background while the boss stretches
T_CHEESE=(P_END+0.05,P_END+0.45)               # pulls the wheel from behind his back
T_GULP=word_t('2','cheese')+0.1; GULP_D=0.16
T_PULL=(ws('2',3)-0.35,we('2',3)+0.15)          # "He doesn't swing once": camera pulls back
T_LOW=(ws('3',0)-0.05,ws('3',0)+0.9)           # glide down to the low angle
T_WHIP=(ws('4',0)+0.08,ws('4',0)+0.78)         # "No." -> whip to the boss's back
T_CANE=(ws('4',0)+0.08,ws('4',0)+0.5)          # sword down like a cane, hand on the lower back
T_CRACK=ws('4',1)-0.28; T_CRACK2=word_t('4','screaming')+0.05
T_CARD=[ws('4',1),word_t('4','pounds')+0.15,ws('4',2)]   # stat card rows pop in
T_TURN=(we('4',2)+0.05,we('4',2)+0.4)          # the knight turns away to his bag
T_WALK=(T_TURN[1]-0.05,T_TURN[1]+0.6); KZ=6.6; KZ_BAG=5.75
T_BEND=(T_WALK[1],T_WALK[1]+0.3)
T_SIDE=(we('4',2)+0.05,ws('5',0)+0.55)         # camera: back -> left side of the boss (pill hand + knight far away)
T_REACH=(word_t('5','behind')-0.15,word_t('5','cape')-0.1)   # left hand behind the cape
T_BOTTLE=word_t('5','cape')+0.05               # the bottle comes out
T_POP=(ws('5',1)-0.05,ws('5',1)+0.4); T_GULP2=ws('5',1)+0.55; T_DOWN=(we('5',1)+0.05,we('5',1)+0.35)
T_WOBBLE=(ws('5',2)-0.05,we('5',2)+0.25)
T_STAND=(ws('6',0)-0.45,ws('6',0)-0.25); T_TURN2=(ws('6',0)-0.3,ws('6',0)+0.05); T_HP=ws('6',0)-0.02
T_WALK2=(ws('6',0)+0.0,ws('6',0)+0.6); T_DRAW=(T_WALK2[1],T_WALK2[1]+0.32)
T_HIDE=(T_DRAW[0]-0.05,T_DRAW[0]+0.1); T_SNAP=(T_DRAW[0]+0.1,T_DRAW[0]+0.36)
T_TWO=(ws('6',0)-0.4,ws('6',0)+0.6)            # camera: side -> two-shot
T_BACK=(we('6',1)-0.55,ws('7',0)+0.5)          # camera: two-shot -> the frame-0 shot
T_SHEATH=(we('6',1)+0.02,we('6',1)+0.22)
T_CHEESE2=(ws('7',0)+0.05,ws('7',0)+0.5)
T_PAINTAG=(T_BOTTLE+0.15,we('5',1)+0.2)
CTA_T=we('5',1)-0.25+0.8                       # like toast: v2 (8 Dec, Enes) +0.8 s so it comes after the PAIN RELIEF tag, not over it
SEC=[0.0,ws('2',0),ws('3',0)-0.05,ws('4',0),T_SIDE[0],T_TWO[0],T_BACK[0],DUR]    # the seven beats (for QA / the manifest)

# ======================= props =======================
POT_RED=(235,30,48); POT_RED_D=(170,18,32); GLASS=(250,160,170); CORK=(150,100,60)
CHEESE=(250,206,60); CHEESE_D=(222,160,36); BAG=(122,86,52); BAG_D=(92,62,38)
PILL=(244,244,236); PILL_RED=(210,40,40)
def kT(st,p):
    """knight torso-local point -> world (same transform as FB.knight)"""
    b=np.array(st['base'],float); hip=0.82-0.42*st.get('sit',0.0); piv=np.array([0,hip,0])
    q=piv+FB.Rx(st.get('lean',0.0)+0.22*st.get('run',0.0))@(np.array(p,float)-piv+np.array([0,hip-0.82,0]))
    return b+FB.Ry(st['yaw'])@q
def nz(v): v=np.array(v,float); return v/(np.linalg.norm(v)+1e-9)
def potion(c,ax,s=1.0):
    """bottle centre c, neck direction ax (world); bright red body"""
    c=np.array(c,float); u=nz(ax)
    Q=seg(c-u*0.075*s,c+u*0.06*s,0.13*s,POT_RED,0.13*s,emit=True)
    Q+=seg(c-u*0.01*s,c+u*0.05*s,0.135*s,POT_RED_D,0.135*s,emit=True)                       # label band
    Q+=seg(c+u*0.06*s,c+u*0.12*s,0.05*s,GLASS,0.05*s,emit=True)+seg(c+u*0.12*s,c+u*0.15*s,0.06*s,CORK,0.06*s)
    return Q
def cheese(c,ax,s=1.0,r=0.34,th=0.2):
    """wheel centre c, axis ax (world), 12-gon prism"""
    if s<=0.02: return []
    c=np.array(c,float); u=nz(ax); a=nz(np.cross(u,[0,1.0,0]) if abs(u[1])<0.9 else np.cross(u,[1.0,0,0])); b=np.cross(u,a)
    r*=s; th*=s; P=[c+r*(math.cos(2*PI*k/12)*a+math.sin(2*PI*k/12)*b) for k in range(12)]
    Q=[]
    for k in range(12):
        p0,p1=P[k],P[(k+1)%12]
        Q.append(quad([tuple(p0-u*th/2),tuple(p1-u*th/2),tuple(p1+u*th/2),tuple(p0+u*th/2)],CHEESE_D,True))
        Q.append(quad([tuple(p0+u*th/2),tuple(p1+u*th/2),tuple(p1-u*th/2),tuple(p0-u*th/2)],CHEESE_D,True))
    for sg in (1,-1):
        cc=c+sg*u*th/2
        for k in range(12):
            tri=[tuple(cc),tuple(P[k]+sg*u*th/2),tuple(P[(k+1)%12]+sg*u*th/2),tuple(cc)]
            Q.append(quad(tri,CHEESE,True)); Q.append(quad(tri[::-1],CHEESE,True))
    # a few holes on the front face
    for k,(x,y) in enumerate(((0.12,0.08),(-0.1,-0.12),(-0.05,0.15))):
        h=c+u*(th/2+0.005)+(x*a+y*b)*s; Q+=box(h[0]-0.03*s,h[0]+0.03*s,h[1]-0.03*s,h[1]+0.03*s,h[2]-0.01,h[2]+0.01,(200,150,30),emit=True)
    return Q
def pill_bottle(c,ax,s=1.0):
    c=np.array(c,float); u=nz(ax)
    return (seg(c-u*0.13*s,c+u*0.1*s,0.17*s,PILL,0.17*s,emit=True)+seg(c-u*0.03*s,c+u*0.04*s,0.175*s,PILL_RED,0.175*s,emit=True)
            +seg(c+u*0.1*s,c+u*0.16*s,0.13*s,PILL,0.13*s,emit=True))
def bag(t):
    k=sm(seg01(t,T_BEND[0]-0.25,T_BEND[0]))*(1-sm(seg01(t,T_STAND[1],T_STAND[1]+0.25)))
    if k<=0.02: return []
    x,z=0.05,KZ_BAG-0.62
    Q= box(x-0.3,x+0.3,0,0.42,z-0.22,z+0.22,BAG)+box(x-0.22,x+0.22,0.42,0.5,z-0.16,z+0.16,BAG_D)+box(x-0.33,x+0.33,0.2,0.26,z-0.24,z+0.24,BAG_D)
    return FB.xform(Q,lambda p:(x+(p[0]-x)*k,p[1]*k,z+(p[2]-z)*k))

# ======================= the knight =======================
K_IDLE_R=(0.27,0.86,0.04); K_IDLE_L=(-0.27,0.86,0.04); K_BELT=(0.24,0.92,0.17); K_UP=(0.19,1.18,0.36); K_DRINK=(0.05,1.5,0.3)
K_TOSS=(0.32,1.52,-0.08); K_STOP=(-0.4,1.62,0.36); K_SHOW=(0.42,1.52,0.22); K_BACK_R=(0.3,1.0,-0.22); K_BACK_L=(-0.3,1.0,-0.22)
K_CH_R=(0.31,1.16,0.4); K_CH_L=(-0.31,1.16,0.4); K_READY=(0.28,1.0,0.42)
UPRIGHT=(0,1.0,0); TO_MOUTH=(0,-0.55,-0.84)
def pot_phase(t):
    """(index, u 0..1) of the potion being drunk, or None (front montage + the two background ones)"""
    for i,a in enumerate(POT_T):
        if a<=t<a+POT_D[i]: return i,(t-a)/POT_D[i],POT_D[i]
    for j,a in enumerate(BG_POT):
        if a<=t<a+0.95: return 12+j,(t-a)/0.95,0.95
    return None
def drink(u,first=False):
    """hand target + bottle neck direction + lean for one potion cycle (torso local)"""
    if u<0.28:
        v=sm(u/0.28); return lerp3(K_UP if first else K_BELT,K_UP,v),UPRIGHT,0.0,True
    if u<0.72:
        v=sm((u-0.28)/0.44); return lerp3(K_UP,K_DRINK,min(1,v*1.6)),tuple(nz(lerp3(UPRIGHT,TO_MOUTH,v))),-0.14*v,True
    v=sm((u-0.72)/0.28)
    if v<0.45: return lerp3(K_DRINK,K_TOSS,v/0.45),TO_MOUTH,-0.14*(1-v),True
    return lerp3(K_TOSS,K_BELT,(v-0.45)/0.55),TO_MOUTH,0.0,False
TOSS_AT=0.72+0.28*0.45                       # the bottle leaves the hand here
rng=np.random.default_rng(7)
PILE=[(0.55+0.5*rng.random(),0.05,5.55+0.7*rng.random(),rng.random()*PI) for _ in range(14)]
def kstate(t):
    d=dict(base=(0.0,0.0,KZ),yaw=0.0,walk=0.0,run=0.0,lean=0.02*math.sin(t*2.1),head=0.06*math.sin(t*0.9),sit=0.0,
           rh=K_IDLE_R,lh=K_IDLE_L,sword='hip',swing=0.0,eyes=0.0)
    pr=dict(pot=None,cheese=None,cheese_s=1.0)                     # props carried
    # ---- hook: STOP hand (already rising at frame 0), pulls the first potion
    if t<P_START:
        d['lh']=lerp3((-0.2,1.18,0.32),K_STOP,sm(seg01(t,0.0,0.22)))
        if t>=2.15: d['lh']=lerp3(K_STOP,K_IDLE_L,sm(seg01(t,2.15,2.5)))
        u=sm(seg01(t,0.12,0.42)); v=sm(seg01(t,0.42,0.75))
        d['rh']=lerp3(lerp3(K_IDLE_R,K_BELT,u),K_SHOW,v)
        if t>=0.75: d['rh']=(K_SHOW[0],K_SHOW[1]+0.03*math.sin(t*5),K_SHOW[2])   # shows it off, arm out
        if t>=2.45: d['rh']=lerp3(K_SHOW,K_UP,sm(seg01(t,2.45,P_START)))
        if t>=0.42: pr['pot']=(d['rh'],UPRIGHT)
    pp=pot_phase(t)
    if pp is not None:
        i,u,_=pp; hand,ax,ln,held=drink(u,first=(i==0)); d['rh']=hand; d['lean']+=ln
        if held: pr['pot']=(hand,ax)
    # ---- cheese 1: from behind his back, one bite
    if T_CHEESE[0]<=t<T_GULP+GULP_D:
        u=sm(seg01(t,*T_CHEESE)); d['rh']=lerp3(K_BACK_R,K_CH_R,u); d['lh']=lerp3(K_BACK_L,K_CH_L,u)
        c=lerp3((0,1.05,-0.32),(0,1.16,0.47),u); s=1.0
        if t>=T_GULP:
            g=seg01(t,T_GULP,T_GULP+GULP_D); c=lerp3(c,(0,1.5,0.3),g); s=1-g; d['rh']=lerp3(K_CH_R,(0.12,1.45,0.34),g); d['lh']=lerp3(K_CH_L,(-0.12,1.45,0.34),g)
            d['lean']-=0.12*math.sin(PI*g)
        pr['cheese']=(c,(0,0,1.0)); pr['cheese_s']=s
    if T_GULP+GULP_D<=t<T_GULP+0.6:                               # hands come down, a satisfied pat on the belly
        u=sm(seg01(t,T_GULP+GULP_D,T_GULP+0.6)); d['rh']=lerp3((0.12,1.45,0.34),(0.1,1.0,0.2),u); d['lh']=lerp3((-0.12,1.45,0.34),K_IDLE_L,u)
    if T_GULP+0.6<=t<T_TURN[0] and pp is None:
        d['rh']=lerp3((0.1,1.0,0.2),K_IDLE_R,sm(seg01(t,T_GULP+0.6,T_GULP+1.0)))
    # ---- turns away to his bag, walks there, rummages
    if t>=T_TURN[0]:
        d['yaw']=PI*sm(seg01(t,*T_TURN))
        z=lerp(KZ,KZ_BAG,seg01(t,*T_WALK)); d['base']=(0.0,0.0,z); d['walk']=(t*8.5 if 0<seg01(t,*T_WALK)<1 else 0.0)
        b=sm(seg01(t,*T_BEND)); d['lean']=0.6*b
        if b>0:
            r=0.5+0.5*math.sin(t*9.0); q=0.5+0.5*math.sin(t*7.0+1.3)
            d['rh']=lerp3(K_IDLE_R,(0.2,0.72+0.08*r,0.38),b); d['lh']=lerp3(K_IDLE_L,(-0.18,0.72+0.08*q,0.38),b); d['head']=0.1*math.sin(t*3)
    if t>=T_STAND[0]:
        st=sm(seg01(t,*T_STAND)); d['lean']=0.6*(1-st); d['head']=0.0
        d['rh']=lerp3((0.2,0.8,0.38),K_IDLE_R,st); d['lh']=lerp3((-0.18,0.8,0.38),K_IDLE_L,st)
        d['yaw']=PI+PI*sm(seg01(t,*T_TURN2))
        z=lerp(KZ_BAG,KZ,seg01(t,*T_WALK2)); d['base']=(0.0,0.0,z); d['walk']=(t*8.5 if 0<seg01(t,*T_WALK2)<1 else 0.0)
    if t>=T_DRAW[0]:
        u=sm(seg01(t,*T_DRAW)); d['rh']=lerp3(K_IDLE_R,K_READY,u); d['sword']='hand' if u>0.4 else 'hip'; d['swing']=lerp(0.0,0.9,u)
        d['lean']=0.06*u+0.02*math.sin(t*2.6)
    if t>=T_SHEATH[0]:                                            # sees the boss is back in pose: sheathes, second cheese
        u=sm(seg01(t,*T_SHEATH)); d['rh']=lerp3(K_READY,K_BACK_R,u); d['sword']='hand' if u<0.5 else 'hip'; d['swing']=0.9*(1-u)
        v=sm(seg01(t,*T_CHEESE2)); d['rh']=lerp3(d['rh'],K_CH_R,v); d['lh']=lerp3(K_BACK_L if u>=1 else K_IDLE_L,K_CH_L,v) if t>=T_CHEESE2[0] else lerp3(K_IDLE_L,K_BACK_L,u)
        if t>=T_CHEESE2[0]:
            lift=sm(seg01(t,T_CHEESE2[1],T_CHEESE2[1]+0.5)); c=lerp3((0,1.05,-0.32),(0,1.16,0.47),v); c=lerp3(c,(0,1.98,0.26),lift)
            d['rh']=lerp3(d['rh'],(0.32,1.86,0.24),lift); d['lh']=lerp3(d['lh'],(-0.32,1.86,0.24),lift)
            c=(c[0],c[1]+0.03*math.sin(t*6)*lift,c[2])
            pr['cheese']=(c,(0,0,1.0)); pr['cheese_s']=1.0
    return d,pr
def pile(t):
    """empty bottles on the floor: one per potion already tossed (they fly over his right shoulder)"""
    Q=[]; tos=[a+POT_D[i]*TOSS_AT for i,a in enumerate(POT_T)]+[a+0.95*TOSS_AT for a in BG_POT]
    for i,t0 in enumerate(tos):
        if t<t0: continue
        x,y,z,a=PILE[i]; ax=(math.cos(a),0,math.sin(a))
        u=seg01(t,t0,t0+0.3)
        if u<1:
            ks,_=kstate(t0); h=kT(ks,K_TOSS); p=np.array([lerp(h[0],x,u),lerp(h[1],y,u)+1.0*math.sin(PI*u),lerp(h[2],z,u)])
            Q+=potion(p,(math.cos(9*u),math.sin(9*u),0.3),0.95)
        else: Q+=potion((x,0.07,z),ax,0.95)
    return Q
def bag_items(t):
    """things he throws out of the bag while rummaging (boot, scroll, sock, a cheese wedge)"""
    if not (T_BEND[1]<=t<T_STAND[1]): return []
    Q=[]; cols=[FB.STEEL_D,(206,192,154),(220,60,60),CHEESE,(80,140,220)]
    for k in range(6):
        t0=T_BEND[1]+0.3+k*0.95; u=seg01(t,t0,t0+0.55)
        if t<t0: continue
        x0,z0=0.05,KZ_BAG-0.62; side=(-1)**k; x=x0+side*lerp(0.0,0.9,u); z=z0-0.25*u; y=0.45+1.1*math.sin(PI*u) if u<1 else 0.06
        c=cols[k%len(cols)]; Q+=box(x-0.08,x+0.08,y-0.05,y+0.05,z-0.12,z+0.12,c)
    return Q

# ======================= the boss =======================
BB=(0.0,0.0,9.8)
B_WIND_R=(0.35,3.95,-0.15); B_WIND_TIP=(0.25,6.6,-1.6)
B_FROZ_R=(0.45,3.8,0.7); B_FROZ_TIP=(0.2,3.05,3.7); B_FROZ_L=(-1.0,2.25,0.7)
B_CANE_R=(0.55,2.75,0.78); B_CANE_TIP=(0.6,0.0,1.6); B_BACK_L=(-0.68,1.9,-0.62)
B_REACH_L=(-0.32,2.05,-1.02); B_POP_L=(-0.14,3.02,0.66); B_IDLE_L=(-0.92,1.55,0.15)
def bstate(t):
    d=dict(base=BB,yaw=PI,rh=B_FROZ_R,lh=B_FROZ_L,tip=B_FROZ_TIP,lean=0.012*math.sin(t*2.2),head=0.04*math.sin(t*0.7),walk=0.0,
           eyes=1.0,glow=0.0,flip=0.0,bottle=None)
    # frame 0: the sword is already coming down; freezes at T_FREEZE (tiny overshoot)
    if t<T_FREEZE+0.2:
        u=sm(seg01(t+0.12,0.0,T_FREEZE+0.12)); o=0.06*math.sin(PI*seg01(t,T_FREEZE,T_FREEZE+0.2))
        d['rh']=lerp3(B_WIND_R,B_FROZ_R,u); d['tip']=lerp3(B_WIND_TIP,B_FROZ_TIP,u); d['tip']=(d['tip'][0],d['tip'][1]-o,d['tip'][2])
        d['lh']=lerp3((-0.9,2.9,0.3),B_FROZ_L,u); d['lean']+=0.08*u
    # frozen: the sword trembles a little more as the potions go on (arm fatigue)
    tr=0.004+0.03*seg01(t,P_START,T_PULL[1])
    if t>=T_FREEZE+0.2: d['rh']=(B_FROZ_R[0]+tr*math.sin(t*23),B_FROZ_R[1]+tr*math.sin(t*19+1),B_FROZ_R[2]); d['lean']+=0.08
    if T_LOW[0]<=t<ws('4',0)+0.1: d['glow']=sm(seg01(t,T_LOW[0]+0.2,T_LOW[1]+0.3))
    # "No." -> leans on the sword like a cane, left hand on the lower back, bends backwards (CRACK)
    if t>=T_CANE[0]:
        u=sm(seg01(t,*T_CANE)); d['rh']=lerp3(d['rh'],B_CANE_R,u); d['tip']=lerp3(B_FROZ_TIP,B_CANE_TIP,u); d['lh']=lerp3(B_FROZ_L,B_BACK_L,u)
        bend=sm(seg01(t,T_CANE[1],T_CRACK))*(1-0.55*sm(seg01(t,T_CRACK+0.1,T_CRACK+0.6)))*(1-0.85*sm(seg01(t,we('4',2)-0.1,T_SIDE[1])))   # stands up again for the sneak
        d['lean']=0.08*(1-u)-0.42*bend+0.012*math.sin(t*2.2)
        if t>=T_CRACK+0.6:                                         # keeps stretching: side twists, a second smaller bend on "screaming"
            d['head']=0.18*math.sin((t-T_CRACK)*2.4); d['lean']-=0.16*sm(seg01(t,T_CRACK2-0.3,T_CRACK2))*(1-sm(seg01(t,T_CRACK2+0.2,T_CRACK2+0.7)))
    # the sneak: the left hand goes behind the cape, the PAIN RELIEF bottle, pop, gulp, wobbly knees
    if t>=T_REACH[0]:
        u=sm(seg01(t,*T_REACH)); d['lh']=lerp3(B_BACK_L,B_REACH_L,u); d['head']=lerp(d['head'],0.35,u)       # glances at the knight
        if t>=T_BOTTLE:
            v=sm(seg01(t,*T_POP)); d['lh']=lerp3(lerp3(B_REACH_L,(-0.7,2.2,0.3),sm(seg01(t,T_BOTTLE,T_POP[0]))),B_POP_L,v)
            d['lean']+=-0.12*v; d['head']=lerp(d['head'],0.0,v)
            w=sm(seg01(t,*T_DOWN)); d['lh']=lerp3(d['lh'],(-0.75,1.95,0.45),w); d['lean']+=0.12*w
            ax=nz(lerp3((0,1.0,0),(0,-0.45,-0.89),v*(1-w)))
            hand=SS.bT(dict(base=d['base'],yaw=d['yaw'],lean=d['lean'],head=0.0),np.array(d['lh'])+np.array([0,0.12,0.02]))
            d['bottle']=(hand,FB.Ry(d['yaw'])@FB.Rx(d['lean'])@ax)
    if T_WOBBLE[0]<=t<T_WOBBLE[1]:
        k=win(t,*T_WOBBLE,0.15); d['walk']=0.2*k*math.sin(t*2*PI*3.3); d['lean']+=0.025*k*math.sin(t*2*PI*1.7)
        d['base']=(0.04*k*math.sin(t*2*PI*1.7),0.0,BB[2])
    # snap back: hide the bottle, sword up, eyes flare
    if t>=T_HIDE[0]:
        u=sm(seg01(t,*T_HIDE)); d['lh']=lerp3((-0.75,1.95,0.45),B_REACH_L,u)
        if u>=1: d['bottle']=None
        if d['bottle'] is not None:
            hand=SS.bT(dict(base=d['base'],yaw=d['yaw'],lean=d['lean'],head=0.0),np.array(d['lh'])+np.array([0,0.12,0.02])); d['bottle']=(hand,FB.Ry(d['yaw'])@np.array([0,1.0,0]))
        v=sm(seg01(t,*T_SNAP)); d['rh']=lerp3(B_CANE_R,B_FROZ_R,v); d['tip']=lerp3(B_CANE_TIP,B_FROZ_TIP,v); d['lh']=lerp3(d['lh'],B_FROZ_L,v)
        d['lean']=0.08*v+(-0.02)*(1-v)+0.012*math.sin(t*2.2); d['head']=0.0; d['flip']=0.6*math.sin(PI*v)
        d['glow']=math.exp(-max(0.0,t-T_SNAP[1])*3.0)*v
        if t>=T_SNAP[1]:                                           # frozen again; breathing hard (he only needed five seconds)
            b=math.exp(-(t-T_SNAP[1])*0.6); d['lean']+=0.03*b*math.sin(t*2*PI*1.4)
            tr2=0.012; d['rh']=(B_FROZ_R[0]+tr2*math.sin(t*23),B_FROZ_R[1]+tr2*math.sin(t*19+1),B_FROZ_R[2])
    return d
HORN_COL={FB.HORN:(128,112,92),FB.HORN_D:(100,88,74)}; HELM=(92,82,100)
def bmodel(base,yaw,rh,lh,tip,lean=0.0,head=0.0,walk=0.0,eyes=1.0,glow=0.0,flip=0.0,bottle=None,**_):
    st=dict(base=base,yaw=yaw,lean=lean,head=head)
    Q=FB.boss(base,yaw,walk=walk,rh=rh,lh=lh,lean=lean,head=head,sword='hand',tip=tip,eyes=eyes)
    hc=np.array(SS.bH(st,(0.0,3.18,0.0)))
    for q in Q:                                                    # horns darker + helmet lighter: from the side the near-black helmet vanished and
        c=HORN_COL.get(tuple(q['col']))                            # the two pale horns overlapped into one stalk that read as a raised arm
        if c: q['col']=c
        elif tuple(q['col'])==FB.DARK2 and np.linalg.norm(np.array(q['c'])-hc)<0.42: q['col']=HELM
    Q+=SS.boss_cape(st,flip)
    if glow>0.02:                                                  # red eyes flare: bigger, brighter slits
        c=tuple(int(lerp(120,v,glow)) for v in (255,140,110))
        for sx in (-1,1):
            a=SS.bH(st,(sx*0.05,3.055,0.352)); b_=SS.bH(st,(sx*0.23,3.145,0.352))
            Q+=box(a[0],b_[0],a[1],b_[1],a[2]-0.01,b_[2]+0.01,c,emit=True)
    if bottle is not None: Q+=pill_bottle(bottle[0],bottle[1],1.0)
    return Q

# ======================= camera: one take =======================
def orbit(ang,r,y,c=(0.0,9.8)):
    """camera on a circle round the boss (angle from +z, degrees)"""
    a=math.radians(ang); return (c[0]+r*math.sin(a),y,c[1]+r*math.cos(a))
HOOK=dict(cam=(-1.15,1.15,4.3),tgt=(0.3,2.5,9.4),fov=56)       # frame 0 = the loop shot
CLOSE=dict(cam=(-1.75,1.32,8.55),tgt=(0.12,1.42,6.55),fov=50)     # in front of the knight, the blade hangs over him
WIDE=dict(cam=(-1.95,2.3,1.5),tgt=(0.15,2.45,9.0),fov=58)          # side two-shot: the boss still waits
LOW=dict(ang=-158.0,r=4.3,y=0.5,tgt=(0.0,3.1,9.8),fov=60)       # low angle on the boss
BACKV=dict(ang=135.0,r=6.0,y=2.2,tgt=(0.0,2.3,9.7),fov=52)       # front-side: the cane, the arched back, the hand on the back (a pure back view made the horns read as raised arms)      # behind-left: the cane + the hand on the lower back
SIDE=dict(ang=96.0,r=5.3,y=2.4,tgt=(-0.6,2.25,8.4),fov=64)      # left side: pill hand, the knight far behind
TWO=dict(ang=128.0,r=6.6,y=2.1,tgt=(0.0,2.0,8.2),fov=60)          # two-shot from the other side
def _orb(o,ang=None,r=None,y=None):
    return orbit(o['ang'] if ang is None else ang,o['r'] if r is None else r,o['y'] if y is None else y)
def _ang_of(p): return math.degrees(math.atan2(p[0]-0.0,p[2]-9.8))
def orbit_glide(t,t0,t1,A,B,dirn=1,bulge=0.0):
    """glide on the circle from shot A to shot B (dicts with cam/tgt/fov or ang/r/y/tgt/fov); dirn=+1 angle increases"""
    pa=A['cam'] if 'cam' in A else _orb(A); pb=B['cam'] if 'cam' in B else _orb(B)
    aa,ab=_ang_of(pa),_ang_of(pb)
    if dirn>0 and ab<aa: ab+=360
    if dirn<0 and ab>aa: ab-=360
    ra,rb=math.hypot(pa[0],pa[2]-9.8),math.hypot(pb[0],pb[2]-9.8); u=motion.glide(seg01(t,t0,t1))
    return dict(cam=orbit(lerp(aa,ab,u),lerp(ra,rb,u)+bulge*math.sin(PI*u),lerp(pa[1],pb[1],u)+0.6*bulge*math.sin(PI*u)),tgt=lerp3(A['tgt'],B['tgt'],u),fov=lerp(A['fov'],B['fov'],u))
def shot_of(o): return dict(cam=o['cam'] if 'cam' in o else _orb(o),tgt=o['tgt'],fov=o['fov'])
def straight(t,t0,t1,A,B):
    A=shot_of(A); B=shot_of(B); u=motion.glide(seg01(t,t0,t1))
    return dict(cam=lerp3(A['cam'],B['cam'],u),tgt=lerp3(A['tgt'],B['tgt'],u),fov=lerp(A['fov'],B['fov'],u))
def knight_orbit(t,t0,t1,A,B,c=(0.0,KZ)):
    """glide on a circle round the knight (the pull-back reveal): angle, radius, height and target eased together"""
    pa,pb=A['cam'],B['cam']; aa=math.degrees(math.atan2(pa[0]-c[0],pa[2]-c[1])); ab=math.degrees(math.atan2(pb[0]-c[0],pb[2]-c[1]))
    ra,rb=math.hypot(pa[0]-c[0],pa[2]-c[1]),math.hypot(pb[0]-c[0],pb[2]-c[1]); u=motion.glide(seg01(t,t0,t1)); a=math.radians(lerp(aa,ab,u)); r=lerp(ra,rb,u)
    return dict(cam=(c[0]+r*math.sin(a),lerp(pa[1],pb[1],u),c[1]+r*math.cos(a)),tgt=lerp3(A['tgt'],B['tgt'],u),fov=lerp(A['fov'],B['fov'],u))
def creep(sh,t,t0,rate):
    return dict(cam=motion.dolly(sh['cam'],sh['tgt'],motion.creep(t,t0,rate,FPS)),tgt=sh['tgt'],fov=sh['fov'])
T_IN=(ws('1',0)+1.6,ws('2',1)-0.1)               # hook -> close on the knight (the potions)
def cam_shot(t):
    if t<T_IN[0]: return creep(HOOK,t,0.0,0.0010)
    if t<T_PULL[0]: return straight(t,*T_IN,creep(HOOK,T_IN[0],0.0,0.0010),creep(CLOSE,t,T_IN[1],0.0008) if t>T_IN[1] else CLOSE)
    if t<T_LOW[0]: return knight_orbit(t,*T_PULL,creep(CLOSE,T_PULL[0],T_IN[1],0.0008),WIDE)
    if t<T_WHIP[0]:                                  # low angle, strong push in
        sh=straight(t,*T_LOW,WIDE,LOW); return creep(sh,t,T_LOW[1],0.0035) if t>=T_LOW[1] else sh
    if t<T_SIDE[0]:
        lo=creep(shot_of(LOW),T_WHIP[0],T_LOW[1],0.0035)
        if t<T_WHIP[1]: return orbit_glide(t,*T_WHIP,lo,BACKV,-1,bulge=1.6)
        return creep(shot_of(BACKV),t,T_WHIP[1],0.0009)
    if t<T_TWO[0]:
        bk=creep(shot_of(BACKV),T_SIDE[0],T_WHIP[1],0.0009)
        if t<T_SIDE[1]: return orbit_glide(t,*T_SIDE,bk,SIDE,-1)
        return creep(shot_of(SIDE),t,T_SIDE[1],0.0010)
    sd=creep(shot_of(SIDE),T_TWO[0],T_SIDE[1],0.0010)
    if t<T_BACK[0]:
        if t<T_TWO[1]: return orbit_glide(t,*T_TWO,sd,TWO,+1)
        return creep(shot_of(TWO),t,T_TWO[1],0.0008)
    tw=creep(shot_of(TWO),T_BACK[0],T_TWO[1],0.0008)
    if t<T_BACK[1]: return orbit_glide(t,*T_BACK,tw,HOOK,+1)
    return HOOK                                      # the loop shot (frame 0 framing), held for the last line
def shake_px(t):
    k=motion.kick(t,T_CRACK,2.6,7,FPS) or motion.kick(t,T_CRACK2,1.4,6,FPS) or motion.kick(t,T_SNAP[1]-0.05,2.0,6,FPS)
    return (0.0,k)

# ======================= render =======================
RND=Renderer(W,H,fog=(16,10,16))
VI=[None]; ZB=[None]
def lights(t):
    L=[((x*0.85,y+0.4,z+0.4),(255,90,45),1.1+0.15*math.sin(t*11+k)) for k,(x,y,z) in enumerate(FB.TORCHES)]
    L.append(((0.0,5.0,5.0),(150,160,230),0.8)); L.append(((0.9,4.4,12.6),(255,170,120),1.4))      # cool fill + warm back light
    sh=cam_shot(t); L.append(((sh['cam'][0],sh['cam'][1]+1.2,sh['cam'][2]),(220,210,235),0.9))
    bs=bstate(t)
    if bs['glow']>0.02: L.append(((0.0,3.1,9.2),(255,40,30),2.2*bs['glow']))
    return L
CAM_OVR=os.environ.get('CAM_OVR')                    # debug: "ang,r,y,tx,ty,tz,fov" on the boss circle
def render3d(t):
    sh=cam_shot(t)
    if CAM_OVR:
        v=[float(x) for x in CAM_OVR.split(',')]; sh=dict(cam=orbit(v[0],v[1],v[2]),tgt=tuple(v[3:6]),fov=v[6])
    cam=Camera.look(sh['cam'],sh['tgt'])
    bs=bstate(t); B=bmodel(**bs); ks,pr=kstate(t); K=FB.knight(**ks)
    if pr['pot'] is not None: K+=potion(kT(ks,np.array(pr['pot'][0])+np.array([0,0.11,0.02])),FB.Ry(ks['yaw'])@FB.Rx(ks['lean'])@np.array(pr['pot'][1]))
    if pr['cheese'] is not None: K+=cheese(kT(ks,pr['cheese'][0]),FB.Ry(ks['yaw'])@np.array(pr['cheese'][1]),pr['cheese_s'])
    layers=[FB.ARENA,FB.gate_doors(0.0),FB.torches(t),B,FB.prelit(K,sh['cam']),pile(t),bag(t),bag_items(t)]
    img,vi,zb=zrender(RND,cam,layers,lights(t),fov=sh['fov'],fog_start=9,fog_end=28,ambient=0.37,shake=shake_px(t),return_z=True)
    VI[0]=vi; ZB[0]=zb
    return post.ps1(img),vi

# ======================= 2D: HUD, floaters, CRACK, stat card, tag =======================
def otext(d,s,x,y,col,sc=1):
    o=max(1,sc//2)
    for ox,oy in ((-1,0),(1,0),(0,-1),(0,1),(-1,-1),(1,1),(-1,1),(1,-1)): font.text(d,s,x+ox*o,y+oy*o,(0,0,0),sc,None)
    font.text(d,s,x,y,col,sc,None)
def ctext(d,s,y,col,sc=1): otext(d,s,(W-font.width(s,sc))//2,y,col,sc)
def proj(p):
    if VI[0] is None: return None
    q=RND.project(p,VI[0]); return None if q is None else (q[0],q[1])
def hero_hp(t):
    if t<P_START: return 3
    n=sum(1 for i,a in enumerate(POT_T) if t>=a+POT_D[i]*0.55)
    return min(100,3+20*n)
def potions_used(t): return sum(1 for i,a in enumerate(POT_T) if t>=a+POT_D[i]*0.55)
HUD_ON=lambda t: t<T_PULL[1]+0.2 or t>=T_HP-0.05
HY=27
def bar(d,x,y,w,h,frac,col):
    d.rectangle([x-1,y-1,x+w,y+h],fill=(0,0,0)); d.rectangle([x,y,x+w-1,y+h-1],fill=(50,40,46))
    if frac>0: d.rectangle([x,y,x+max(1,int(w*frac))-1,y+h-1],fill=col)
def hud(d,t):
    if HUD_ON(t):
        otext(d,'BOSS HP: 980/1000',10,HY,WHT); bar(d,118,HY+1,50,5,0.98,(200,40,40))
        hp=100 if t>=T_HP-0.05 else hero_hp(t); low=hp<=20
        col=(RED if int(t*5)%2==0 else (120,30,30)) if low else GRN
        s=f'HERO HP: {hp}/100'
        if t>=T_HP-0.05 and t<T_HP+0.35 and int(t*12)%2==0: col=WHT
        otext(d,s,10,HY+11,col); bar(d,118,HY+12,50,5,hp/100,col if not low else RED)
        if P_START-0.1<=t<T_PULL[1]+0.2 and potions_used(t)>0:
            n=potions_used(t); otext(d,f'POTIONS: {n}',10,HY+22,(255,120,130))
    # +20 HP floaters over the knight's head
    for i,a in enumerate(POT_T):
        t0=a+POT_D[i]*0.55
        if t0<=t<t0+0.7:
            p=proj(kT(kstate(t0)[0],(0,1.85,0)))
            if p:
                u=(t-t0)/0.7; x=int(p[0]+(-34 if i%2 else 26)+((i*5)%7)-3-font.width('+20 HP',1)); y=int(p[1]-4-24*u-(i%3)*5)
                x=int(min(W*0.86-font.width('+20 HP',2),max(W*0.06,x+font.width('+20 HP',1)//2)))
                if u<0.85 or int(t*24)%2: otext(d,'+20 HP',x,y,GRN,1 if i>1 else 2)
    if T_GULP<=t<T_GULP+0.9:
        p=proj(kT(kstate(T_GULP)[0],(0,1.9,0)))
        if p:
            u=(t-T_GULP)/0.9; s='+100 HP'; w=font.width(s,2); otext(d,s,int(min(W*0.86-w,max(W*0.06,p[0]-w/2))),int(p[1]-8-18*u),YEL,2)
    if T_HP<=t<T_HP+1.1:                                           # FULL HP pop over the knight
        p=proj(kT(kstate(T_HP)[0],(0,1.9,0)))
        if p:
            u=(t-T_HP)/1.1; s='HP: 100/100'; sc=2; w=font.width(s,sc); otext(d,s,int(min(W*0.86-w,max(W*0.06,p[0]-w/2))),int(p[1]-10-10*u),GRN,sc)
    crack(d,t); stat_card(d,t); pain_tag(d,t)
def burst(d,cx,cy,r1,r2,n,col,rot=0.0,sy=1.0):
    pts=[]
    for k in range(2*n):
        a=rot+PI*k/n; r=r1 if k%2==0 else r2; pts.append((cx+r*math.cos(a),cy+sy*r*math.sin(a)))
    d.polygon(pts,fill=col)
def crack_anchor():
    """screen point beside the boss's lower back (never on his face)"""
    bs=bstate(T_CRACK+0.05); p=proj(tuple(SS.bT(bs,(-0.7,1.9,-0.7)))); return p
def crack(d,t):
    for t0,big in ((T_CRACK,True),(T_CRACK2,False)):
        if not (t0<=t<t0+(0.75 if big else 0.55)): continue
        p=crack_anchor()
        if p is None: continue
        u=(t-t0)/(0.75 if big else 0.55); pop=1.0+0.25*math.exp(-(t-t0)*14); sc=2 if big else 1
        s='CRACK!'; w=font.width(s,sc); cx=min(W*0.86-w/2-8,max(W*0.05+w/2+8,p[0]-30)); cy=H*0.532                 # the strip between the helmet (<= 0.48) and the word-pop (>= 0.59)
        r=int((w/2+4)*pop)
        sy=(15 if big else 10)/r
        burst(d,cx,cy,r+3,r*0.62+3,9,(0,0,0),0.2,sy); burst(d,cx,cy,r,r*0.62,9,YEL if int(t*16)%2 else WHT,0.2,sy)
        otext(d,s,int(cx-w/2),int(cy-7*sc/2),RED,sc)
CARD_ROWS=[('ARMOR: 420 LBS',WHT),('AGE: 64',WHT),('BACK: CRITICAL',RED)]
def card_box(t):
    """(x0,y0,x1,y1) of the stat card in 180x320 px: centred over the boss's head, its bottom 6 px above the horn tips"""
    bs=bstate(t); st=dict(base=bs['base'],yaw=bs['yaw'],lean=bs['lean'],head=bs['head'])
    tops=[proj(tuple(SS.bH(st,(sx*0.8,4.2,-0.05)))) for sx in (-1,1)]+[proj(tuple(SS.bH(st,(0.0,3.62,0.0))))]
    tops=[p for p in tops if p]
    if not tops: return None
    cx=sum(p[0] for p in tops)/len(tops); ytop=min(p[1] for p in tops)
    w=font.width('BACK: CRITICAL',1)+12; h=3*10+8
    x0=int(min(W*0.95-w,max(W*0.05,cx-w/2))); y1=int(ytop-6); y0=y1-h
    return (x0,y0,x0+w,y1)
def stat_card(d,t):
    if not (T_CARD[0]<=t<T_SIDE[0]+0.15): return
    b=card_box(t)
    if b is None: return
    x0,y0,x1,y1=b; a=sm(seg01(t,T_CARD[0],T_CARD[0]+0.12))
    d.rectangle([x0-1,y0-1,x1+1,y1+1],fill=(0,0,0)); d.rectangle([x0,y0,x1,y1],fill=(36,24,30)); d.rectangle([x0,y0,x1,y0+1],fill=(200,40,40))
    for k,(s,col) in enumerate(CARD_ROWS):
        if t<T_CARD[k]: continue
        if k==2 and int(t*4)%2: col=(255,140,140)
        otext(d,s,x0+6,y0+6+k*10,col)
def pain_tag(d,t):
    if not (T_PAINTAG[0]<=t<T_PAINTAG[1]): return
    bs=bstate(t)
    if bs['bottle'] is None: return
    p=proj(tuple(bs['bottle'][0]))
    if p is None: return
    st=dict(base=bs['base'],yaw=bs['yaw'],lean=bs['lean'],head=bs['head'])
    tops=[proj(tuple(SS.bH(st,(sx*0.8,4.2,-0.05)))) for sx in (-1,1)]+[proj(tuple(SS.bH(st,(0.0,3.62,0.0))))]; tops=[q for q in tops if q]
    s='PAIN RELIEF'; w=font.width(s,1); ytop=min([q[1] for q in tops]+[p[1]])
    x=int(min(W*0.86-w-4,max(W*0.06,p[0]-w/2))); y=int(max(H*0.1,ytop-16))
    d.rectangle([x-3,y-3,x+w+2,y+9],fill=(0,0,0)); d.rectangle([x-2,y-2,x+w+1,y+8],fill=(232,232,224)); font.text(d,s,x,y,PILL_RED,1,None)

# ======================= subtitles (word-pop), the closing question, the like toast =======================
LINES=[(f'{k}.{i}',SENT_T[(k,i)]) for k,i in ORDER]
WP=look.WordPop(SCRX,LINES,W,H,S,hil=('WHY','MID-FIGHT','THREE','TWELVE','CHEESE','ONCE','HONOR','NO','POUNDS','SCREAMING','CAPE',
                'PAINKILLERS','HOLD','POLITE','BREATHE','ASK'),sub_y=0.62,size=88)
Q_TXT=('Which boss waited for your 12 potions?',); Q_T0=DUR-2.0; Q_PX=48; Q_Y=(0.20,)     # one row: the whole text inside 18-22 %
def _qfont():
    from PIL import ImageFont
    for p in (r'C:\Windows\Fonts\ARLRDBD.TTF',r'C:\Windows\Fonts\arialbd.ttf','arialbd.ttf'):
        try: return ImageFont.truetype(p,Q_PX)
        except OSError: pass
QF=_qfont()
def q_overlay(t):
    if t<Q_T0: return None
    a=min(1.0,(t-Q_T0)/0.12); ov=Image.new('RGB',(W*S,H*S),(0,0,0)); m=Image.new('L',(W*S,H*S),0)
    do=ImageDraw.Draw(ov); dm=ImageDraw.Draw(m); sw=5
    for tx,yf in zip(Q_TXT,Q_Y):
        l,tp,r,bt=QF.getbbox(tx,stroke_width=sw); x=(W*S-(r-l))/2-l; y=H*S*yf-(bt-tp)/2-tp
        do.text((x,y),tx,font=QF,fill=(255,255,255),stroke_width=sw,stroke_fill=(0,0,0)); dm.text((x,y),tx,font=QF,fill=int(255*a),stroke_width=sw,stroke_fill=int(255*a))
    return ov,m
CTA=cta.Achievement(t0=CTA_T,lang='en')
def frame_low(t):
    img,vi=render3d(t); d=ImageDraw.Draw(img); hud(d,t); return img
def frame_final(t):
    arr=post.upscale(frame_low(t),S); arr=WP.apply(arr,t)
    qo=q_overlay(t)
    if qo: al=np.asarray(qo[1]).astype(np.float32)[...,None]/255.0; arr=arr*(1-al)+np.asarray(qo[0]).astype(np.float32)*al
    arr=CTA.apply(arr,t)
    return arr
def frame(t):
    return Image.fromarray(np.clip(frame_final(t),0,255).astype(np.uint8)).resize((W,H),Image.BOX)

TEST=os.environ.get('TEST')
if TEST and __name__=='__main__':
    ims=[Image.fromarray(np.clip(frame_final(float(x)),0,255).astype(np.uint8)).resize((270,480),Image.BOX) for x in TEST.split(',')]
    shp=Image.new('RGB',(len(ims)*272,480))
    for i,im in enumerate(ims): shp.paste(im,(i*272,0))
    shp.save(os.environ.get('TEST_OUT','test.png')); sys.exit()
if __name__=='__main__' and os.environ.get('PART')=='times':
    for (k,i),t0 in SENT_T.items(): a,b,tx=SCR['sent'][k][i]; print(f'{t0:6.2f}-{t0+b-a:6.2f}  {k}.{i}  {tx}')
    print('DUR',DUR,'N',N,'beats',[round(x,2) for x in SEC]); print('potions',[round(x,2) for x in POT_T],'gulp',round(T_GULP,2),'crack',round(T_CRACK,2),'snap',round(T_SNAP[0],2)); sys.exit()

# ======================= QA manifest (tools/qa/scene_qa.py) =======================
def _geom(t,name,st,V):
    out=[]
    if V[:,1].min()<-0.05: out.append(('floor',f'{name} under the floor'))
    if (np.abs(V[:,0])>7.9).any() or (V[:,2]>17.9).any() or (V[:,2]<0.1).any(): out.append(('wall',f'{name} inside an arena wall'))
    return out
def _kn(t): return kstate(t)[0]
def _bs(t): return bstate(t)
QA=dict(fps=FPS,dur=DUR,W=W,frame=frame,
    chars={'knight':(_kn,lambda **st: FB.knight(**st),'sword','hip'),'boss':(_bs,lambda **st: bmodel(**st),'none','none')},
    geom=_geom,camera=lambda t: cam_shot(t)['cam'],min_cam_dist=0.4,camera_ok=lambda p: -7.5<p[0]<7.5 and 0.2<p[2]<17 and 0.1<p[1]<6,
    allow_jump=[],allow_teleport=[],
    weapon_events=[('knight',T_DRAW[0]+0.14,'hip','hand'),('knight',T_SHEATH[0]+0.1,'hand','hip')],
    scenes=[dict(id=f's{i+1}',t0=SEC[i],t1=SEC[i+1],action=a) for i,a in enumerate((
        'hook: the sword comes down and freezes, the knight raises a hand + shows a red potion, HUD BOSS 980 / HERO 3 (HOOK shot)',
        'setup: 12 potions (+20 HP each), a cheese wheel in one bite, pull back: the boss still waits (CLOSE -> WIDE)',
        'fake theory: low angle push on the boss, red eyes flare (LOW)',
        'payoff: whip to his back, sword as a cane, hand on the lower back, CRACK!, stat card (BACK)',
        'the sneak: the knight rummages his bag far away, PAIN RELIEF from behind the cape, wobbly knees (SIDE)',
        'recover: HP 100/100, sword drawn, the boss hides the bottle + snaps into pose (TWO)',
        'loop: back to the frame-0 shot, the knight pulls a second cheese, the question (HOOK)'))],
    texts=lambda: [('hud','BOSS HP: 980/1000',1),('hud','HERO HP: 100/100',1),('hud','POTIONS: 12',1),('hud','+20 HP',2),('hud','+100 HP',2),
                   ('hud','HP: 100/100',2),('hud','CRACK!',3),('hud','BACK: CRITICAL',1),('hud','PAIN RELIEF',1)])

# ======================= AUDIO =======================
def build_audio(path):
    import soundfile as _sf
    s=Sound(DUR,loop=False,seed=11); sr=s.sr; n=s.n; t=s.t; BED=np.zeros(n); FX=np.zeros(n); MUS=np.zeros(n)
    def put(buf,x,t0,v=1.0):
        i=int(round(t0*sr))
        if i>=n: return
        if i<0: x=x[-i:]; i=0
        j=min(n,i+len(x)); buf[i:j]+=(x*v)[:j-i]
    def nb(t0,d,lo,hi,v,seed,shape=2,buf=None): put(FX if buf is None else buf,s.filt_short(s.noise(d,seed),lo=lo,hi=hi)*np.sin(np.pi*s.T(d)/d)**shape,t0,v)
    def tone(t0,m,d,v,wave='sq',duty=0.5,dec=3.0,att=0.005,buf=None,glide=0.0):
        f=440*2**((m-69)/12); tt=s.T(d); fr=f*(1+glide*tt/d); ph=np.cumsum(fr)/sr%1
        x=np.where(ph<duty,1.0,-1.0) if wave=='sq' else (4*np.abs(ph-0.5)-1 if wave=='tri' else (2*ph-1 if wave=='saw' else np.sin(2*np.pi*ph)))
        put(FX if buf is None else buf,x*np.minimum(1,tt/att)*np.exp(-tt*dec),t0,v)
    def thud(t0,f=55,v=0.3,d=0.6):
        tt=s.T(d); put(FX,np.sin(2*np.pi*f*tt*(1-0.3*tt/d))*np.exp(-tt*8)+s.filt_short(s.noise(d,int(t0*13)),lo=60,hi=700)*np.exp(-tt*12)*0.6,t0,v)
    def clank(t0,v=0.15,seed=0):
        tt=s.T(0.5); put(FX,sum(np.sin(2*np.pi*f*tt)*np.exp(-tt*k) for f,k in ((310,6),(820,9),(1490,14)))*0.4+s.filt_short(s.noise(0.5,seed),lo=1200,hi=6000)*np.exp(-tt*30),t0,v)
    def whoosh(t0,d=0.35,v=0.08,seed=0,lo=300,hi=3000): nb(t0,d,lo,hi,v,seed,shape=3)
    def glug(t0,v=0.11,seed=0,k=3):
        """bubbly swallow: k low gulps (pitch drop + bubble noise)"""
        for j in range(k):
            d=0.09; tt=s.T(d); f=lerp(260,150,j/max(1,k-1))
            x=np.sin(2*np.pi*f*tt*(1-0.35*tt/d))*np.sin(np.pi*tt/d)**2+0.5*s.filt_short(s.noise(d,seed*7+j),lo=200,hi=900)*np.sin(np.pi*tt/d)
            put(FX,x,t0+j*0.075,v)
    def clink(t0,v=0.05,seed=0):
        tt=s.T(0.25); put(FX,(np.sin(2*np.pi*2630*tt)+0.6*np.sin(2*np.pi*3910*tt))*np.exp(-tt*28)+0.3*s.filt_short(s.noise(0.25,seed),lo=3000,hi=9000)*np.exp(-tt*60),t0,v)
    def crunch(t0,v=0.35,seed=0,k=7):
        """bone crack: a cluster of sharp clicks + a dry low knock"""
        rng_=np.random.default_rng(seed)
        for j in range(k):
            d=0.02; tt=s.T(d); put(FX,s.filt_short(s.noise(d,seed*11+j),lo=900,hi=7000)*np.exp(-tt*260),t0+j*rng_.uniform(0.008,0.022),v*rng_.uniform(0.6,1.0))
        tt=s.T(0.18); put(FX,np.sin(2*np.pi*120*tt)*np.exp(-tt*40)+0.4*s.filt_short(s.noise(0.18,seed+5),lo=100,hi=900)*np.exp(-tt*35),t0,v*0.9)
    def creak(t0,d=0.45,v=0.05,f0=180,seed=0):
        tt=s.T(d); ph=np.cumsum(f0*(1+0.25*np.sin(2*np.pi*3*tt))*(1+0.4*tt/d))/sr%1
        x=s.filt_short((2*ph-1)*(0.6+0.4*np.sign(np.sin(2*np.pi*28*tt))),lo=300,hi=2400)*np.sin(np.pi*tt/d)**1.5; put(FX,x,t0,v)
    def rattle(t0,d=0.35,v=0.05,seed=0):
        rng_=np.random.default_rng(seed); k=int(d*38)
        for j in range(k):
            tt=s.T(0.012); put(FX,np.sin(2*np.pi*rng_.uniform(3200,5200)*tt)*np.exp(-tt*500),t0+rng_.uniform(0,d),v*rng_.uniform(0.5,1))
    # ---- bed: low drone + torch crackle (dungeon), never silent
    BED+=s.filt(s.rng.normal(0,1,n),lo=30,hi=200)*0.11
    BED+=(np.sin(2*np.pi*55*t)+0.6*np.sin(2*np.pi*82.4*t+0.5))*0.02*(0.8+0.2*np.sin(2*np.pi*0.3*t))
    BED+=soft_fire(s,level=0.009,crackles_per_s=4,seed=31)
    # ---- music: boss-battle ostinato (hook + setup, back from the snap to the end), mock-epic swell on the fake theory, sneaky pizzicato
    BPM=150; st_=60/BPM/2; seq=[38,38,41,38,40,38,36,38]
    def ost(a,b,v=0.05):
        k=int(math.floor(a/st_))
        while k*st_<b:
            tt=k*st_
            if tt>=a: tone(tt,seq[k%8],st_*0.9,v,'sq',duty=0.25,dec=7,buf=MUS); tone(tt,seq[k%8]+12,st_*0.5,v*0.35,'tri',dec=10,buf=MUS)
            if k%4==0 and tt>=a: nb(tt,0.06,60,300,v*1.6,500+k,buf=MUS)
            k+=1
    ost(0.0,ws('3',0)-0.1); ost(T_SNAP[1],DUR,0.055)
    a3,b3=ws('3',0)-0.05,ws('4',0)+0.02                              # mock-epic choir swell, cut dead on "No."
    tt=t[(t>=a3)&(t<b3)]; env=np.minimum(1,(tt-a3)/1.4)*np.where(tt>b3-0.03,0,1)
    pad=sum(np.sin(2*np.pi*f*tt+0.3*np.sin(2*np.pi*5*tt))*g for f,g in ((73.4,1),(110,0.7),(146.8,0.6),(174.6,0.5),(220,0.35),(293.7,0.25)))
    MUS[(t>=a3)&(t<b3)]+=pad*env*0.035
    tone(ws('4',0)-0.02,62,0.35,0.05,'saw',dec=6,glide=-0.7,buf=MUS)                   # the swell dies (tape stop)
    for k,m in enumerate([62,65,64,62,60,62,65,67,65,64]):                             # sneaky pizzicato under the sneak
        tt0=T_SIDE[0]-0.05+k*0.55
        if tt0<T_HIDE[0]-0.1: tone(tt0,m,0.12,0.04,'tri',dec=22,buf=MUS); tone(tt0+0.275,m-12,0.1,0.03,'tri',dec=22,buf=MUS)
    # ---- hook: the swing (already moving at frame 0), the freeze, the STOP hand, the potion
    whoosh(0.0,0.4,0.11,1,200,2500); tone(T_FREEZE,93,0.6,0.03,'sin',dec=5); tone(T_FREEZE+0.01,100,0.5,0.015,'sin',dec=6); clank(T_FREEZE,0.08,2)
    whoosh(0.05,0.18,0.05,3,800,4000)
    tone(0.62,84,0.12,0.03,'sin',dec=18); tone(0.7,91,0.18,0.03,'sin',dec=12)                  # the potion shows (sparkle)
    # ---- potions: cork pop, GLUG, +HP blip, toss + clink on the pile
    for i,a in enumerate(POT_T+BG_POT):
        d=POT_D[i] if i<12 else 0.95; v=1.0 if i<12 else 0.6
        nb(a+0.02*d,0.05,1500,6000,0.05*v,100+i)
        glug(a+0.3*d,0.12*v,i,k=3 if d>0.25 else 2)
        if i<12: tone(a+0.55*d,84+min(i,5),0.08,0.03,'sq',duty=0.25,dec=14); tone(a+0.55*d+0.05,91+min(i,5),0.1,0.025,'sq',duty=0.25,dec=12)
        clink(a+d*TOSS_AT+0.3,0.05*v,200+i)
    # ---- cheese: pull, the giant GULP, crumbs, +100 HP
    whoosh(T_CHEESE[0],0.35,0.06,9); tt=s.T(0.45)
    put(FX,np.sin(2*np.pi*(150-80*tt/0.45)*tt)*np.sin(np.pi*tt/0.45)**1.2+0.4*s.filt_short(s.noise(0.45,77),lo=150,hi=700)*np.sin(np.pi*tt/0.45),T_GULP,0.22)
    for k,m in enumerate((72,76,79,84)): tone(T_GULP+0.25+k*0.06,m,0.18,0.03,'sq',duty=0.25,dec=7)
    whoosh(T_PULL[0],0.9,0.035,11,150,1200)
    # ---- fake theory: low glow hum
    tt=s.T(2.6); put(FX,np.sin(2*np.pi*48*tt)*np.minimum(1,tt/1.0)*np.exp(-np.maximum(0,tt-2.0)*4),T_LOW[0]+0.3,0.12)
    # ---- payoff: whip, sword down as a cane (thud), stretch creaks, CRACK, smaller crack, stat card blips, CRITICAL beeps
    whoosh(T_WHIP[0],0.38,0.12,12,300,5000); thud(T_CANE[1]-0.05,50,0.22,0.5); clank(T_CANE[1]-0.05,0.07,13)
    creak(T_CANE[1],0.5,0.05,160,1); crunch(T_CRACK,0.42,3); creak(T_CRACK+0.6,0.6,0.04,140,2); crunch(T_CRACK2,0.24,4,k=4); creak(T_CRACK2+0.1,0.5,0.035,170,3)
    for k,tc in enumerate(T_CARD): tone(tc,88+k*2,0.06,0.04,'sq',dec=40)
    for k in range(3): tone(T_CARD[2]+0.15+k*0.22,57,0.12,0.04,'sq',duty=0.4,dec=12)
    # ---- the knight walks to his bag, rummages (cloth + clatter)
    for k in range(3): nb(T_WALK[0]+0.1+k*0.22,0.1,900,5000,0.05,300+k); clank(T_WALK[0]+0.1+k*0.22,0.03,310+k)
    clank(T_TURN[0],0.05,315); nb(T_TURN[0],0.25,300,2500,0.04,316)
    for k in range(6): t0=T_BEND[1]+0.3+k*0.95; nb(t0,0.22,400,3000,0.03,320+k); clank(t0+0.55,0.035,330+k)
    # ---- the sneak: cape rustle, rattle, cap pop, gulp, knee creaks
    nb(T_REACH[0],0.4,300,2500,0.05,400); rattle(T_BOTTLE,0.3,0.05,401); tone(T_POP[0]+0.1,86,0.05,0.04,'sq',dec=60)
    rattle(T_POP[1]-0.1,0.35,0.06,402); glug(T_GULP2,0.1,40,k=2)
    nb(we('5',1)+0.02,0.5,250,1800,0.06,403)                                   # relieved exhale through the visor (breath noise, no voice)
    creak(T_WOBBLE[0]+0.1,0.4,0.04,260,5); creak(T_WOBBLE[0]+0.7,0.4,0.04,230,6); creak(T_WOBBLE[0]+1.2,0.35,0.035,280,7)
    # ---- recover: HP full chime, the sword draw, the boss snaps back (whoosh + clank + eyes)
    clank(T_STAND[0],0.07,520); nb(T_STAND[0],0.3,300,2500,0.05,521)
    for k in range(3): nb(T_WALK2[0]+0.05+k*0.2,0.1,900,5000,0.05,522+k); clank(T_WALK2[0]+0.05+k*0.2,0.03,530+k)
    for k,m in enumerate((76,79,84,88)): tone(T_HP+k*0.06,m,0.25,0.035,'sq',duty=0.25,dec=5)
    nb(T_DRAW[0],0.25,1500,7000,0.05,500); tone(T_DRAW[0]+0.15,91,0.3,0.02,'sin',dec=6)
    nb(T_HIDE[0],0.12,500,3000,0.04,501); whoosh(T_SNAP[0],0.3,0.12,502,200,3000); clank(T_SNAP[1]-0.04,0.14,503); thud(T_SNAP[1]-0.02,48,0.18,0.4)
    tt=s.T(0.6); put(FX,np.sin(2*np.pi*55*tt)*np.exp(-tt*4),T_SNAP[1],0.08)
    nb(T_SHEATH[0],0.18,1500,6000,0.035,504); whoosh(T_CHEESE2[0],0.3,0.05,505)
    put(FX,np.zeros(1),0,0)
    import nightkit.cta as _c; put(FX,_c.chime(sr),CTA.t0,1.0)
    # ---- voice: sentence by sentence
    NB=np.zeros(n); wins=[]
    for (k,i),t0 in SENT_T.items():
        y,ar=_sf.read(os.path.join(TTS_DIR,VOICE,f'{k}.wav')); y=y if y.ndim==1 else y.mean(1)
        a,b,_=SCR['sent'][k][i]; y=y[int(a*ar):int(b*ar)]
        y=np.interp(np.arange(int(len(y)*sr/ar))/sr,np.arange(len(y))/ar,y); put(NB,y,t0); wins.append((t0,t0+len(y)/sr))
    g=duck_envelope(n,sr,wins,-8.0,0.05,0.25); gm=duck_envelope(n,sr,wins,-10.0,0.05,0.25)
    bed=BED*g; mus=MUS*gm; fx=FX*(0.45+0.55*g)
    L=bed+fx+mus; R_=np.roll(bed,700)+np.roll(fx,200)+np.roll(mus,90); pk=max(np.abs(L).max(),np.abs(R_).max()); gv=pk*2.4/np.abs(NB).max()
    if os.environ.get('MIXREPORT'):
        for (k,i),(a,b) in zip(SENT_T.keys(),wins):
            ia,ib=int(a*sr),int(b*sr); v=NB[ia:ib]*gv; bg=(L[ia:ib]+R_[ia:ib])/2
            print(f'{k}.{i} {a:6.2f}  voice/background {20*np.log10(np.sqrt((v**2).mean())/max(1e-9,np.sqrt((bg**2).mean()))):+.1f} dB')
    s.L=L+NB*gv; s.R=R_+NB*gv; s.reverb(0.12,length=1.3,decay=3.0)
    end=np.clip((DUR-t)/0.03,0,1); s.L*=end; s.R*=end
    return s.save(path,peak=0.9)

# ======================= QA (PART=qa): Enes's 4 rules =======================
SAFE=dict(top=0.08,bottom=0.80,left=0.05,right=0.95,right_btn=0.86,btn_y=0.45)
NEAR_MIN=0.75                                    # m: nothing of the knight / boss closer to the lens than this while in frame
def _safe_bad(b):
    x0,y0,x1,y1=b; out=[]
    if y0<SAFE['top']: out.append('top')
    if y1>SAFE['bottom']: out.append('bottom')
    if x0<SAFE['left']: out.append('left')
    if x1>SAFE['right'] or (x1>SAFE['right_btn'] and y1>SAFE['btn_y']): out.append('right')
    return out
def _bbox(mask):
    ys,xs=np.nonzero(mask)
    if len(xs)==0: return None
    h,w=mask.shape; return (xs.min()/w,ys.min()/h,(xs.max()+1)/w,(ys.max()+1)/h)
def face_box(t):
    """screen box (fractions) of the boss's helmet + eyes (the head box), None if off screen"""
    bs=bstate(t); st=dict(base=bs['base'],yaw=bs['yaw'],lean=bs['lean'],head=bs['head']); P=[]
    for x in (-0.32,0.32):
        for y in (2.86,3.5):
            for z in (-0.32,0.36):
                q=RND.project(tuple(SS.bH(st,(x,y,z))),VI[0])
                if q: P.append(q)
    if len(P)<8: return None
    xs=[p[0] for p in P]; ys=[p[1] for p in P]; b=(max(0,min(xs))/W,max(0,min(ys))/H,min(W,max(xs))/W,min(H,max(ys))/H)
    return b if b[2]>b[0] and b[3]>b[1] else None
def _hit(a,b,m=0.004): return not (a[2]<=b[0]+m or b[2]<=a[0]+m or a[3]<=b[1]+m or b[3]<=a[1]+m)
def near_plane(t,vi):
    """closest knight / boss vertex in front of the lens that falls inside the frame (+10 % margin)"""
    cx,cy,cz,ca,sa,cp,sp,fpx=vi; ks,pr=kstate(t); V=[v for q in FB.knight(**ks)+bmodel(**bstate(t)) for v in q['p']]
    V=np.array(V,float); px,py,pz=V[:,0]-cx,V[:,1]-cy,V[:,2]-cz
    X=ca*px-sa*pz; Z=sa*px+ca*pz; Y=cp*py-sp*Z; Z2=sp*py+cp*Z
    inside=(Z2>-0.5)&(np.abs(fpx*X/np.maximum(Z2,0.05))<W*0.6)&(np.abs(fpx*Y/np.maximum(Z2,0.05))<H*0.6)
    return float(Z2[inside].min()) if inside.any() else 99.0
def run_qa(step=1):
    sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tools','qa'))
    from overlap_qa import cells
    from scipy import ndimage
    issues=[]; prev=None; whips=[T_WHIP,T_SIDE,T_TWO,T_BACK]; qcheck=[]
    for f in range(0,N,step):
        t=f/FPS
        bs=bstate(t); ks,pr=kstate(t)
        Vb=np.array([v for q in bmodel(**bs) for v in q['p']]); Vk=np.array([v for q in FB.knight(**ks) for v in q['p']])
        issues+=[(t,k,m) for k,m in _geom(t,'boss',bs,Vb)]+[(t,k,m) for k,m in _geom(t,'knight',ks,Vk)]
        # knight x boss overlap (6 cm cells)
        cb,bb=cells(bmodel(**bs),0.06); ck,bk=cells(FB.knight(**ks),0.06)
        if bb is not None and bk is not None and not (np.any(bb[1]<bk[0]) or np.any(bk[1]<bb[0])):
            n_=len(cb&ck)
            if n_>=6: issues.append((t,'overlap',f'knight x boss {n_} cells'))
        # props through bodies: the held potion / cheese inside the knight's head or torso
        # camera: speed jumps (whips are planned glides: their ends are smooth, so only report > 0.35 m/frame outside them)
        sh=cam_shot(t); p=np.array(sh['cam'],float); g=np.array(sh['tgt'],float); a=(g-p)/np.linalg.norm(g-p)
        if prev is not None and step==1:
            vel=(p-prev[0]); dv=np.linalg.norm(vel-(prev[3] if prev[3] is not None else vel)); ang=math.degrees(math.acos(min(1.0,float(a@prev[1]))))
            inwhip=any(w[0]-F<=t<=w[1]+F for w in whips)
            if (dv>0.06 or ang>12) and not inwhip: issues.append((t,'camera',f'jump: speed change {dv:.2f} m/frame, aim {ang:.1f} deg'))
            if dv>0.35: issues.append((t,'camera',f'teleport: speed change {dv:.2f} m/frame'))
            prev=(p,a,sh['fov'],vel)
        else: prev=(p,a,sh['fov'],None)
        # render once: projections for the 2D checks
        render3d(t); vi=VI[0]
        nd=near_plane(t,vi)
        if nd<NEAR_MIN: issues.append((t,'near',f'knight/boss {nd:.2f} m from the lens (near-plane clipping risk)'))
        fb=face_box(t)
        hud_img=Image.new('RGB',(W,H),(0,0,0)); hud(ImageDraw.Draw(hud_img),t)
        lab,nl=ndimage.label(ndimage.binary_dilation(np.asarray(hud_img).max(2)>0,np.ones((5,9),bool)))
        boxes=[]
        for sl in ndimage.find_objects(lab):
            b=(sl[1].start/W,sl[0].start/H,sl[1].stop/W,sl[0].stop/H); boxes.append(('hud',(b[0]+4/W,b[1]+2/H,b[2]-4/W,b[3]-2/H)))
        wp=WP.at(t)
        if wp is not None: im,xy=wp; boxes.append(('wordpop',(xy[0]/(W*S),xy[1]/(H*S),(xy[0]+im.width)/(W*S),(xy[1]+im.height)/(H*S))))
        qo=q_overlay(t)
        if qo: qb=_bbox(np.asarray(qo[1])>0); boxes.append(('question',qb)); qcheck.append(qb)
        if CTA.offset(t) is not None:
            im_,m_=CTA.card; y_=CTA.offset(t); boxes.append(('like toast',((W*S-im_.size[0])/2/(W*S),y_/(H*S),(W*S+im_.size[0])/2/(W*S),(y_+im_.size[1])/(H*S))))
        for nm,b in boxes:
            if b is None: continue
            bad=_safe_bad(b)
            if bad: issues.append((t,'safe',f'{nm} outside the safe area ({",".join(bad)}) box {tuple(round(float(x),3) for x in b)}'))
            if fb is not None and _hit(b,fb): issues.append((t,'face',f'{nm} over the boss face box {tuple(round(float(x),3) for x in b)}'))
    # rule 2: the question inside the top 18-22 % band (row centres) and nowhere below 25 %
    if qcheck:
        y0=min(b[1] for b in qcheck); y1=max(b[3] for b in qcheck)
        print(f'question box y {y0:.3f}-{y1:.3f} (band 0.18-0.22)')
        if not (0.18<=y0 and y1<=0.22): issues.append((Q_T0,'question',f'question outside the 18-22 % band ({y0:.3f}-{y1:.3f})'))
    win_={}
    for t,k,m in issues:
        key=(k,m.split(' (')[0].split(' box')[0] if k not in ('camera','near') else k); w=win_.setdefault(key,[t,t,0,m,[]]); w[1]=t; w[2]+=1
        if len(w[4])<5 and (not w[4] or t-w[4][-1][0]>0.5): w[4].append((round(t,2),m))
    for (k,_),(a,b,n_,m,ex) in sorted(win_.items(),key=lambda kv: kv[1][0]):
        print(f'{k:8s} {a:6.2f}-{b:6.2f}s  {n_:4d} frames  {m.split(" box")[0]}')
        for e in ex: print('           e.g.',e)
    print('QA issue windows:',len(win_)); return win_
if __name__=='__main__' and os.environ.get('PART')=='qa':
    run_qa(int(os.environ.get('STEP','1'))); sys.exit()
if __name__=='__main__' and os.environ.get('PART')=='audio':
    print(build_audio(os.path.join(OUT,'boss_heal.wav'))); sys.exit()
if __name__=='__main__' and os.environ.get('PART'):
    a,b=map(int,os.environ['PART'].split(':'))
    import subprocess
    p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W*S}x{H*S}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','19','-preset','medium','-pix_fmt','yuv420p',os.path.join(OUT,f'bh2_{a:05d}.mp4')],stdin=subprocess.PIPE)
    vhs=post.VHS(W*S,H*S,S,grade='none',chroma=1,scan_dark=0.96,vignette=0.25,grain=1.5,band_period=1e9)
    for f in range(a,min(b,N)): p.stdin.write(vhs(frame_final(f/FPS),f,f/FPS).tobytes())
    p.stdin.close(); p.wait(); print('part done',a,b); sys.exit()
