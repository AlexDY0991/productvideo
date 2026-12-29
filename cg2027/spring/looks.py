"""display looks for the Spring Festival film"""
NT=dict(exp=.45,bloom=.12,streak=0,thr=1.15,con=1.16,sat=1.10,vig=.32,hal=.05,lift=(.0,.006,.016))
DY=dict(exp=.10,bloom=.12,streak=0,thr=1.25,con=1.20,sat=1.08,vig=.30,hal=.05,lift=(.010,.0,.004))
LOOK={**{f'n0{i}':NT for i in range(1,10)},**{f'n1{i}':DY for i in range(0,3)},'n07':dict(NT,exp=.18),'n08a':dict(NT,exp=.18),'n08b':dict(NT,exp=.18),'n13zh':dict(DY,exp=.05),'n13en':dict(DY,exp=.05)}
FE=dict(exp=.02,bloom=.10,streak=0,thr=1.3,con=1.26,sat=1.12,vig=.26,hal=.05,lift=(.006,.0,.0))
LOOK.update({k:FE for k in('p01','p03','p04','p05','p06','p07','p08','p09','p10','p11zh','p11en')})
