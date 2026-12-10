"""WHY DO RPG PLAYERS NEVER USE THEIR BEST POTIONS? (Potion Hoarder, 10 Dec 2026, Enes's Gemini brief) - brief: briefs/potion_hoarder.md.
Dry meta comedy, 30.5-32.0 s, 9:16, 24 fps, 180x320 x6. One take: the camera glides / whips between the beats, the only cut is the loop.
New modular set scenes/obsidian_lava_bridge.py, new props assets/mega_elixir.py + assets/moldy_apple.py.
Reuses (imports): the series knight (quest_egg_assets.knight, hd + body.Performer), the tired Boss Heal boss (boss_heal.bmodel),
the star shield (quest_egg_assets.shield). Rendered with nightkit.ps1.render_textured (hand-drawn material textures, default since 10 Dec).
Voice: tools/tts/ph.py (Enes clone narrator). Every SENTENCE is placed on its own (SENT_T): tight gaps, a few beats where the picture needs air.
Run: TEST=0,3,13.3 python examples/potion_hoarder.py | PART=times | PART=qa [STEP=2] | PART=a:b | PART=audio [MIXREPORT=1]
     python tools/render_parts.py examples/potion_hoarder.py --prefix ph --audio potion_hoarder.wav --out ../renders/potion_hoarder/<name>.mp4"""
