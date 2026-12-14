import build123d as b,numpy as np,sys
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace,BRepBuilderAPI_Sewing,BRepBuilderAPI_MakeSolid
from OCP.BRepLib import BRepLib
from OCP.TopoDS import TopoDS
from OCP.collections import Array1_double,Array1_int,Array2_gp_Pnt
from OCP.Geom import Geom_BSplineSurface
from OCP.gp import gp_Pnt
def arr(cl,values):
 a=cl(1,len(values))
 for k,v in enumerate(values):a.SetValue(k+1,v)
 return a
def surface(rows):
 m,n,_=rows.shape
 ar=Array2_gp_Pnt(1,m,1,n)
 for i,row in enumerate(rows):
  for j,p in enumerate(row):ar.SetValue(i+1,j+1,gp_Pnt(*p))
 knots=np.linspace(0,1,m-2)
 sp=Geom_BSplineSurface(ar,arr(Array1_double,knots),arr(Array1_double,[0.,1.]),arr(Array1_int,[4]+[1]*(m-4)+[4]),arr(Array1_int,[n,n]),3,n-1)
 return b.Face(BRepBuilderAPI_MakeFace(sp,1e-7).Face())
def feather(st):
 panels=[[],[],[],[]]
 for x,y,z,h,k,arch,t in st:
  a=np.array([x,y,z]);ch=np.array([0,h-y,k-z]);n=np.array([0,k-z,y-h])/np.linalg.norm(ch)
  u=a+n*t*.32;w=a+ch+n*t*.30
  d=a-n*t*.32;r=a+ch-n*t*.30
  c1=a+ch*.28+n*(arch*1.28+t*.73);c2=a+ch*.72+n*(arch*1.38+t*.67)
  e1=a+ch*.28+n*(arch*1.28-t*.46);e2=a+ch*.72+n*(arch*1.38-t*.46)
  panels[0].append([u,c1,c2,w]);panels[1].append([w,w+(w-c2)*(.28*t/np.linalg.norm(w-c2)),r+(r-e2)*(.28*t/np.linalg.norm(r-e2)),r])
  panels[2].append([r,e2,e1,d]);panels[3].append([d,d+(d-e1)*(.28*t/np.linalg.norm(d-e1)),u+(u-c1)*(.28*t/np.linalg.norm(u-c1)),u])
 faces=[surface(np.array(ps)) for ps in panels]
 sew=BRepBuilderAPI_Sewing(1e-6)
 for f in faces:sew.Add(f.wrapped)
 for x in [st[0][0],st[-1][0]]:
  es=[e for f in faces for e in f.edges() if max(abs(e.start_point().X-x),abs(e.end_point().X-x))<1e-6]
  sew.Add(b.Face(b.Wire(es)).wrapped)
 sew.Perform();q=BRepBuilderAPI_MakeSolid(TopoDS.Shell(sew.SewedShape())).Solid()
 assert BRepLib.OrientClosedSolid_s(q)
 return b.Solid(q)
main=[(30,17.63,3.6,16.53,4.48,.03,.37),(35,20.26,3.7,17.17,6.12,.32,.86),(44,23.75,4.1,17.3,9.08,1.0,1.21),(55,27.58,5.35,19.25,14.6,1.85,1.38),(67,33.04,9.4,20.2,20.7,2.5,1.42),(79,37.7,15.5,21.8,25.75,2.74,1.3),(91,37.2,21.72,24.35,27.25,2.26,1.12),(102,33.1,25.66,27.8,26.38,1.06,.86),(109,29.14,25.51,28.78,25.44,.05,.25)]
secondary=[(34,17.6,5.1,16.57,5.92,.07,.54),(39,19,6.12,14.4,9.26,.55,1.05),(47,19.68,8.1,12.25,13.0,1.19,1.24),(55,21.3,13.4,10.8,18.38,1.68,1.29),(63,21.15,18.9,11.72,24.5,1.55,1.2),(72,20.43,24.12,14.4,28.45,1.18,1.0),(80,21.95,25.5,18.24,28.35,.62,.79),(86,22.91,26.27,22.64,26.49,.035,.21)]
from pathlib import Path
folder=Path(__file__).resolve().parent
half=b.import_brep(str(folder/'halfWing.brep')).solids()[0]
m=feather(main);s=feather(secondary)
st=np.array(secondary);st[:4,[1,3]]+=np.array([[1.4],[1.6],[1.55],[.42]])
st[4:,1]=[21.08,19.65,20.47,21.48]
st[4:,3]=[11.72,14.06,17.28,21.19]
st[5:,2]=[24.35,26.23,27.36]
st[5:,4]=[28.83,29.25,27.58]
s=feather(st)
for a,c in [(m,s),(half,m),(half,s)]:
 k=a.intersect(c);print('contact',[(round(x.volume,4),x.bounding_box()) for x in k] if k else 0)
q=half.fuse(m.fuse(s))
print(q.is_valid,len(q.solids()),len(q.faces()),q.volume)
if q.is_valid and len(q.solids())==1:b.export_step(q,str(folder/'WingE.step'))
