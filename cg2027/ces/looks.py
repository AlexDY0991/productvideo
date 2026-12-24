"""per-shot display looks for the CES film (arguments of lib/grade.grade)"""
ST=dict(bloom=.07,streak=.012,thr=1.1,con=1.05,sat=1.04,vig=.30,hal=.03)
DS=dict(exp=-.75,bloom=.10,streak=.020,thr=1.5,con=1.28,sat=1.14,vig=.34,hal=.04,lift=(.004,.010,.022),gain=(1.02,1.0,.97))
LOOK={'s01':ST,'s02':ST,'s03':ST,'s04':ST,'s05':ST,'s06':ST,'s07a':ST,'s07b':ST,
 's08':dict(DS,exp=-1.0,con=1.45),'s09':dict(DS,exp=-.70),'s10':dict(DS,exp=-.55,streak=0),'s11':dict(DS,exp=-.95),'s12':dict(DS,exp=-.70),'s13':dict(DS,exp=-.22,bloom=.10,con=1.62,vig=.46,sat=1.16,lift=(.004,.008,.022))}
