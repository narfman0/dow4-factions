"""gsc_commanders.py <figure> ... : figure files of the four commanders and the Hypermorph, written from joints and limbs (numbers read off build/grid.jpg and build/parts.jpg).
Parts that are not named go to the nearest joint; every limb is one chain that bends at its joints."""
import json,os,sys
import numpy as np
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),''); G=os.path.expanduser('~/workspace/dow4-own-art/gsc/')          # G: work folder with <figure>/build/parts.json (partsheet.py there)
COAT={"style":"miner","skin":[.84,.86],"plate":[.92,.96],"chitin":[.9,.82],"suit":[.9,1.0]}
F={}
F['primus']=dict(title="Primus: coat, needle pistol, bone blade on the forearm",metres=2.45,triangles=16500,
 joints=dict(pelvis=[[-.02,0,.50],[-.02,0,.575],None],spine=[[-.02,0,.575],[-.02,.01,.665],'pelvis'],chest=[[-.02,.01,.665],[-.02,.01,.835],'spine'],neck=[[-.02,0,.835],[-.02,-.005,.88],'chest'],head=[[-.02,-.005,.88],[-.02,-.02,.99],'neck'],
  uarml=[[.115,.03,.79],[.187,.038,.64],'chest'],farml=[[.187,.038,.64],[.225,.0,.52],'uarml'],handl=[[.225,.0,.52],[.236,-.02,.455],'farml'],padl=[[.115,.03,.80],[.165,.03,.83],'uarml'],
  uarmr=[[-.15,.03,.79],[-.235,.03,.665],'chest'],farmr=[[-.235,.03,.665],[-.322,-.06,.612],'uarmr'],handr=[[-.322,-.06,.612],[-.370,-.10,.608],'farmr'],padr=[[-.15,.03,.80],[-.20,.03,.83],'uarmr'],
  thighl=[[.035,0,.50],[.077,-.01,.305],'pelvis'],calfl=[[.077,-.01,.305],[.102,.03,.085],'thighl'],footl=[[.102,.03,.085],[.13,-.08,.03],'calfl'],hipl=[[.09,0,.55],[.10,-.02,.45],'pelvis'],
  thighr=[[-.075,0,.50],[-.118,-.01,.305],'pelvis'],calfr=[[-.118,-.01,.305],[-.143,.03,.085],'thighr'],footr=[[-.143,.03,.085],[-.17,-.08,.03],'calfr'],hipr=[[-.13,0,.55],[-.14,-.02,.45],'pelvis']),
 chains=dict(trunk=[5,9,10,12,15,17,26,27,30,36,37,41,45,14,38,43,46,25],arml=[11,29,13],armr=[8,23,31],legl=[7,42,35,18,22],legr=[21,44,34,4,28]),
 stiffto=dict(head=[19,20],padl=[32],padr=[33],farml=[2,3,47],hipl=[24],hipr=[16]),mix={39:dict(thighl=.5,calfl=.5),40:dict(thighr=.5,calfr=.5)},
 cloth=dict(parts=[0,1,6],top=.555,full=.38,middle=.05,x=-.02,calf=[.30,.35],most=.92),
 stiff={"head":.9,"padl":.8,"padr":.8,"2":1,"3":.95,"47":.95,"39":.5,"40":.5,"37":.7,"15":.6,"footl":.4,"footr":.4,"handl":.6,"handr":.6,"9":.5,"10":.5},
 detail={"head":.93,"handr":.8,"handl":.8,"43":.8,"0":.25,"1":.25,"6":.1,"27":.2,"30":.2,"2":.5},
 weapon=dict(glb="tripo/pistol.glb",yaw=-90,length=.27,triangles=1500,hand="handr",grip=[.42,0,.10],front=[.1,0,.2],muzzle=[-.5,0,.283],fist=[-.358,-.095,.607],points=[-.55,-.83,-.03],top=[0,0,1]),
 coat=dict(COAT,skin=[.80,.90]),clips="clips_primus")