import os, sys, math, json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
TTS_DIR=os.environ.get('TTS_DIR',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tts'))
import numpy as np
from PIL import Image, ImageDraw
from nightkit.engine import Renderer, Camera, quad
from nightkit import motion, post, font, look, cta, hd, body
from nightkit.ps1 import render_textured
from nightkit.textures import tag_nearest
from nightkit.audio import Sound, duck_envelope, soft_fire
import scenes.obsidian_lava_bridge as LB
from assets.mega_elixir import mega_elixir, rot as erot
from assets.moldy_apple import moldy_apple
import final_boss as FB
import skip_speech_v2_31s as SS
import boss_heal as BH                       # the tired boss (bmodel = FB.boss + the Boss Heal cape / horn colours)
import quest_egg_assets as QEA
import dragon_taxes as DT

OUT='out'; os.makedirs(OUT,exist_ok=True)
FPS=24; W,H,S=180,320,6; F=1.0/FPS
PI=math.pi; sm=motion.smooth; V=np.array
def seg01(t,a,b): return max(0.0,min(1.0,(t-a)/(b-a))) if b>a else (1.0 if t>=b else 0.0)
def lerp(a,b,u): return a+(b-a)*u
def lerp3(a,b,u): return tuple(a[i]+(b[i]-a[i])*u for i in range(3))
def win(t,a,b,r=0.2): return sm(seg01(t,a,a+r))*(1-sm(seg01(t,b-r,b)))
def nz(v): v=np.asarray(v,float); return v/(np.linalg.norm(v)+1e-9)
def hsh(i,s=0): v=math.sin(i*127.1+s*311.7)*43758.5453; return v-math.floor(v)
WHT=(242,238,226); YEL=(255,210,60); RED=(240,50,40); GRN=(80,230,90); GOLD=(255,206,84); GRAY=(150,150,160)

# ======================= voice: one placement per sentence =======================
VOICE=os.environ.get('VOICE','ph')                 # 'ph' = v2 clone narrator; 'phr' = Enes's own recordings (tools/tts/voice_raw.py)
SCR=json.load(open(os.path.join(TTS_DIR,VOICE,'script.json')))
ORDER=[(k,i) for k in ('1','2','3','4','5','6','7') for i in range(len(SCR['sent'][k]))]
GAP_S=0.08
EXTRA={('4',1):0.42,('5',0):0.55,('6',0):0.32,('7',0):0.12}     # the sweep + apple, the throw + fall, the hug, the push
def _lead(k):
    import soundfile as _sf
    y,sr=_sf.read(os.path.join(TTS_DIR,VOICE,f'{k}.wav')); y=y if y.ndim==1 else y.mean(1); fr=int(0.01*sr); n=len(y)//fr
    db=20*np.log10(np.sqrt((y[:n*fr].reshape(n,fr)**2).mean(1))+1e-9); return float(np.argmax(db>-40))/100
def _place():
    t=round(0.12-_lead('1'),3); out={}; prev=None                # v2: the first syllable lands at >= 0.10 s, after the first beep
    for k,i in ORDER:
        a,b,_=SCR['sent'][k][i]
        if prev is not None:
            pk,pi_=prev; pa,pb,_=SCR['sent'][pk][pi_]
            gap=(a-pb) if pk==k else GAP_S
            t=out[prev]+(pb-pa)+gap+EXTRA.get((k,i),0.0)
        out[(k,i)]=round(t,3); prev=(k,i)
    return out
SENT_T=_place()
def ws(k,i=0): return SENT_T[(k,i)]
def we(k,i=0): a,b,_=SCR['sent'][k][i]; return SENT_T[(k,i)]+(b-a)
def word_t(k,word,n=0):
    m=[w for w in SCR['words'][k] if w[2].lower().strip('.,!?')==word.lower()]
    a=m[n][0]
    for i,(sa,sb,_) in enumerate(SCR['sent'][k]):
        if sa-0.02<=a<sb: return SENT_T[(k,i)]+a-sa
    raise ValueError(word)
END_PAD=0.16
DUR=round(we('7',1)+END_PAD,2); N=int(round(DUR*FPS))
SCRX={'words':{},'dur':{}}
for (k,i),t0 in SENT_T.items():
    a,b,_=SCR['sent'][k][i]; SCRX['words'][f'{k}.{i}']=[[wa-a,wb-a,w] for wa,wb,w in SCR['words'][k] if a-0.02<=wa<b]; SCRX['dur'][f'{k}.{i}']=b-a

# ======================= story timeline (all from the voice) =======================
T_WIDE=(we('1')-0.25,ws('2',0)+0.75)            # hook -> wide (the boss, his back, the sign)
T_CLOSE=(we('2',1)-0.1,ws('3',0)+0.35)          # wide -> close over the knight's shoulder
T_REACH=(word_t('3','literal')-0.1,word_t('3','final')+0.1)     # the hand goes to the pouch
T_OPEN=we('3',1)-0.15                           # the pouch flap opens
T_SPILL=(ws('4',0)-0.02,ws('4',0)+1.25)         # 99 elixirs out of the tiny pouch
T_MED=(ws('4',0)-0.35,ws('4',0)+0.55)           # camera: close -> front medium (the pile)
T_SWEEP=(we('4',0)-0.55,we('4',0)-0.05)          # pushes the glowing pile aside
T_PICK=(T_SWEEP[1]-0.05,T_SWEEP[1]+0.3)         # picks the apple off the floor
T_UP=(T_PICK[1],T_PICK[1]+0.25)                 # up to the mouth
T_BITE=word_t('4','eat')+0.02                   # CRUNCH
T_HP2=T_BITE+0.18                               # +2 HP
T_WIND=(ws('5',0)-0.55,ws('5',0)-0.3)           # throw wind-up
T_REL=ws('5',0)-0.28                            # release
T_HIT=T_REL+0.5                                 # the core bonks the helmet: boss HP 0
T_FALL=(T_HIT+0.32,T_HIT+0.95)                  # the boss topples backwards
T_BURST=T_FALL[1]+0.22                          # dissolves into sparks
T_COMPLETE=(T_BURST+0.05,T_BURST+1.65)          # GAME COMPLETE!
T_BOSSV=(ws('5',0)-0.75,ws('5',0)+0.1)          # camera: front medium -> behind the knight (the throw + the fall)
T_CRED=(T_COMPLETE[1]+0.15,ws('6',1)+0.75)      # credits roll (fade out before the like toast)
T_GATH=(we('5',0)-0.1,we('5',0)+0.75)           # the knight gathers the whole pile into his arms
T_HUGV=(we('5',0)-0.35,ws('5',1)+0.65)          # camera: down to the knight hugging the pile
T_STAMP=(T_CRED[1]+0.12,min(T_CRED[1]+1.85,ws('7',0)+0.1-0.8))   # 99 / 99 UNUSED (v2: after the credits box, in its place; takes the like toast's slot)
CTA_T=None                                      # v2 (Enes, 10 Dec): the like toast is dropped for this episode, its breath goes to the stamp
T_HOLD=(we('6',1)-0.35,we('6',1)+0.15)          # lifts one elixir to his chest
T_PUSH=(ws('7',0)-0.1,DUR)                      # camera: fast push into the one elixir
Q_T0=max(ws('7',0)+0.1,T_STAMP[1]+0.8)          # closing question (>= 0.8 s after the stamp)
SEC=[0.0,T_WIDE[0],T_CLOSE[0],T_MED[0],T_BOSSV[0],T_HUGV[0],T_PUSH[0],DUR]

# ======================= set =======================
KX,KZ=-0.3,5.0                                  # the knight kneels here, facing the boss (+z)
BZ=12.6; BB=(0.0,0.0,BZ)
STATIC=LB.static()
SWORD_ON_FLOOR=hd.sword((KX-0.55,0.035,KZ-0.35),(0.25,0.0,1.0),(0,1.0,0))
for q in SWORD_ON_FLOOR: q['mat']='metal'
SHIELD_ON_FLOOR=QEA.shield((KX-0.95,0.075,KZ+0.4),np.column_stack(((1.0,0,0),(0,0,-1.0),(0,1.0,0)))@hd.Rz(0.5))
tag_nearest(SHIELD_ON_FLOOR,[((171,174,180),'metal'),((53,93,154),'metal'),((215,174,100),'metal')],max_dist=60)

# ======================= the pile of 99 elixirs =======================
LAYERS=[30,25,19,14,8,3]
def _heap():
    out=[]; i=0
    for h,n in enumerate(LAYERS):
        r=0.42*(1-h/6.3); y=0.062+h*0.09
        for j in range(n):
            a=j*2.39996+h*0.7; rr=r*math.sqrt((j+0.5)/n)
            yaw=hsh(i,1)*2*PI; tilt=PI/2 if h<len(LAYERS)-2 else (PI/2-0.6*hsh(i,2))
            out.append((np.array([rr*math.cos(a),y+0.02*hsh(i,3),rr*math.sin(a)]),yaw,tilt,hsh(i,4)*2*PI)); i+=1
    return out
HEAP=_heap()
PILE_C0=np.array([KX+0.2,0.0,KZ+1.12]); SWEEP_D=np.array([0.78,0.0,0.06]); HUG_C=np.array([KX+0.12,0.0,KZ+0.82]); HUG_S=0.78
HOLD_I=len(HEAP)-1                              # the top bottle: the one he lifts in the end
SPILL_T=[T_SPILL[0]+(T_SPILL[1]-T_SPILL[0]-0.3)*(i/(len(HEAP)-1))**0.85 for i in range(len(HEAP))]; FLY=0.3
def pile_frame(t):
    """(centre, scale) of the heap"""
    c=PILE_C0+SWEEP_D*sm(seg01(t,T_SWEEP[0]+0.1,T_SWEEP[1])); s=1.0
    g=sm(seg01(t,*T_GATH)); c=c+(HUG_C-c)*g; s=lerp(1.0,HUG_S,g)
    return c,s
def bottle_pose(i,t,pouch):
    """world (centre, R) of bottle i at time t, or None before it leaves the pouch"""
    p,yaw,tilt,roll=HEAP[i]; t0=SPILL_T[i]
    if t<t0: return None
    c,s=pile_frame(t); land=c+np.array([p[0]*s,p[1],p[2]*s])
    R=erot(yaw,tilt,roll)
    if t<t0+FLY:
        u=(t-t0)/FLY; a=np.asarray(pouch,float); h=0.35+0.3*hsh(i,5)
        pos=a+(land-a)*u+np.array([0,h*math.sin(PI*u),0])
        return pos,erot(yaw+9*u,tilt*u+3*u*(1-u),roll+7*u)
    b=0.035*math.exp(-(t-t0-FLY)*14)*abs(math.sin((t-t0-FLY)*30))
    if T_SWEEP[0]<=t<T_SWEEP[1]+0.25: b+=0.025*hsh(i+int(t*24),6)*win(t,T_SWEEP[0],T_SWEEP[1]+0.25,0.1)   # jostled by the sweep
    if T_GATH[0]<=t<T_GATH[1]+0.2: b+=0.03*hsh(i+int(t*24),7)*win(t,T_GATH[0],T_GATH[1]+0.2,0.1)
    if t>=T_GATH[1]: b+=0.006*max(0.0,math.sin(t*13+i))*(hsh(i,8)>0.7)                                       # rattles in his trembling arms
    return land+np.array([0,b,0]),R
def pile(t,pouch,held_hand=None):
    Q=[]
    for i in range(len(HEAP)):
        if i==HOLD_I and held_hand is not None: continue
        bp=bottle_pose(i,t,pouch)
        if bp is None: continue
        Q+=mega_elixir(bp[0],bp[1],0.85,glow=0.85+0.15*math.sin(t*3+i))
    return Q

# ======================= the knight (series hero, kneeling at 1 HP) =======================
KS=DT.KNIGHT; KK=KS['h']/1.78
G_=lambda **kw: dict(kw)
KNEEL=dict(body.GESTURES['kneel']); KNEEL['face']=('scared',dict(eyesR=0.9,eyesL=0.9)); KNEEL['osc']=[('lean',None,0.012,7.5),('lean',None,0.01,0.3)]
KNEEL_D=dict(KNEEL); KNEEL_D['face']=('determined',dict(press=0.8)); KNEEL_D['osc']=[('lean',None,0.008,8.0)]
KNEEL_SHOCK=dict(KNEEL); KNEEL_SHOCK['face']='shocked'; KNEEL_SHOCK['lean']=0.24
KNEEL_SMUG=dict(KNEEL); KNEEL_SMUG['face']=('smug',dict(smR=0.6,smL=0.6)); KNEEL_SMUG['lean']=0.3
KNEEL_HUG=dict(KNEEL); KNEEL_HUG['face']=('scared',dict(eyesR=1.15,eyesL=1.15,look=(0.0,0.0))); KNEEL_HUG['lean']=0.55; KNEEL_HUG['osc']=[('lean',None,0.01,6.0)]
KNEEL_LOVE=dict(KNEEL_HUG); KNEEL_LOVE['face']=('proud',dict(smR=0.5,smL=0.5,eyesR=0.8,eyesL=0.8)); KNEEL_LOVE['lean']=0.42
KPERF=body.Performer(KS,[(-5.0,KNEEL),(T_REACH[0]-0.2,KNEEL_D,dict(blend=0.3)),(T_SPILL[0]+0.1,KNEEL_SHOCK,dict(blend=0.15)),
                         (T_PICK[0],KNEEL_D,dict(blend=0.2)),(T_BITE+0.25,KNEEL_SMUG,dict(blend=0.3)),(T_WIND[0]-0.1,KNEEL_D,dict(blend=0.2)),
                         (T_GATH[0],KNEEL_HUG,dict(blend=0.4)),(T_HOLD[0],KNEEL_LOVE,dict(blend=0.35)),(DUR+1,KNEEL_LOVE)],seed=4)
def chest_frame(P):
    """chest point + chest world rotation of a pose before hd.human runs (same maths as hd.human)"""
    Rb=hd.Ry(P['yaw']); crouch=P.get('crouch',0.0); pel_l=np.array([0,0.93*KK-crouch,0])+np.asarray(P.get('pel',(0,0,0)),float)
    lean,twist,side=P.get('lean',0.0),P.get('twist',0.0),P.get('side',0.0)
    Rsp=hd.Ry(twist*0.5)@hd.Rx(lean*0.5)@hd.Rz(side*0.5); Rch=hd.Ry(twist)@hd.Rx(lean)@hd.Rz(side)
    pel=np.asarray(P['base'],float)+Rb@pel_l; chest=pel+Rb@Rsp@np.array([0,0.2*KK,0])+Rb@Rch@np.array([0,0.2*KK,0])
    return chest,Rb@Rch,pel,Rb@Rsp
def hand_w(P,key):
    """the Performer's hand target in the world"""
    ch,RW,_,_=chest_frame(P); return ch+RW@np.asarray(P[key+'hc'],float)
def set_hand(P,key,tgt,w,fingers=None):
    if w<=0: return
    a=hand_w(P,key); P[key+'h_w']=tuple(a+(np.asarray(tgt,float)-a)*min(1.0,w))
    if fingers is not None and w>0.5: P[key+'fingers']=fingers
def pouch_pos(P):
    _,_,pel,RP=chest_frame(P); return pel+RP@np.array([0.19,0.0,0.07])
def head_pos(P):
    ch,RW,_,_=chest_frame(P); return ch+RW@np.array([0,0.3*KK,0.02])
APPLE0=np.array([KX-0.02,0.055,KZ+0.95])
def kstate(t):
    """(pose P, extras): extras = apple (where / bite), core flight, held bottle, pouch open"""
    P=KPERF.at(t); P['base']=(KX,0.0,KZ); P['yaw']=0.0; P['cape_t']=t
    X=dict(apple=('floor',APPLE0),bite=0.0,core=None,hold=False,pouch=0.0)
    # ---- the hand to the pouch, the flap opens, 99 elixirs fly out
    if t>=T_REACH[0] and t<T_SWEEP[0]+0.1:
        u=sm(seg01(t,*T_REACH))*(1-sm(seg01(t,T_SPILL[1]-0.1,T_SWEEP[0]+0.1)))
        set_hand(P,'r',pouch_pos(P)+np.array([0.03,0.07,0.06]),u,'relaxed')
    X['pouch']=sm(seg01(t,T_OPEN,T_OPEN+0.15))*(1-sm(seg01(t,T_GATH[0],T_GATH[1])))
    # ---- the sweep: the left forearm pushes the glowing pile aside
    if T_SWEEP[0]-0.3<=t<T_PICK[1]:
        u=seg01(t,*T_SWEEP); a=PILE_C0+np.array([-0.55,0.3,0.0]); b=PILE_C0+np.array([0.25,0.28,-0.05])
        w=sm(seg01(t,T_SWEEP[0]-0.3,T_SWEEP[0]))*(1-sm(seg01(t,T_SWEEP[1],T_PICK[1])))
        set_hand(P,'l',a+(b-a)*sm(u),w,'open'); P['lean']+=0.25*w
    # ---- picks the apple, up to the mouth, CRUNCH, chews, shows it off
    if t>=T_PICK[0] and t<T_WIND[0]:
        u=sm(seg01(t,*T_PICK)); P['lean']+=0.3*u*(1-sm(seg01(t,*T_UP)))
        hp=head_pos(P); mouth=hp+np.array([0.03,-0.07,0.15])
        if t<T_UP[0]: set_hand(P,'r',APPLE0+np.array([0.02,0.05,-0.02]),u,'grip')
        else:
            v=sm(seg01(t,*T_UP)); show=sm(seg01(t,T_BITE+0.6,T_BITE+0.95))
            tgt=lerp3(tuple(APPLE0+np.array([0.02,0.05,-0.02])),tuple(mouth+np.array([0.06,-0.03,0.03])),v)
            tgt=lerp3(tgt,tuple(hp+np.array([0.26,-0.32,0.3])),show)
            set_hand(P,'r',tgt,1.0,'grip')
        if t>=T_PICK[1]-0.05: X['apple']=('hand',None)
        X['bite']=sm(seg01(t,T_BITE,T_BITE+0.06))
        f=dict(P['face']); jaw=0.0
        if T_BITE-0.2<=t<T_BITE: jaw=sm(seg01(t,T_BITE-0.2,T_BITE-0.05))
        elif t>=T_BITE: jaw=0.35*max(0.0,math.sin((t-T_BITE)*2*PI*3.2))*(1-seg01(t,T_BITE+0.3,T_BITE+1.4))
        f['open']=max(f.get('open',0.0),0.9*jaw); f['jaw']=max(f.get('jaw',0.0),0.8*jaw); P['face']=f
    # ---- the throw: wind up over the shoulder, release towards the boss
    if T_WIND[0]<=t<T_GATH[0]:
        ch,RW,_,_=chest_frame(P); back=ch+RW@np.array([0.3,0.42,-0.22]); fwd=ch+RW@np.array([0.32,0.38,0.5]); rest=hand_w(P,'r')
        u=sm(seg01(t,*T_WIND)); v=sm(seg01(t,T_REL-0.06,T_REL+0.08)); r_=sm(seg01(t,T_REL+0.35,T_GATH[0]))
        show=head_pos(P)+np.array([0.26,-0.32,0.3])
        tgt=lerp3(tuple(back),tuple(fwd),v) if t>=T_REL-0.06 else lerp3(tuple(show),tuple(back),u)
        set_hand(P,'r',lerp3(tgt,tuple(rest),r_),1.0,'grip' if t<T_REL else 'open'); P['twist']=P.get('twist',0.0)-0.3*u*(1-v)+0.25*v*(1-r_)
        if t<T_REL: X['apple']=('hand',None); X['bite']=1.0
        else: X['apple']=None; X['core']=(t-T_REL)
    # ---- gathers the whole pile into his arms; nervous glances left / right
    if t>=T_GATH[0]:
        g=sm(seg01(t,*T_GATH)); c,s=pile_frame(t)
        set_hand(P,'r',c+np.array([0.36,0.34,0.08]),g,'open'); set_hand(P,'l',c+np.array([-0.34,0.32,0.1]),g,'open')
        k=g*(1-0.6*sm(seg01(t,T_HOLD[0],T_HOLD[1])))
        ph=(t-T_GATH[1])*1.15; jerk=math.tanh(4*math.sin(ph*2*PI))      # snappy look-left / look-right
        hy,hn,ht=P['head']; P['head']=(hy+0.55*k*jerk,hn-0.15*k,ht+0.05*k*jerk)
        P['face']=dict(P['face']); P['face']['look']=(0.7*k*jerk,0.0)
    # ---- lifts one elixir to his chest (the loop push)
    if t>=T_HOLD[0]:
        u=sm(seg01(t,*T_HOLD)); ch,RW,_,_=chest_frame(P)
        set_hand(P,'r',ch+RW@np.array(HOLD_C),u,'grip'); X['hold']=u>0.5
        hy,hn,ht=P['head']; P['head']=(hy*(1-u)-0.25*u,hn-0.4*u,ht+0.1*u)          # looks down at it, lovingly
    return P,X
HOLD_C=(0.2,-0.1,0.42)                            # where he holds the one elixir (chest frame)
def held_bottle_pos(P):
    ch,RW,_,_=chest_frame(P); return ch+RW@np.array([HOLD_C[0],HOLD_C[1]+0.09,HOLD_C[2]])
def apple_faces(P,X):
    if X['apple'] is None: return []
    if X['apple'][0]=='floor': return moldy_apple(X['apple'][1]+np.array([0,0.025,0]),hd.Ry(2.4)@hd.Rx(0.25),1.4,0.0)
    g=P.get('_rgrip')
    if g is None: return []
    return moldy_apple(np.asarray(g,float)+np.asarray(P['_RW'],float)@np.array([0,0.03,0.07]),P['_RW']@hd.Ry(1.2),1.4,X['bite'])
def core_pos(dt):
    """the apple core in flight (released at T_REL), lands on the boss's helmet at T_HIT"""
    a=np.array([KX+0.45,1.45,KZ+0.35]); b=np.array(BH.SS.bH(bstate(T_HIT),(0.0,3.25,0.25)))
    u=dt/(T_HIT-T_REL)
    return a+(b-a)*u+np.array([0,1.3*math.sin(PI*min(1.0,u)),0])
POUCH=(112,78,54); POUCH_D=(70,50,36); POUCH_IN=(40,26,20)
def pouch_faces(P,open_):
    pel=P['_pel']; RP=P['_RP']; c=np.asarray(pel)+RP@np.array([0.19,-0.02,0.075])
    Q=[dict(q,mat='leather') for q in hd.bx(c,RP,(0.05,0.06,0.04),POUCH)]
    a=-2.2*open_; fl=RP@hd.Rx(a)                                          # the flap hinges at the top back edge
    top=c+RP@np.array([0,0.06,-0.04])
    Q+=[dict(q,mat='leather') for q in hd.bx(top+fl@np.array([0,0.0,0.045]),fl,(0.054,0.008,0.047),POUCH_D)]
    if open_>0.3: Q+=hd.bx(c+RP@np.array([0,0.059,0.0]),RP,(0.042,0.002,0.032),POUCH_IN)
    return Q
def knight_faces(t):
    P,X=kstate(t); Q=QEA.knight(P)
    for q in Q:                                                    # steel reads as skin under the lava light: cool the plate down
        if q.get('mat')=='metal': q['col']=tuple(int(min(255,c*k)) for c,k in zip(q['col'],(0.74,0.88,1.22)))
    Q+=pouch_faces(P,X['pouch']); Q+=apple_faces(P,X)
    if X['hold'] and P.get('_rgrip') is not None:
        Q+=mega_elixir(np.asarray(P['_rgrip'])+P['_RW']@np.array([0,0.09,0.03]),P['_RW']@hd.Rx(-0.15),1.0,glow=1.0)
    return Q,P,X

# ======================= the boss (Boss Heal's tired final boss) =======================
B_RUB=(-0.68,1.9,-0.62)
def bstate(t):
    d=dict(base=BB,yaw=PI,rh=BH.B_WIND_R,lh=B_RUB,tip=BH.B_WIND_TIP,lean=0.02*math.sin(t*1.9),head=0.05*math.sin(t*0.8),walk=0.0,
           eyes=1.0,glow=0.0,flip=0.0,bottle=None,fall=0.0,burst=0.0)
    # the free hand rubs the aching lower back (small circles); the sword arm trembles more and more
    d['lh']=(B_RUB[0]+0.07*math.cos(t*2*PI*1.6),B_RUB[1]+0.06*math.sin(t*2*PI*1.6),B_RUB[2])
    tr=0.006+0.03*seg01(t,ws('3',0),T_SPILL[0])-0.02*seg01(t,T_SPILL[0],T_BITE)
    d['rh']=(BH.B_WIND_R[0]+tr*math.sin(t*23),BH.B_WIND_R[1]+tr*math.sin(t*19+1),BH.B_WIND_R[2])
    d['tip']=(BH.B_WIND_TIP[0]+3*tr*math.sin(t*21),BH.B_WIND_TIP[1],BH.B_WIND_TIP[2])
    d['lean']+=-0.06*max(0.0,math.sin(t*0.9))                                # arches the back now and then (stretch)
    # the spill: he leans in to look at the pile (head down, a little forward); the bite: he sags
    k=win(t,T_SPILL[0],T_WIND[0],0.4); d['head']+=0.0; d['lean']+=0.12*k
    # the hit: head snaps back, a stagger, then he topples backwards and dissolves
    if t>=T_HIT:
        u=seg01(t,T_HIT,T_FALL[0]); d['lean']-=0.25*math.sin(PI*min(1.0,u*1.4)); d['eyes']=1.0-0.8*u
        d['tip']=lerp3(d['tip'],(0.6,4.5,-1.4),sm(u)); d['lh']=lerp3(d['lh'],(-1.0,2.5,0.4),sm(u))
    d['fall']=(seg01(t,*T_FALL))**2
    d['burst']=seg01(t,T_BURST,T_BURST+0.75)
    return d
BOSS_REFS=[(FB.DARK,'metal'),(FB.DARK2,'metal'),(FB.DARK3,'metal'),(BH.HELM,'metal'),(FB.BSWORD,'metal'),(FB.TRIM,'cloth'),
           (SS.CAPE_B,'cloth'),(SS.CAPE_BD,'cloth'),((128,112,92),'bone'),((100,88,74),'bone')]
def boss_faces(t):
    d=bstate(t)
    if d['burst']>=1.0: return []
    st={k:v for k,v in d.items() if k not in ('fall','burst')}
    Q=BH.bmodel(**st); tag_nearest(Q,BOSS_REFS,max_dist=40,force=True)
    if d['fall']>0:
        th=d['fall']*PI/2*0.97; c,s=math.cos(th),math.sin(th); zp=BZ+0.35
        def f(p):
            dy,dz=p[1],p[2]-zp; return (p[0],max(0.02,dy*c-dz*s+0.25*d['fall']),zp+dz*c+dy*s)
        Q=FB.xform(Q,lambda p: f(p))
    if d['burst']>0:                                                          # faces turn into rising pixel sparks
        out=[]
        for i,q in enumerate(Q):
            td=hsh(i,9)*0.55
            if d['burst']*0.75<td: out.append(q); continue
            u=min(1.0,(d['burst']*0.75-td)/0.5)
            if u>=1.0 or i%3: continue
            c=np.asarray(q['c'])+np.array([0.6*(hsh(i,1)-0.5),1.8*u,0.6*(hsh(i,2)-0.5)])*u*2; s=0.07*(1-u)
            col=(255,int(lerp(230,90,u)),int(lerp(140,30,u)))
            out.append(dict(quad([tuple(c+np.array([-s,0,0])),tuple(c+np.array([0,s,0])),tuple(c+np.array([s,0,0])),tuple(c+np.array([0,-s,0]))],col,True),wind=None))
        Q=out
    return Q
def burst_sparks(t):
    """the big pixel burst + flash at T_BURST"""
    u=seg01(t,T_BURST,T_BURST+0.9)
    if u<=0 or u>=1: return []
    Q=[]
    for i in range(36):
        a=hsh(i,3)*2*PI; e=hsh(i,4)*1.2+0.2; sp=3.0+3*hsh(i,5)
        c=np.array([0.0,1.0,BZ+1.8])+np.array([math.cos(a)*math.cos(e),math.sin(e),math.sin(a)*math.cos(e)])*sp*u+np.array([0,-2.0*u*u,0])
        s=0.12*(1-u); col=(255,int(lerp(240,120,u)),int(lerp(160,40,u)))
        Q.append(dict(quad([tuple(c+np.array([-s,0,0])),tuple(c+np.array([0,s,0])),tuple(c+np.array([s,0,0])),tuple(c+np.array([0,-s,0]))],col,True),wind=None))
    return Q

# ======================= camera: one take =======================
def shot(cam,tgt,fov): return dict(cam=tuple(cam),tgt=tuple(tgt),fov=fov)
HOOK0=shot((1.6,1.15,7.35),(KX,0.78,KZ+0.2),56)                    # frame 0: low over the lava, gliding in
HOOK=shot((0.95,0.98,6.5),(KX+0.05,0.8,KZ+0.15),54)              # the kneeling knight, front-right
WIDE=shot((1.1,2.2,1.2),(0.75,2.3,BZ-1.0),58)                    # v2: the whole sign inside the frame (0.63-0.89 of the width)                  # behind-left: knight foreground left, boss far, sign right
CLOSE=shot((0.8,1.0,3.7),(KX+0.35,1.55,KZ+2.6),58)             # low over the right shoulder: pouch + the boss looming
MED=shot((1.6,1.45,7.35),(KX+0.3,0.42,KZ+0.75),56)                # front-right medium: the spill, the sweep
MED2=shot((-0.5,1.25,6.95),(KX+0.28,0.82,KZ+0.55),56)              # closer: the apple bite
BOSSV=shot((0.75,2.3,3.3),(0.0,1.9,BZ+0.4),42)                  # behind the knight: the throw, the fall
HUG=shot((0.6,1.6,6.8),(KX-0.3,0.66,KZ+0.55),56)               # from above in front: the hug, the empty bridge behind
def _hold(sh,t,t0,rate=0.012,drift=0.05):
    """slow push-in + a little lateral drift while holding a shot (the camera never stops)"""
    c=np.asarray(sh['cam'],float); g=np.asarray(sh['tgt'],float); k=1-rate*max(0.0,t-t0)
    side=nz(np.cross(g-c,[0,1.0,0])); c=g+(c-g)*k+side*drift*math.sin(0.6*(t-t0))
    return dict(cam=tuple(c),tgt=sh['tgt'],fov=sh['fov'])
def _glide(t,t0,t1,A,B,arc=0.0):
    u=motion.glide(seg01(t,t0,t1)); c=np.array(lerp3(A['cam'],B['cam'],u))+np.array([0,arc*math.sin(PI*u),0])
    return dict(cam=tuple(c),tgt=lerp3(A['tgt'],B['tgt'],u),fov=lerp(A['fov'],B['fov'],u))
def _orbit_k(t,t0,t1,A,B,c0=(KX,KZ),tpow=1.0,dip=0.0):
    """glide on a circle round the knight (angle, radius, height, target eased together)"""
    pa,pb=A['cam'],B['cam']; aa=math.atan2(pa[0]-c0[0],pa[2]-c0[1]); ab=math.atan2(pb[0]-c0[0],pb[2]-c0[1])
    if ab-aa>PI: ab-=2*PI
    if aa-ab>PI: ab+=2*PI
    ra,rb=math.hypot(pa[0]-c0[0],pa[2]-c0[1]),math.hypot(pb[0]-c0[0],pb[2]-c0[1]); u=motion.glide(seg01(t,t0,t1)); a=lerp(aa,ab,u); r=lerp(ra,rb,u)
    return dict(cam=(c0[0]+r*math.sin(a),lerp(pa[1],pb[1],u)+0.6*math.sin(PI*u),c0[1]+r*math.cos(a)),tgt=tuple(np.array(lerp3(A['tgt'],B['tgt'],u**tpow))-np.array([0,dip*math.sin(PI*u),0])),fov=lerp(A['fov'],B['fov'],u))
T_HOOK_IN=(0.0,2.1)
CAM_OVR=os.environ.get('CAM_OVR')                    # debug: "cx,cy,cz,tx,ty,tz,fov"
def cam_shot(t):
    if CAM_OVR:
        v=[float(x) for x in CAM_OVR.split(',')]; return shot(v[0:3],v[3:6],v[6])
    if t<T_HOOK_IN[1]:
        u=t/T_HOOK_IN[1]; v=1-(1-u)**2.2                                # already moving fast at frame 0, eases into the knight
        return dict(cam=lerp3(HOOK0['cam'],HOOK['cam'],v),tgt=lerp3(HOOK0['tgt'],HOOK['tgt'],v),fov=lerp(HOOK0['fov'],HOOK['fov'],v))
    hk=lambda tt: _hold(HOOK,tt,T_HOOK_IN[1],0.02,0.03)
    if t<T_WIDE[0]: return hk(t)
    wd=lambda tt: _hold(WIDE,tt,T_WIDE[1],0.005,0.04)
    if t<T_WIDE[1]: return _orbit_k(t,*T_WIDE,hk(T_WIDE[0]),WIDE)
    if t<T_CLOSE[0]: return wd(t)
    cl=lambda tt: _hold(CLOSE,tt,T_CLOSE[1],0.018,0.02)
    if t<T_CLOSE[1]: return _glide(t,*T_CLOSE,wd(T_CLOSE[0]),CLOSE,0.3)
    if t<T_MED[0]: return cl(t)
    md=lambda tt: _hold(MED,tt,T_MED[1],0.012,0.03)
    if t<T_MED[1]: return _orbit_k(t,*T_MED,cl(T_MED[0]),MED)
    md2=lambda tt: _hold(MED2,tt,T_UP[1],0.015,0.02)
    if T_PICK[0]-0.15<=t<T_UP[1]: return _orbit_k(t,T_PICK[0]-0.15,T_UP[1],md(T_PICK[0]-0.15),MED2)
    if T_UP[1]<=t<T_BOSSV[0]: return md2(t)
    if t<T_BOSSV[0]: return md(t)
    bv=lambda tt: _hold(BOSSV,tt,T_BOSSV[1],0.006,0.04)
    if t<T_BOSSV[1]: return _orbit_k(t,*T_BOSSV,md2(T_BOSSV[0]),BOSSV,tpow=0.18,dip=-1.1)     # v3: the aim reaches the boss early (his helmet never rises into the boss bar)
    if t<T_HUGV[0]: return bv(t)
    hg=lambda tt: _hold(HUG,tt,T_HUGV[1],0.01,0.05)
    if t<T_HUGV[1]: return _orbit_k(t,*T_HUGV,bv(T_HUGV[0]),HUG)
    if t<T_PUSH[0]: return hg(t)
    # the push: dolly towards the one elixir + zoom (the lens stays >= 0.8 m from the knight)
    # the push: orbit round to over his right shoulder while closing in + zooming on the one elixir (the lens stays > 1 m from him)
    P,X=kstate(min(t,DUR-0.01)); bt=held_bottle_pos(P)
    a=hg(T_PUSH[0]); u=seg01(t,T_PUSH[0],DUR); v=motion.glide(min(1.0,u*1.25)); z=motion.ease_in(u)
    c0=(KX,KZ+0.2); pa=a['cam']; aa=math.atan2(pa[0]-c0[0],pa[2]-c0[1]); ab=math.radians(98.0)
    ra=math.hypot(pa[0]-c0[0],pa[2]-c0[1]); rb=1.5; ang=lerp(aa,ab,v); r=lerp(ra,rb,v)
    cam=(c0[0]+r*math.sin(ang),lerp(pa[1],1.85,v),c0[1]+r*math.cos(ang))
    return dict(cam=cam,tgt=lerp3(a['tgt'],tuple(bt),min(1.0,v*1.3)),fov=lerp(a['fov'],24,z))
def shake_px(t):
    k=motion.kick(t,T_HIT,1.6,6,FPS) or motion.kick(t,T_FALL[1],3.0,8,FPS) or motion.kick(t,T_BURST,2.4,7,FPS) or motion.kick(t,T_SPILL[0]+0.15,1.2,5,FPS)
    return (0.0,k)

# ======================= render =======================
RND=Renderer(W,H,fog=LB.FOG)
VI=[None]; ZB=[None]
def lights(t):
    L=LB.lights(t)
    sh=cam_shot(t); L.append(((sh['cam'][0],sh['cam'][1]+1.5,sh['cam'][2]),(150,172,255),1.1))    # cool key from the lens side: blue cape reads blue
    L.append(((KX+0.6,1.2,KZ+1.0),(255,120,60),0.55*seg01(t,T_SPILL[0],T_SPILL[1])))                  # the pile glows
    if T_BURST<=t<T_BURST+0.8: L.append(((0,2.0,BZ),(255,230,180),4.0*(1-seg01(t,T_BURST,T_BURST+0.8))))
    return L
def render3d(t):
    sh=cam_shot(t); cam=Camera.look(sh['cam'],sh['tgt'])
    KQ,P,X=knight_faces(t)
    pouch=pouch_pos(P)+np.array([0,0.07,0.02])
    layers=[STATIC,LB.lava(t),LB.embers(t),LB.braziers(t),SWORD_ON_FLOOR,SHIELD_ON_FLOOR,boss_faces(t),burst_sparks(t),KQ,
            pile(t,pouch,P.get('_rgrip') if X['hold'] else None)]
    if X['core'] is not None and X['core']<T_HIT-T_REL:
        layers.append(moldy_apple(core_pos(X['core']),hd.Rx(X['core']*14)@hd.Rz(X['core']*9),1.8,1.0))
    img,vi,zb=render_textured(RND,cam,layers,lights(t),fov=sh['fov'],fog_start=12,fog_end=40,ambient=0.24,shake=shake_px(t),return_z=True)
    VI[0]=vi; ZB[0]=zb
    return post.ps1(img),vi,P

# ======================= 2D: HUD (low-res), big pixel texts (2x canvas), the sign warp =======================
def otext(d,s,x,y,col,sc=1):
    o=max(1,sc//2)
    for ox,oy in ((-1,0),(1,0),(0,-1),(0,1),(-1,-1),(1,1),(-1,1),(1,-1)): font.text(d,s,x+ox*o,y+oy*o,(0,0,0),sc,None)
    font.text(d,s,x,y,col,sc,None)
def proj(p):
    if VI[0] is None: return None
    q=RND.project(p,VI[0]); return None if q is None else (q[0],q[1])
def bar(d,x,y,w,h,frac,col,back=(50,40,46)):
    d.rectangle([x-1,y-1,x+w,y+h],fill=(0,0,0)); d.rectangle([x,y,x+w-1,y+h-1],fill=back)
    if frac>0: d.rectangle([x,y,x+max(1,int(w*frac))-1,y+h-1],fill=col)
def hero_hp(t): return 3 if t>=T_HP2 else 1
BOSS_HP0=0.04
def boss_hp(t): return BOSS_HP0*(1-sm(seg01(t,T_HIT,T_HIT+0.25)))
HP_Y=int(H*0.215)
def hud(d,t):
    # boss bar (top): from the wide shot until he is gone
    if T_WIDE[0]+0.3<=t<T_BURST-0.05:
        a=sm(seg01(t,T_WIDE[0]+0.3,T_WIDE[0]+0.5))
        y=int(lerp(H*0.042,H*0.05,a)); otext(d,'LITERAL FINAL BOSS',10,y,WHT)
        f=boss_hp(t); col=(230,40,40) if (int(t*6)%2 or f<=0) else (255,120,100)
        bar(d,10,y+10,W-20,6,f,col); otext(d,'PHASE 3/3',W-10-font.width('PHASE 3/3'),y+19,(255,150,120))
    # hero HP (left, under the title zone; never on a face): red blinking, faster in the close-up
    if t<Q_T0:
        hp=hero_hp(t); rate=8 if (ws('3',0)<=t<T_HP2) else 4
        blink=int(t*rate)%2==0; col=RED if blink else (120,30,30)
        if T_HP2<=t<T_HP2+0.4 and int(t*12)%2==0: col=GRN
        s=f'HP {hp}/100'; otext(d,s,10,HP_Y,col); bar(d,10,HP_Y+10,54,4,hp/100,RED if blink else (150,40,40))
    # +2 HP (small, green) beside the knight's head, after the MEGA ELIXIR card is gone
    if T_HP2<=t<T_HP2+0.85:
        P,_=kstate(T_HP2); p=proj(tuple(head_pos(P)+np.array([0.0,0.32,0.0])))
        if p:
            u=(t-T_HP2)/0.85; s='+2 HP'; w=font.width(s,1); x=int(min(W*0.86-w,max(W*0.06,p[0]+18))); otext(d,s,x,int(p[1]-6-10*u),GRN)
    credits(d,t)
    # the core: a dotted arc behind it while it flies, BONK + -1 on the helmet
    if T_REL<=t<T_HIT:
        for k in range(1,7):
            tt=t-k*0.035
            if tt<T_REL: break
            p=proj(tuple(core_pos(tt-T_REL)))
            if p and W*0.06<p[0]<W*0.84: d.rectangle([int(p[0])-1,int(p[1])-1,int(p[0]),int(p[1])],fill=(255,240,200) if k<3 else (200,180,150))
    if T_HIT<=t<T_HIT+0.36:
        p=proj(tuple(np.array(BH.SS.bH(bstate(T_HIT),(0.0,3.25,0.25)))))
        if p:
            u=(t-T_HIT)/0.36; s='BONK!'; w=font.width(s,1); x=int(min(W*0.86-w,max(W*0.06,p[0]+10))); y=int(p[1]-14-8*u)
            otext(d,s,x,y,YEL); otext(d,'-1',x+8,y+9,WHT)
CRED=[('CREDITS',GOLD),('',None),('HERO',GRAY),('YOU',WHT),('',None),('FINAL BOSS',GRAY),('HIS LOWER BACK',WHT),('',None),
      ('POTIONS USED',GRAY),('0',WHT),('',None),('MVP',GRAY),('MOLDY APPLE',WHT),('',None),('PHASE 4',GRAY),('???',WHT)]
CR_X0=int(W*0.46); CR_X1=int(W*0.94); CR_Y0=int(H*0.085); CR_Y1=int(H*0.415)
def credits(d,t):
    if not (T_CRED[0]<=t<T_CRED[1]): return
    a=win(t,*T_CRED,0.3)
    # semi-transparent dark strip (drawn as a dither: every other pixel)
    for y in range(CR_Y0,CR_Y1):
        for x in range(CR_X0+(y%2),CR_X1,2): d.point((x,y),fill=(10,6,8))
    off=(t-T_CRED[0])*15.0
    for k,(s,col) in enumerate(CRED):
        if not s: continue
        y=int(CR_Y1-4-off+k*9)
        if CR_Y0<=y<=CR_Y1-8:
            x=CR_X0+((CR_X1-CR_X0)-font.width(s))//2
            c=col if a>0.6 else tuple(int(v*a) for v in col)
            font.text(d,s,x,y,c,1,None)
# ---- big pixel texts on a 2x canvas (1.5x the low-res pixel size), composited at full res
C2=2
def big_layer(t):
    im=Image.new('RGBA',(W*C2,H*C2),(0,0,0,0)); d=ImageDraw.Draw(im); used=False
    def ot(s,x,y,col,sc):
        for ox,oy in ((-1,0),(1,0),(0,-1),(0,1),(-1,-1),(1,1),(-1,1),(1,-1),(0,2),(1,2),(-1,2)): font.text(d,s,x+ox*max(1,sc//2),y+oy*max(1,sc//2),(0,0,0,255),sc,None)
        font.text(d,s,x,y,col+(255,),sc,None)
    def ct(s,y,col,sc): ot(s,(W*C2-font.width(s,sc))//2,y,col,sc)
    # the title question (0-3 s), top safe area
    if t<we('1')+0.05:
        for k,s in enumerate(('WHY DO RPG PLAYERS','NEVER USE THEIR','BEST POTIONS?')): ct(s,int(H*C2*0.062)+k*25,YEL if k==2 else WHT,3)
        used=True
    # MEGA ELIXIR x99 card (top-right, far from the face)
    if T_SPILL[0]+0.15<=t<T_SPILL[0]+2.05:                       # v2: pops in place 0.1 s later (the slide-in frame touched the boss's helmet mid-orbit)
        x1=int(W*C2*0.93); s1='MEGA ELIXIR'; s2='X99'
        w=max(font.width(s1,2),font.width(s2,3))+16; x0=x1-w; y0=int(H*C2*0.155)
        d.rectangle([x0,y0,x0+w,y0+52],fill=(20,8,6,235),outline=(255,170,60,255),width=2)
        ot(s1,x0+8,y0+7,(255,196,70),2); ot(s2,x0+8,y0+25,(255,120,50),3); used=True
    # GAME COMPLETE!
    if T_COMPLETE[0]<=t<T_COMPLETE[1]:
        u=t-T_COMPLETE[0]; pop=1 if u>0.12 else 0; col=GOLD if int(t*10)%2 else (255,246,200)
        ct('GAME',int(H*C2*0.105)-6*pop,col,4); ct('COMPLETE!',int(H*C2*0.105)+34-6*pop,col,4); used=True
    # 99 / 99 UNUSED stamp
    if T_STAMP[0]<=t<T_STAMP[1]:
        # v2: top right, where the credits box was (away from the face, the heap and the subtitles), dark see-through plate, two rows
        u=t-T_STAMP[0]; sc=3; r1,r2='99 / 99','UNUSED'; w=max(font.width(r1,sc),font.width(r2,sc)); cx=int(W*C2*0.70); y=int(H*C2*0.135)-(6 if u<0.08 else 0)
        x0,x1=cx-w//2-14,cx+w//2+14; y0,y1=y-12,y+2*7*sc+10+12
        d.rectangle([x0,y0,x1,y1],fill=(12,4,4,200)); d.rectangle([x0,y0,x1,y1],outline=(0,0,0,255),width=6); d.rectangle([x0+2,y0+2,x1-2,y1-2],outline=(240,50,40,255),width=3)
        ot(r1,cx-font.width(r1,sc)//2,y,(255,70,50),sc); ot(r2,cx-font.width(r2,sc)//2,y+7*sc+10,(255,240,230),sc); used=True
    return im if used else None
# ---- the sign: pixel text warped onto the rusty plate (the 3D plate is in the set; the text is too small for 180x320)
def _sign_tex():
    im=Image.new('RGBA',(150,90),(0,0,0,0)); d=ImageDraw.Draw(im)
    rows=[('FINAL BOSS',(255,190,140),2,10),('NOTHING',(244,230,196),2,38),('AFTER THIS',(244,230,196),2,60)]
    for s,col,sc,y in rows:
        x=(150-font.width(s,sc))//2
        for ox,oy in ((1,1),(1,0),(0,1)): font.text(d,s,x+ox,y+oy,(40,18,10,255),sc,None)
        font.text(d,s,x,y,col+(255,),sc,None)
    d.rectangle([14,30,136,31],fill=(60,26,14,255))
    return im
SIGN_TEX=_sign_tex()
def _persp_coeffs(dst,src):
    A=[]; B=[]
    for (x,y),(u,v) in zip(dst,src):
        A.append([x,y,1,0,0,0,-u*x,-u*y]); B.append(u); A.append([0,0,0,x,y,1,-v*x,-v*y]); B.append(v)
    return np.linalg.solve(np.array(A,float),np.array(B,float))
def sign_overlay(arr,lowimg):
    vi=VI[0]; cs=LB.sign_corners(0.05); pr=[RND.project(tuple(c),vi) for c in cs]
    if any(p is None for p in pr): return arr
    xs=[p[0] for p in pr]; ys=[p[1] for p in pr]
    if max(xs)<0 or min(xs)>W or max(ys)<0 or min(ys)>H or (max(xs)-min(xs))<10: return arr
    dst=[(p[0]*S,p[1]*S) for p in pr]; tw,th=SIGN_TEX.size; src=[(0,0),(tw,0),(tw,th),(0,th)]
    x0=int(max(0,min(p[0] for p in dst))); x1=int(min(W*S,max(p[0] for p in dst)+1)); y0=int(max(0,min(p[1] for p in dst))); y1=int(min(H*S,max(p[1] for p in dst)+1))
    if x1-x0<4 or y1-y0<4: return arr
    co=_persp_coeffs([(x-x0,y-y0) for x,y in dst],src)
    wim=np.asarray(SIGN_TEX.transform((x1-x0,y1-y0),Image.PERSPECTIVE,tuple(co),Image.NEAREST)).astype(np.float32)
    # occlusion: only where the low-res z-buffer still shows the plate
    zb=ZB[0]; iz=max(1.0/p[2] for p in pr)*1.06
    m=(zb<=iz).astype(np.float32); m=np.kron(m,np.ones((S,S),np.float32))[y0:y1,x0:x1]
    # light: the plate's brightness in the rendered frame tints the text
    lo=np.asarray(lowimg).astype(np.float32); xa,xb=int(max(0,min(xs))),int(min(W,max(xs)+1)); ya,yb=int(max(0,min(ys))),int(min(H,max(ys)+1))
    k=float(np.clip(lo[ya:yb,xa:xb].mean()/90.0,0.8,1.25)) if xb>xa and yb>ya else 1.0
    al=wim[...,3:4]/255.0*m[...,None]
    arr[y0:y1,x0:x1]=arr[y0:y1,x0:x1]*(1-al)+np.clip(wim[...,:3]*k,0,255)*al
    return arr

# ======================= subtitles (word-pop), the closing question, the like toast =======================
LINES=[(f'{k}.{i}',SENT_T[(k,i)]) for k,i in ORDER]
WP=look.WordPop(SCRX,LINES,W,H,S,hil=('WHY','RPG','BEST','POTIONS','SACRED','GOOD','ONE','FINAL','NINETY-NINE','MOLDY','APPLE','DIES','CREDITS',
                'FOUR','TERRIFIED','SAVE','ASK'),sub_y=0.62,size=78)
Q_TXT=('What item did you hoard forever?',); Q_PX=50; Q_Y=(0.20,)
def _qfont():
    from PIL import ImageFont
    for p in (r'C:\Windows\Fonts\ARLRDBD.TTF',r'C:\Windows\Fonts\arialbd.ttf','arialbd.ttf'):
        try: return ImageFont.truetype(p,Q_PX)
        except OSError: pass
QF=_qfont()
Q_PARTS=(('WHAT ITEM DID YOU ',(255,255,255)),('HOARD FOREVER?',(255,210,60)))   # v2: the opening title's pixel font, thick black outline
Q_SC=5; Q_O=6
def _qimg():
    tx=''.join(s for s,_ in Q_PARTS); w=font.width(tx,Q_SC); x0=(W*S-w)//2; y0=int(H*S*Q_Y[0]-7*Q_SC/2)
    ov=Image.new('RGB',(W*S,H*S),(0,0,0)); m=Image.new('L',(W*S,H*S),0); do=ImageDraw.Draw(ov); dm=ImageDraw.Draw(m)
    for ox in range(-Q_O,Q_O+1,2):
        for oy in range(-Q_O,Q_O+3,2):
            dm.rectangle([0,0,0,0],fill=0); font.text(dm,tx,x0+ox,y0+oy,255,Q_SC,None)
    x=x0
    for s_,col in Q_PARTS: font.text(do,s_,x,y0,col,Q_SC,None); x+=len(s_)*6*Q_SC
    return ov,np.asarray(m).astype(np.float32)
Q_IMG=_qimg()
def q_overlay(t):
    if t<Q_T0: return None
    a=min(1.0,(t-Q_T0)/0.12); return Q_IMG[0],Image.fromarray((Q_IMG[1]*a).astype(np.uint8))
CTA=None
def glow_overlay(arr,t):
    """the push ends in the elixir's glow (matches the warm lava of frame 0 on the loop)"""
    u=seg01(t,DUR-0.75,DUR)
    if u<=0: return arr
    P,X=kstate(t); p=proj(tuple(held_bottle_pos(P)))
    cx,cy=(p[0]*S,p[1]*S) if p else (W*S/2,H*S/2)
    yy,xx=np.mgrid[0:H*S:4,0:W*S:4]; r=np.sqrt((xx-cx)**2+(yy-cy)**2)/(H*S)
    g=np.clip(1.2*u**1.5-r*(1.4-u),0,1)[...,None]; g=np.kron(g[...,0],np.ones((4,4)))[:H*S,:W*S,None]
    return arr*(1-g*0.85)+np.array([255,140,50],np.float32)*g*0.85
def hp_vignette(arr,t):
    """low-HP warning: the screen edges pulse red with the beeps (1 HP: fast, 3 HP: slow and weaker)"""
    if t>=Q_T0: return arr
    rate,amp=(2.0,0.42) if t<T_HP2 else (1.2,0.22)
    if ws('3',0)<=t<T_HP2: rate=3.3
    k=amp*max(0.0,math.sin(t*2*PI*rate))**2
    if k<0.01: return arr
    g=VIG*k; return arr*(1-g)+np.array([200,20,20],np.float32)*g
def _vig():
    yy,xx=np.mgrid[0:H*S,0:W*S]; dx=np.minimum(xx,W*S-1-xx)/(W*S*0.5); dy=np.minimum(yy,H*S-1-yy)/(H*S*0.5)
    e=np.minimum(dx*1.0,dy*1.6); return (np.clip(1-e/0.32,0,1)**2)[...,None].astype(np.float32)
VIG=_vig()
def frame_low(t):
    img,vi,P=render3d(t); low=img.copy(); d=ImageDraw.Draw(img); hud(d,t); return img,low
def frame_final(t):
    img,low=frame_low(t); arr=post.upscale(img,S).astype(np.float32)
    arr=sign_overlay(arr,low)
    arr=hp_vignette(arr,t)
    bl=big_layer(t)
    if bl is not None:
        b=np.asarray(bl.resize((W*S,H*S),Image.NEAREST)).astype(np.float32); al=b[...,3:4]/255.0; arr=arr*(1-al)+b[...,:3]*al
    arr=WP.apply(arr,t)
    qo=q_overlay(t)
    if qo: al=np.asarray(qo[1]).astype(np.float32)[...,None]/255.0; arr=arr*(1-al)+np.asarray(qo[0]).astype(np.float32)*al
    if CTA is not None: arr=CTA.apply(arr,t)
    arr=glow_overlay(arr,t)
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
    print('DUR',DUR,'N',N,'beats',[round(x,2) for x in SEC])
    print('spill',[round(x,2) for x in T_SPILL],'bite',round(T_BITE,2),'hit',round(T_HIT,2),'burst',round(T_BURST,2),'stamp',[round(x,2) for x in T_STAMP],'q',round(Q_T0,2)); sys.exit()

# ======================= QA manifest (tools/qa/scene_qa.py) =======================
def _geom(t,name,st,V):
    out=[]
    if V[:,1].min()<-0.06: out.append(('floor',f'{name} under the floor'))
    return out
def _kn(t): return kstate(t)[0]
QA=dict(fps=FPS,dur=DUR,W=W,frame=frame,
    chars={'knight':(_kn,lambda **st: QEA.knight(dict(st)),'none','none'),'boss':(bstate,lambda **st: boss_faces_from(st),'none','none')},
    geom=_geom,camera=lambda t: cam_shot(t)['cam'],min_cam_dist=0.4,camera_ok=lambda p: -6<p[0]<6 and -2<p[2]<17 and -1<p[1]<6,
    allow_jump=[],allow_teleport=[],weapon_events=[],
    scenes=[dict(id=f's{i+1}',t0=SEC[i],t1=SEC[i+1],action=a) for i,a in enumerate((
        'hook: glide in on the kneeling knight at 1 HP, title question, red low-HP pulse (HOOK)',
        'setup: wide, the boss holds the sword up and rubs his back, LITERAL FINAL BOSS bar, the sign (WIDE)',
        'tension: over the shoulder, HP blinks faster, the hand goes to the pouch (CLOSE)',
        'midpoint: 99 MEGA ELIXIRs spill into a heap, he pushes them aside, eats the moldy floor apple, +2 HP (MED -> MED2)',
        'twist: he throws the core, BONK, the boss topples and bursts, GAME COMPLETE, credits (BOSSV)',
        'payoff: alone on the bridge he hugs all 99, nervous glances, credits, then 99 / 99 UNUSED top right (HUG)',
        'loop: push into the one elixir in his hand, the closing question, glow -> frame 0 (PUSH)'))],
    texts=lambda: [('hud','LITERAL FINAL BOSS',1),('hud','PHASE 3/3',1),('hud','HP 1/100',1),('hud','HP 3/100',1),('hud','+2 HP',1),
                   ('hud','BONK!',1),('hud','CREDITS',1),('hud','HIS LOWER BACK',1)])
def boss_faces_from(st):
    return BH.bmodel(**{k:v for k,v in st.items() if k not in ('fall','burst')})

# ======================= AUDIO =======================
def build_audio(path):
    import soundfile as _sf
    s=Sound(DUR,loop=False,seed=13); sr=s.sr; n=s.n; t=s.t; BED=np.zeros(n); FX=np.zeros(n); MUS=np.zeros(n)
    rng=np.random.default_rng(5)
    def put(buf,x,t0,v=1.0):
        i=int(round(t0*sr))
        if i>=n: return
        if i<0: x=x[-i:]; i=0
        j=min(n,i+len(x)); buf[i:j]+=(x*v)[:j-i]
    def bp(x,lo,hi):
        """cheap band-pass for short sounds (FFT on the sound itself)"""
        X=np.fft.rfft(x); fr=np.fft.rfftfreq(len(x),1/sr); X[(fr<lo)|(fr>hi)]=0; return np.fft.irfft(X,len(x))
    def nb(t0,d,lo,hi,v,seed,shape=2,buf=None):
        tt=s.T(d); put(FX if buf is None else buf,bp(s.noise(d,seed),lo,hi)*np.sin(np.pi*tt/d)**shape,t0,v)
    def tone(t0,m,d,v,wave='sq',duty=0.5,dec=3.0,att=0.005,buf=None,glide=0.0):
        f=440*2**((m-69)/12); tt=s.T(d); fr=f*(1+glide*tt/d); ph=np.cumsum(fr)/sr%1
        x=np.where(ph<duty,1.0,-1.0) if wave=='sq' else (4*np.abs(ph-0.5)-1 if wave=='tri' else (2*ph-1 if wave=='saw' else np.sin(2*np.pi*ph)))
        put(FX if buf is None else buf,x*np.minimum(1,tt/att)*np.exp(-tt*dec),t0,v)
    def thud(t0,f=55,v=0.3,d=0.6):
        tt=s.T(d); put(FX,np.sin(2*np.pi*f*tt*(1-0.3*tt/d))*np.exp(-tt*8)+bp(s.noise(d,int(t0*13)),60,700)*np.exp(-tt*12)*0.6,t0,v)
    def clank(t0,v=0.15,seed=0):
        tt=s.T(0.5); put(FX,sum(np.sin(2*np.pi*f*tt)*np.exp(-tt*k) for f,k in ((310,6),(820,9),(1490,14)))*0.4+bp(s.noise(0.5,seed),1200,6000)*np.exp(-tt*30),t0,v)
    def whoosh(t0,d=0.35,v=0.08,seed=0,lo=300,hi=3000): nb(t0,d,lo,hi,v,seed,shape=3)
    def clink(t0,v=0.05,seed=0,f=2630):
        tt=s.T(0.25); put(FX,(np.sin(2*np.pi*f*tt)+0.6*np.sin(2*np.pi*f*1.49*tt))*np.exp(-tt*28)+0.3*bp(s.noise(0.25,seed),3000,9000)*np.exp(-tt*60),t0,v)
    def crunch(t0,v=0.35,seed=0,k=9):
        r_=np.random.default_rng(seed)
        for j in range(k):
            d=0.018; tt=s.T(d); put(FX,bp(s.noise(d,seed*11+j),1200,8000)*np.exp(-tt*240),t0+j*r_.uniform(0.006,0.018),v*r_.uniform(0.6,1.0))
        tt=s.T(0.12); put(FX,bp(s.noise(0.12,seed+5),300,2500)*np.exp(-tt*30),t0,v*0.6)
    # ---- bed: lava rumble + slow bubbling (blorps), never silent
    BED+=s.filt(s.rng.normal(0,1,n),lo=25,hi=160)*0.13
    BED+=soft_fire(s,level=0.006,crackles_per_s=3,seed=33)
    for k in range(int(DUR*2.2)):
        t0=rng.uniform(0,DUR-0.3); f0=rng.uniform(70,140); d=rng.uniform(0.12,0.22); tt=s.T(d)
        put(BED,np.sin(2*np.pi*np.cumsum(f0*(1+1.2*tt/d))/sr)*np.sin(np.pi*tt/d)**2,t0,rng.uniform(0.02,0.045))
    # ---- music: low epic boss ostinato (hook -> the bite), silence on the crunch, defeat fanfare, 8-bit credits tune
    BPM=132; st_=60/BPM/2; seq=[40,40,43,40,45,40,43,38]
    def ost(a,b,v=0.045):
        k=int(math.floor(a/st_))
        while k*st_<b:
            tt=k*st_
            if tt>=a: tone(tt,seq[k%8],st_*0.9,v,'sq',duty=0.25,dec=6,buf=MUS); tone(tt,seq[k%8]+12,st_*0.5,v*0.3,'tri',dec=10,buf=MUS)
            if k%4==0 and tt>=a: nb(tt,0.07,50,260,v*1.8,700+k,buf=MUS)
            k+=1
    ost(0.0,T_BITE-0.08)
    for k in range(int((T_HIT-(T_HP2+0.7))/0.38)):                                    # a smug little tiptoe riff until the throw (no dead air)
        tt=T_HP2+0.7+k*0.38; tone(tt,[64,67,64,71,69,67][k%6],0.16,0.12,'tri',dec=7,buf=MUS); tone(tt+0.19,52,0.14,0.1,'tri',dec=9,buf=MUS)
    a_,b_=we('4',1)-0.1,T_HIT; tt=t[(t>=a_)&(t<b_)]; u_=(tt-a_)/(b_-a_)                # the wind-up: a rising held tone under the throw
    MUS[(t>=a_)&(t<b_)]+=np.sign(np.sin(2*np.pi*np.cumsum(220*(1+0.6*u_))/sr))*0.09*np.minimum(1,u_*4)
    tone(T_BITE-0.08,52,0.3,0.04,'saw',dec=8,glide=-0.6,buf=MUS)                       # the score dies on the crunch
    for k,m in enumerate((72,76,79,84,79,84,88)):                                    # GAME COMPLETE fanfare
        tone(T_BURST+0.15+k*0.11,m,0.3 if k<6 else 0.8,0.05,'sq',duty=0.5 if k%2 else 0.25,dec=4 if k<6 else 2.2,buf=MUS)
        tone(T_BURST+0.15+k*0.11,m-12,0.25,0.03,'tri',dec=5,buf=MUS)
    CRED_M=[72,74,76,79,76,74,72,67, 69,72,74,72,69,67,64,67]                         # gentle credits tune (square lead + tri bass)
    cst=0.26; a0=T_CRED[0]
    for k in range(int((Q_T0-a0)/cst)):
        tt=a0+k*cst; fade=min(1.0,(Q_T0-0.2-tt)/0.8)
        if fade<=0: break
        tone(tt,CRED_M[k%16],cst*0.85,0.028*fade,'sq',duty=0.125,dec=5,buf=MUS)
        if k%2==0: tone(tt,[48,45,41,43][(k//8)%4],cst*1.8,0.03*fade,'tri',dec=2.5,buf=MUS)
    # ---- low-HP beeps: 1 HP (and faster in the close-up), stop at +2 HP; soft and slow again at 3 HP under the credits
    tb=0.0
    while tb<Q_T0-0.2:
        if tb<T_HP2: per=0.3 if tb>=ws('3',0) else 0.5; v=0.035
        elif tb>=T_CRED[0]: per=0.85; v=0.014
        else: tb+=0.1; continue
        tone(tb,93,0.07,v,'sq',duty=0.5,dec=30)
        if tb>0: tone(tb+0.1,93,0.07,v*0.8,'sq',duty=0.5,dec=30)          # v2: no second beep under the first syllable
        tb+=per
    # ---- the pouch: leather creak + flap
    nb(T_REACH[1]-0.05,0.25,300,2200,0.05,801); nb(T_OPEN,0.12,500,3500,0.07,802); tone(T_OPEN+0.02,60,0.1,0.03,'tri',dec=25)
    # ---- the spill: a cascade of glass (one clink per bottle) + a big rattle; the heap settles
    for i,t0 in enumerate(SPILL_T):
        clink(t0+FLY,0.045+0.02*hsh(i,1),900+i,f=2000+1600*hsh(i,2))
        if i%3==0: nb(t0+FLY,0.06,2500,9000,0.03,1000+i)
    nb(T_SPILL[0],T_SPILL[1]-T_SPILL[0]+0.3,1800,8000,0.05,1101,shape=1)
    thud(T_SPILL[0]+0.15,70,0.12,0.4)
    for k in range(10): clink(T_SPILL[1]+0.1+k*0.07,0.03,1200+k,f=2400+900*hsh(k,7))
    # ---- the sweep: glass slides + rolls
    nb(T_SWEEP[0],T_SWEEP[1]-T_SWEEP[0]+0.2,1200,7000,0.06,1301,shape=1)
    for k in range(14): clink(T_SWEEP[0]+0.04*k,0.03,1310+k,f=2200+1400*hsh(k,8))
    # ---- the apple: pick-up rustle, the CRUNCH, chewing, +2 HP blip
    nb(T_PICK[1]-0.05,0.1,800,4000,0.03,1401)
    crunch(T_BITE,0.5,7,k=12); thud(T_BITE,180,0.08,0.12)
    for k in range(5): crunch(T_BITE+0.25+k*0.21,0.12,20+k,k=4)
    for k,m in enumerate((79,84)): tone(T_HP2+k*0.07,m,0.1,0.03,'sq',duty=0.25,dec=14)
    # ---- the throw: wind-up, whoosh, BONK on the helmet, damage blip, stagger creak, the fall, the floor thud
    whoosh(T_WIND[0],0.2,0.04,1501); whoosh(T_REL-0.02,0.45,0.08,1502,600,5000)
    clank(T_HIT,0.2,1503); tone(T_HIT+0.01,64,0.35,0.06,'sin',dec=6,glide=0.5)      # bonk (metal + a comic rising boing)
    tone(T_HIT+0.03,57,0.08,0.04,'sq',dec=30)
    whoosh(T_FALL[0],T_FALL[1]-T_FALL[0],0.07,1504,150,1500)
    thud(T_FALL[1],45,0.4,0.8); clank(T_FALL[1]+0.02,0.12,1505); nb(T_FALL[1],0.6,80,900,0.12,1506)
    # ---- the burst: low boom + noise blast + sparkle arpeggio
    tt=s.T(1.4); put(FX,np.sin(2*np.pi*42*tt*(1-0.2*tt))*np.exp(-tt*3)+0.7*bp(s.noise(1.4,1601),60,1200)*np.exp(-tt*5),T_BURST,0.35)
    for k in range(10): tone(T_BURST+0.05+k*0.045,96+(k*5)%12,0.1,0.02,'sq',duty=0.25,dec=20)
    # ---- the gather + the hug: glass shuffles, nervous little clinks; head turns (cloth)
    nb(T_GATH[0],T_GATH[1]-T_GATH[0],1200,7000,0.05,1701,shape=1)
    for k in range(12): clink(T_GATH[0]+0.06*k,0.025,1710+k,f=2300+1200*hsh(k,9))
    tt0=T_GATH[1]+0.1
    while tt0<T_PUSH[0]:
        clink(tt0,0.012+0.01*hsh(int(tt0*10),3),int(tt0*100),f=2600+900*hsh(int(tt0*7),4)); tt0+=0.28+0.4*hsh(int(tt0*13),5)
    k=0; tt0=T_GATH[1]
    while tt0<T_HOLD[0]:                                                           # the snappy look-left / look-right: cloth swish
        nb(tt0,0.12,500,3000,0.025,1800+k); tt0+=1/1.15/2; k+=1
    nb(T_STAMP[0],0.12,100,1500,0.08,1850); thud(T_STAMP[0],60,0.14,0.3)           # the stamp slams
    # ---- the hold + the push: a soft rising shimmer; menu tick on the question
    tt=s.T(DUR-T_PUSH[0]); put(FX,np.sin(2*np.pi*(440+330*tt/tt[-1])*tt)*np.minimum(1,tt/1.0)*0.5*(tt/tt[-1]),T_PUSH[0],0.03)
    tone(Q_T0,88,0.05,0.05,'sq',dec=50); tone(Q_T0+0.06,93,0.06,0.04,'sq',dec=50)
    if CTA is not None: import nightkit.cta as _c; put(FX,_c.chime(sr),CTA.t0,1.0)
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
    s.L=L+NB*gv; s.R=R_+NB*gv; s.reverb(0.1,length=1.2,decay=3.0)
    end=np.clip((DUR-t)/0.03,0,1); s.L*=end; s.R*=end
    return s.save(path,peak=0.9)

# ======================= QA (PART=qa): Enes's rules =======================
SAFE=dict(top=0.04,bottom=0.85,left=0.05,right=0.95,right_btn=0.86,btn_y=0.45)
NEAR_MIN=0.75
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
def _box_of(P3):
    P=[RND.project(tuple(p),VI[0]) for p in P3]; P=[p for p in P if p]
    if len(P)<len(P3): return None
    xs=[p[0] for p in P]; ys=[p[1] for p in P]; b=(max(0,min(xs))/W,max(0,min(ys))/H,min(W,max(xs))/W,min(H,max(ys))/H)
    return b if b[2]>b[0] and b[3]>b[1] else None
def face_boxes(t,P):
    """screen boxes of the knight's face and the boss's helmet (None if off screen)"""
    out=[]
    h=np.asarray(P['_head'],float); fwd=np.asarray(P['_RH'],float)@np.array([0,0,1.0]); cam=np.array(VI[0][:3])
    if float(fwd@(cam-h))>0:                                              # the face only counts when it is turned to the lens
        out.append(('knight',_box_of([h+np.array([x,y,z]) for x in (-0.13,0.13) for y in (-0.14,0.16) for z in (-0.12,0.14)])))
    bs=bstate(t)
    if bs['fall']<=0.05 and bs['burst']<=0:
        st=dict(base=bs['base'],yaw=bs['yaw'],lean=bs['lean'],head=bs['head'])
        out.append(('boss',_box_of([np.array(SS.bH(st,(x,y,z))) for x in (-0.32,0.32) for y in (2.86,3.5) for z in (-0.32,0.36)])))
    return [(k,b) for k,b in out if b is not None]
def _hit(a,b,m=0.004): return not (a[2]<=b[0]+m or b[2]<=a[0]+m or a[3]<=b[1]+m or b[3]<=a[1]+m)
def near_plane(t,P,vi):
    cx,cy,cz,ca,sa,cp,sp,fpx=vi; V=[v for q in QEA.knight(dict(P))+boss_faces(t) for v in q['p']]
    V=np.array(V,float); px,py,pz=V[:,0]-cx,V[:,1]-cy,V[:,2]-cz
    X=ca*px-sa*pz; Z=sa*px+ca*pz; Y=cp*py-sp*Z; Z2=sp*py+cp*Z
    inside=(Z2>-0.5)&(np.abs(fpx*X/np.maximum(Z2,0.05))<W*0.6)&(np.abs(fpx*Y/np.maximum(Z2,0.05))<H*0.6)
    return float(Z2[inside].min()) if inside.any() else 99.0
def run_qa(step=1):
    from scipy import ndimage
    issues=[]; prev=None; whips=[T_HOOK_IN,T_WIDE,T_CLOSE,T_MED,(T_PICK[0]-0.15,T_UP[1]),T_BOSSV,T_HUGV]; qcheck=[]; pops=[]
    for f in range(0,N,step):
        t=f/FPS
        sh=cam_shot(t); p=np.array(sh['cam'],float); g=np.array(sh['tgt'],float); a=(g-p)/np.linalg.norm(g-p)
        if prev is not None and step==1:
            vel=(p-prev[0]); dv=np.linalg.norm(vel-(prev[2] if prev[2] is not None else vel)); ang=math.degrees(math.acos(min(1.0,float(a@prev[1]))))
            inwhip=any(w[0]-F<=t<=w[1]+F for w in whips)
            if (dv>0.06 or ang>12) and not inwhip and t<T_PUSH[0]: issues.append((t,'camera',f'jump: speed change {dv:.2f} m/frame, aim {ang:.1f} deg'))
            if dv>0.35: issues.append((t,'camera',f'teleport: speed change {dv:.2f} m/frame'))
            prev=(p,a,vel)
        else: prev=(p,a,None)
        img,vi,P=render3d(t)
        nd=near_plane(t,P,vi)
        if nd<NEAR_MIN and t<DUR-0.6: issues.append((t,'near',f'knight/boss {nd:.2f} m from the lens (near-plane clipping risk)'))
        fbs=face_boxes(t,P)
        hud_img=Image.new('RGB',(W,H),(0,0,0)); dd=ImageDraw.Draw(hud_img)
        cr=T_CRED[0]<=t<T_CRED[1]
        hud(dd,t)
        hm=np.asarray(hud_img).max(2)>0
        if cr: hm[CR_Y0:CR_Y1,CR_X0:]=False                           # the credits strip is checked as one box below
        lab,nl=ndimage.label(ndimage.binary_dilation(hm,np.ones((5,9),bool)))
        boxes=[]
        for sl in ndimage.find_objects(lab):
            b=(sl[1].start/W,sl[0].start/H,sl[1].stop/W,sl[0].stop/H); boxes.append(('hud',(b[0]+4/W,b[1]+2/H,b[2]-4/W,b[3]-2/H)))
        if cr: boxes.append(('credits',(CR_X0/W,CR_Y0/H,CR_X1/W,CR_Y1/H)))
        bl=big_layer(t)
        if bl is not None:
            m=np.asarray(bl)[...,3]>0; lab2,_=ndimage.label(ndimage.binary_dilation(m,np.ones((9,15),bool)))
            for sl in ndimage.find_objects(lab2): boxes.append(('big',((sl[1].start+7)/(W*C2),(sl[0].start+4)/(H*C2),(sl[1].stop-7)/(W*C2),(sl[0].stop-4)/(H*C2))))
        wp=WP.at(t)
        if wp is not None: im,xy=wp; boxes.append(('wordpop',(xy[0]/(W*S),xy[1]/(H*S),(xy[0]+im.width)/(W*S),(xy[1]+im.height)/(H*S))))
        qo=q_overlay(t)
        if qo: qb=_bbox(np.asarray(qo[1])>0); boxes.append(('question',qb)); qcheck.append(qb)
        if CTA is not None and CTA.offset(t) is not None:
            im_,m_=CTA.card; y_=CTA.offset(t); boxes.append(('like toast',((W*S-im_.size[0])/2/(W*S),y_/(H*S),(W*S+im_.size[0])/2/(W*S),(y_+im_.size[1])/(H*S))))
        for nm,b in boxes:
            if b is None: continue
            bad=_safe_bad(b)
            if bad: issues.append((t,'safe',f'{nm} outside the safe area ({",".join(bad)}) box {tuple(round(float(x),3) for x in b)}'))
            for who,fb in fbs:
                if _hit(b,fb) and nm!='credits': issues.append((t,'face',f'{nm} over the {who} face box {tuple(round(float(x),3) for x in b)}'))
        # popups on screen at once (cards / floaters / big texts / toast / question): never two
        on=[nm for nm,b in boxes if nm in ('big','like toast','question')]+(['+2 HP'] if T_HP2<=t<T_HP2+0.85 else [])+(['BONK'] if T_HIT<=t<T_HIT+0.36 else [])
        if t<we('1')+0.05: on=[x for x in on if x!='big'] if len([1 for nm,b in boxes if nm=='big'])==1 else on      # the title card is not a popup
        if len(on)>=2: issues.append((t,'popup',f'two popups at once: {on}'))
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
    print(build_audio(os.path.join(OUT,'potion_hoarder.wav'))); sys.exit()
if __name__=='__main__' and os.environ.get('PART'):
    a,b=map(int,os.environ['PART'].split(':'))
    import subprocess
    p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W*S}x{H*S}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','19','-preset','medium','-pix_fmt','yuv420p',os.path.join(OUT,f'ph_{a:05d}.mp4')],stdin=subprocess.PIPE)
    vhs=post.VHS(W*S,H*S,S,grade='none',chroma=1,scan_dark=0.96,vignette=0.25,grain=1.5,band_period=1e9)
    for f in range(a,min(b,N)): p.stdin.write(vhs(frame_final(f/FPS),f,f/FPS).tobytes())
    p.stdin.close(); p.wait(); print('part done',a,b); sys.exit()