F['magus']=dict(title="Magus: robe, high collar, staff, a small beast on the shoulder",metres=2.6,triangles=18500,
 joints=dict(pelvis=[[-.037,-.02,.48],[-.037,-.04,.545],None],spine=[[-.037,-.04,.545],[-.037,-.05,.62],'pelvis'],chest=[[-.037,-.05,.62],[-.037,-.065,.755],'spine'],neck=[[-.037,-.07,.755],[-.037,-.08,.80],'chest'],head=[[-.037,-.08,.80],[-.037,-.10,.92],'neck'],
  uarml=[[.075,-.045,.705],[.155,-.025,.605],'chest'],farml=[[.155,-.025,.605],[.20,-.13,.588],'uarml'],handl=[[.20,-.13,.588],[.285,-.165,.578],'farml'],padl=[[.075,-.045,.71],[.12,-.045,.73],'uarml'],
  uarmr=[[-.148,-.045,.705],[-.225,-.025,.605],'chest'],farmr=[[-.225,-.025,.605],[-.268,-.125,.60],'uarmr'],handr=[[-.268,-.125,.60],[-.315,-.165,.605],'farmr'],padr=[[-.148,-.045,.71],[-.19,-.045,.73],'uarmr'],
  thighl=[[.01,-.04,.47],[.02,-.10,.265],'pelvis'],calfl=[[.02,-.10,.265],[.013,-.075,.065],'thighl'],footl=[[.013,-.075,.065],[.025,-.19,.02],'calfl'],hipl=[[.06,-.03,.50],[.07,-.04,.42],'pelvis'],
  thighr=[[-.085,0,.47],[-.068,-.03,.265],'pelvis'],calfr=[[-.068,-.03,.265],[-.062,.05,.06],'thighr'],footr=[[-.062,.05,.06],[-.075,-.055,.02],'calfr'],hipr=[[-.13,-.01,.50],[-.14,-.02,.42],'pelvis'],
  imp=[[.145,-.02,.69],[.17,-.09,.83],'chest']),
 chains=dict(trunk=[0,6,15,17,19,29,31,33,35,37,38,41,42,44,45,47,48,49,50,51,52,54,55,56,57,58,59,61,62,63,65],arml=[10,5,43,7],armr=[8,18,46,53,24],legl=[28,26],legr=[25,14]),
 stiffto=dict(head=[22],imp=[2,13,27,30,34,36,39,40,60,64]),mix={3:dict(pelvis=.0,thighl=.5,thighr=.5)},
 cloth=dict(parts=[1,4,9,11,12,16,20,21,23,32],top=.53,full=.34,middle=.075,x=-.037,calf=[.25,.35],most=.9),
 first=[["pelvis","uarmr",[-.16,0,.6],[-1,0,0],.03]],
 stiff={"head":.9,"imp":.9,"0":1,"6":.8,"41":1,"42":1,"44":1,"45":1,"47":1,"48":1,"49":1,"50":1,"52":1,"55":1,"56":1,"59":1,"footl":.4,"footr":.4,"handl":.5,"handr":.6},
 detail={"head":.95,"handr":.8,"handl":.85,"imp":.8,"1":.1,"4":.05,"21":.1,"11":.1,"23":.1,"6":.4,"0":.4,"15":.15,"10":.2,"8":.2,"3":.1},soften=12,
 weapon=dict(glb="tripo/staff.glb",yaw=-90,length=1.04,triangles=2200,hand="handr",grip=[-.06,0,.105],front=[-.17,0,.105],muzzle=[-.40,0,.105],fist=[-.30,-.155,.602],points=[0,-.05,1],top=[0,-1,0]),
 coat=dict(COAT,skin=[.80,.92],chitin=[.72,.80]),clips="clips_magus")
F['abominant']=dict(title="Abominant: shell shoulder, two-handed engine hammer",metres=3.2,triangles=18500,
 joints=dict(pelvis=[[-.01,.05,.45],[-.01,.055,.54],None],spine=[[-.01,.055,.54],[-.01,.06,.64],'pelvis'],chest=[[-.01,.06,.64],[-.01,-.01,.85],'spine'],neck=[[-.01,-.05,.86],[-.01,-.10,.86],'chest'],head=[[-.01,-.10,.86],[-.01,-.16,.95],'neck'],
  uarml=[[.215,.045,.82],[.325,.065,.625],'chest'],farml=[[.325,.065,.625],[.385,.02,.385],'uarml'],handl=[[.385,.02,.385],[.385,.0,.27],'farml'],padl=[[.215,.045,.85],[.28,.04,.87],'uarml'],
  uarmr=[[-.235,.045,.81],[-.345,.075,.615],'chest'],farmr=[[-.345,.075,.615],[-.40,.015,.425],'uarmr'],handr=[[-.40,.015,.425],[-.40,-.005,.30],'farmr'],padr=[[-.235,.045,.84],[-.30,.04,.87],'uarmr'],
  thighl=[[.11,.035,.445],[.178,-.005,.265],'pelvis'],calfl=[[.178,-.005,.265],[.212,.08,.095],'thighl'],footl=[[.212,.08,.095],[.28,-.06,.02],'calfl'],hipl=[[.14,.03,.47],[.17,.02,.38],'pelvis'],
  thighr=[[-.125,.035,.445],[-.187,-.005,.265],'pelvis'],calfr=[[-.187,-.005,.265],[-.212,.08,.095],'thighr'],footr=[[-.212,.08,.095],[-.275,-.06,.02],'calfr'],hipr=[[-.155,.03,.47],[-.185,.02,.38],'pelvis']),
 chains=dict(trunk=[6,9,13,15,20,21,23,25,27,28,29,34,35,40,42,48,51,53,69,75,11],arml=[10,0,31,24,63,71,80,81],armr=[12,3,18],legl=[32,39,38,22,19,7,4],legr=[5,30,41,8,44,33,14]),
 stiffto=dict(head=[16,52,56,61,67,72,73,78],padr=[1,45,49,54,58,64,65],handl=[36,59,60,62,70,82],handr=[26,43,46,47,55],footl=[37,76,77],footr=[50,57,68]),
 mix={2:dict(chest=.5,uarml=.5),66:dict(chest=.35,uarml=.65),79:dict(chest=.35,uarml=.65),74:dict(chest=.3,uarml=.7),17:dict(thighl=.5,calfl=.5)},
 xbends=[["uarmr","chest",[-.20,.04,.80],[.85,-.1,.25],.05]],
 stiff={"head":.8,"padr":.85,"15":.7,"25":.8,"23":.7,"17":.5,"28":.6,"handl":.5,"handr":.5,"footl":.3,"footr":.3},
 detail={"head":.95,"handr":.7,"handl":.7,"28":.85,"6":.2,"13":.3,"9":.3,"3":.3,"0":.4},soften=12,
 weapon=dict(glb="tripo/hammer.glb",yaw=-90,length=.84,triangles=2800,hand="handr",grip=[.27,0,.14],front=[-.06,0,.172],muzzle=[-.33,0,.19],fist=[-.392,-.012,.315],points=[.05,-1,.05],top=[0,0,1]),
 coat=dict(COAT,skin=[.80,.84]),clips="clips_abominant")
F['hypermorph']=dict(title="Aberrant Hypermorph: on all fours",metres=3.4,triangles=20000,
 joints=dict(pelvis=[[0,.14,.40],[0,.11,.50],None],spine=[[0,.11,.50],[.01,.05,.62],'pelvis'],chest=[[.01,.05,.62],[.03,-.14,.76],'spine'],neck=[[.035,-.16,.75],[.045,-.235,.72],'chest'],head=[[.045,-.235,.72],[.07,-.36,.66],'neck'],
  uarml=[[.245,-.07,.70],[.385,-.09,.455],'chest'],farml=[[.385,-.09,.455],[.395,-.235,.215],'uarml'],handl=[[.395,-.235,.215],[.405,-.27,.05],'farml'],padl=[[.245,-.07,.74],[.31,-.07,.77],'uarml'],
  uarmr=[[-.255,-.05,.70],[-.375,.0,.45],'chest'],farmr=[[-.375,.0,.45],[-.425,-.03,.21],'uarmr'],handr=[[-.425,-.03,.21],[-.435,-.04,.05],'farmr'],padr=[[-.255,-.05,.74],[-.31,-.05,.77],'uarmr'],
  thighl=[[.11,.14,.41],[.145,.075,.235],'pelvis'],calfl=[[.145,.075,.235],[.165,.335,.11],'thighl'],footl=[[.165,.335,.11],[.18,.19,.02],'calfl'],hipl=[[.15,.12,.45],[.16,.10,.36],'pelvis'],
  thighr=[[-.12,.10,.41],[-.16,.0,.24],'pelvis'],calfr=[[-.16,.0,.24],[-.17,.09,.065],'thighr'],footr=[[-.17,.09,.065],[-.18,-.05,.02],'calfr'],hipr=[[-.16,.08,.45],[-.17,.06,.36],'pelvis']),
 chains=dict(trunk=[0,2,9,10,18,19,21,36,38,44,22,24,40],arml=[13,6,58,17,41,65],armr=[14,5,35,46,54,68],legl=[3,4,16],legr=[7,1,20]),
 stiffto=dict(head=[11,27,31,37,45,47,51,52,63,66,67,71],neck=[12],padl=[15,33,53],padr=[8,23,26,42,49,50,60],handl=[28,30,34,39,55,57,73],handr=[25,29,32,43,48,56,59,62,64,72,74],footl=[61,69],footr=[70,75]),mix={},
 stiff={"head":.85,"12":1,"padl":.7,"padr":.7,"2":.5,"10":.5,"36":.5,"handl":.5,"handr":.5,"footl":.3,"footr":.3,"9":.5,"19":.5},
 detail={"head":.93,"handr":.75,"handl":.75,"0":.2,"7":.2,"3":.2,"5":.35,"6":.35,"10":.6},soften=12,coat=dict(COAT,skin=[.80,.84]),clips="clips_beast")
F['patriarch']=dict(title="Patriarch: four arms, grown from the own Broodlord",metres=3.7,triangles=23000,
 joints=dict(pelvis=[[0,.14,.47],[0,.11,.56],None],spine=[[0,.11,.56],[0,.04,.645],'pelvis'],chest=[[0,.04,.645],[0,-.13,.69],'spine'],neck=[[0,-.14,.675],[0,-.215,.655],'chest'],head=[[0,-.215,.655],[0,-.37,.60],'neck'],jaw=[[0,-.275,.555],[0,-.37,.485],'head'],
  uarml=[[.17,-.02,.71],[.375,-.065,.65],'chest'],farml=[[.375,-.065,.65],[.365,-.125,.865],'uarml'],handl=[[.365,-.125,.865],[.27,-.19,.92],'farml'],padl=[[.17,-.02,.74],[.22,-.02,.76],'uarml'],
  uarmr=[[-.17,-.02,.71],[-.375,-.065,.65],'chest'],farmr=[[-.375,-.065,.65],[-.365,-.125,.865],'uarmr'],handr=[[-.365,-.125,.865],[-.27,-.19,.92],'farmr'],padr=[[-.17,-.02,.74],[-.22,-.02,.76],'uarmr'],
  uarm3=[[.16,.03,.62],[.285,.08,.545],'chest'],farm3=[[.285,.08,.545],[.385,.01,.445],'uarm3'],hand3=[[.385,.01,.445],[.42,-.055,.34],'farm3'],
  uarm4=[[-.16,.03,.62],[-.285,.08,.545],'chest'],farm4=[[-.285,.08,.545],[-.385,.01,.445],'uarm4'],hand4=[[-.385,.01,.445],[-.42,-.055,.34],'farm4'],
  thighl=[[.10,.13,.47],[.20,-.095,.335],'pelvis'],calfl=[[.20,-.095,.335],[.185,.085,.19],'thighl'],footl=[[.185,.085,.19],[.235,-.07,.035],'calfl'],hipl=[[.13,.10,.50],[.17,.02,.45],'pelvis'],
  thighr=[[-.10,.13,.47],[-.20,-.095,.335],'pelvis'],calfr=[[-.20,-.095,.335],[-.185,.085,.19],'thighr'],footr=[[-.185,.085,.19],[-.235,-.07,.035],'calfr'],hipr=[[-.13,.10,.50],[-.17,.02,.45],'pelvis'],
  tail1=[[0,.19,.53],[0,.245,.40],'pelvis'],tail2=[[0,.245,.40],[0,.275,.28],'tail1'],tail3=[[0,.275,.28],[-.03,.345,.17],'tail2']),
 chains=dict(trunk=[0,1,5,6,10,14,16,31,36,21,57,59,64],arml=[35,9,29,15],armr=[17,30,33,60],arm3=[34,19,42,32],arm4=[22,18,38,12],legl=[3,4],legr=[2,8,7],tail=[13]),
 stiffto=dict(head=[23,24,25,61,63,65],jaw=[20,39],neck=[11,37,41,62,66],handl=[26,44,46],handr=[40,45,47],hand3=[53,54,56],hand4=[52,55,58],footl=[43,49,50],footr=[28,48,51]),mix={27:dict(chest=.5,uarml=.5)},
 xbends=[["uarmr","chest",[-.20,-.03,.71],[1,.1,.15],.045]],
 stiff={"head":.7,"jaw":.5,"11":1,"37":1,"41":1,"62":1,"66":1,"0":.5,"6":.4,"10":.4,"14":.4,"handl":.4,"handr":.4,"hand3":.4,"hand4":.4,"footl":.3,"footr":.3},
 detail={"head":.93,"jaw":.9,"handl":.7,"handr":.7,"hand3":.7,"hand4":.7,"0":.75,"1":.9,"5":.1,"3":.2,"2":.2,"13":.5},soften=10,coat=dict(COAT,skin=[.62,1.02],chitin=[.9,.9]),clips="clips_beast")
BONES=dict(trunk=['pelvis','spine','chest','neck','head'],arml=['uarml','farml','handl'],armr=['uarmr','farmr','handr'],arm3=['uarm3','farm3','hand3'],arm4=['uarm4','farm4','hand4'],legl=['thighl','calfl','footl'],legr=['thighr','calfr','footr'],tail=['tail1','tail2','tail3'])
HALF=dict(trunk=.045,arml=.03,armr=.03,arm3=.025,arm4=.025,legl=.035,legr=.035,tail=.04)
def unit(v): v=np.array(v,float); return v/np.linalg.norm(v)
def write(m):
    f=dict(F[m]); J=f['joints']; info={int(k):v for k,v in json.load(open(G+m+'/build/parts.json'))['info'].items()}; bones={}; bends=[]; seen=set(f.get('mix',{}))|set(f.get('cloth',{}).get('parts',[])); own=f.pop('chains'); bends+=f.pop('first',[]); st=f.pop('stiffto')
    for c,ps in own.items(): bones.setdefault(BONES[c][0],[]).extend(ps); seen|=set(ps)
    for b,ps in st.items(): bones.setdefault(b,[]).extend(ps); seen|=set(ps)
    miss=set(f.get('mix',{}))|{p for ps in [*own.values(),*st.values()] for p in ps}; assert not miss-set(info),miss-set(info)
    for p in sorted(set(info)-seen):
        q=np.array(info[p]['mid']); d={b:np.linalg.norm(q-(np.array(h)+np.clip((q-h)@(np.array(t)-h)/np.sum((np.array(t)-h)**2),0,1)*(np.array(t)-h))) for b,(h,t,_) in J.items()}; b=min(d,key=d.get); bones.setdefault(b,[]).append(p); print(m,'part',p,'->',b,'%.3f'%d[b],info[p]['f'])
    for c in own:
        bs=[b for b in BONES[c]]
        for a,b in zip(bs,bs[1:]): at=J[b][0]; to=unit(unit(np.subtract(J[a][1],J[a][0]))+unit(np.subtract(J[b][1],J[b][0]))); bends.append([a,b,at,to.round(3).tolist(),HALF[c]*(.7 if b in('neck','head') else 1)])
    for s,k in (('l',1),('r',-1)):          # the top of the thigh runs into the hips
        h=J['thigh'+s][0]; bends.append(['thigh'+s,'pelvis',[h[0],h[1],h[2]-.01],[-k*.45,0,.9],.05])
    bends+=f.pop('xbends',[]); out=dict(title=f.pop('title'),skeleton='MARINE',skin='one',body='tripo/body.glb',parts='tripo/seg.glb',yaw=-90,texture=2048,shift=[-J['pelvis'][0][0],f.pop('fore',0),0],bones=bones,bends=bends,detail_force=1.0,soften=f.pop('soften',10)); out.update(f); out['mix']={str(k):v for k,v in out.get('mix',{}).items()}
    s=json.dumps(out,indent=1); import re; s=re.sub(r'\[\s+([^\[\]{}]*?)\s+\]',lambda k:'['+re.sub(r'\s+',' ',k[1])+']',s); open(OUT+m+'.json','w').write(s+'\n'); print('wrote',m)
for m in sys.argv[1:] or F: write(m)
