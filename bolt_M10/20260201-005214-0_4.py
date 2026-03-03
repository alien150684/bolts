_M='dimblk'
_L='dimasz'
_K='CENTER'
_J='Thread'
_I='CHAMFER_STYLE'
_H='EZ_ARROW_FILLED'
_G='Measure'
_F='left'
_E='Axis'
_D='linetype'
_C='BOLT_STYLE'
_B='Main'
_A='layer'
import ezdxf,math
from ezdxf.math import Vec2
def add_arc_3p_bulge(msp,p1,p2,p3,linetype='CONTINUOUS',layer=_B):
	F=layer;A,C,B=Vec2(p1),Vec2(p2),Vec2(p3);G,H=C-A,B-A;I=G.x*H.y-G.y*H.x
	if abs(I)<1e-09:msp.add_line(A,B,dxfattribs={_A:F});return
	J,K,D,E=C.x-A.x,C.y-A.y,B.x-A.x,B.y-A.y;L=(J*E-K*D)*2/(D*D+E*E);msp.add_lwpolyline([(A.x,A.y,0,0,L),(B.x,B.y,0,0,0)],dxfattribs={_D:linetype,_A:F})
def add_shelf_leader(msp,anchor_point,text,offset_x=5,offset_y=5,shelf_length=10,text_align=_F,layer=_G):C=text_align;B=anchor_point;A=B[0]+offset_x,B[1]+offset_y;D=A[0]+shelf_length*(1 if C==_F else-1),A[1];msp.add_leader(vertices=[B,A,D],override={_L:2.5,_M:_H},dxfattribs={_A:_G});E=A[0]+1 if C==_F else D[0]-len(text)*.7;msp.add_text(text,dxfattribs={'height':2.5,_A:layer}).set_placement((E,A[1]+1.5))
def setup_dim_style(doc):
	A=doc
	if _C not in A.dimstyles:B=A.dimstyles.new(_C,dxfattribs=A.dimstyles.get('STANDARD').dxf.all_existing_dxf_attribs());B.dxf.dimblk,B.dxf.dimasz,B.dxf.dimtxt,B.dxf.dimdsep=_H,2.,2.5,ord(',')
	if _I not in A.dimstyles:C=A.dimstyles.new(_I,dxfattribs=A.dimstyles.get(_C).dxf.all_existing_dxf_attribs());C.dxf.dimtix,C.dxf.dimfit=0,5
d,l,b,k,c,r,s=10,4e1,26.,6.4,1.5,.4,16.
doc=ezdxf.new('R2010',setup=True,units=4)
msp=doc.modelspace()
cos30=math.cos(math.radians(30))
tan30=math.tan(math.radians(30))
e=round(s/cos30,2)
D=round(.95*s,2)
x_edge=(e/2-D/2)*tan30
x_flat=(s/2-D/2)*tan30
setup_dim_style(doc)
doc.layers.add(name=_B,color=7,lineweight=50)
doc.layers.add(name=_J,color=4,lineweight=25)
doc.layers.add(name=_G,color=1,lineweight=25)
doc.layers.add(name=_E,color=6,lineweight=25)
msp.add_line((x_edge,e/2),(k,e/2),dxfattribs={_A:_B})
msp.add_line((x_edge,-e/2),(k,-e/2),dxfattribs={_A:_B})
msp.add_line((k,e/2),(k,-e/2),dxfattribs={_A:_B})
msp.add_line((0,D/2),(0,-D/2),dxfattribs={_A:_B})
msp.add_line((x_edge,e/4),(k,e/4),dxfattribs={_A:_B})
msp.add_line((x_edge,-e/4),(k,-e/4),dxfattribs={_A:_B})
add_arc_3p_bulge(msp,(x_edge,e/4),(0,0),(x_edge,-e/4))
add_arc_3p_bulge(msp,(x_edge,e/2),(x_flat,(e/2+e/4)/2+.1),(x_edge,e/4))
add_arc_3p_bulge(msp,(x_edge,-e/2),(x_flat,-(e/2+e/4)/2-.1),(x_edge,-e/4))
msp.add_line((0,D/2),(x_edge,e/2),dxfattribs={_A:_B})
msp.add_line((0,-D/2),(x_edge,-e/2),dxfattribs={_A:_B})
msp.add_line((k+r,d/2),(k+l-c,d/2),dxfattribs={_A:_B})
msp.add_line((k+r,-d/2),(k+l-c,-d/2),dxfattribs={_A:_B})
msp.add_line((k+l-c,d/2),(k+l,d/2-c),dxfattribs={_A:_B})
msp.add_line((k+l-c,-d/2),(k+l,-(d/2-c)),dxfattribs={_A:_B})
msp.add_line((k+l,d/2-c),(k+l,-(d/2-c)),dxfattribs={_A:_B})
msp.add_line((k+l-c,d/2),(k+l-c,-d/2),dxfattribs={_A:_B})
msp.add_line((k+l-b,d/2),(k+l-b,-d/2),dxfattribs={_A:_B})
x_tr_end=k+l-c+(d/2-d*.42)
msp.add_line((k+l-b,d*.42),(x_tr_end,d*.42),dxfattribs={_A:_J})
msp.add_line((k+l-b,-d*.42),(x_tr_end,-d*.42),dxfattribs={_A:_J})
msp.add_arc((k+r,d/2+r),radius=r,start_angle=180,end_angle=270,dxfattribs={_A:_B})
msp.add_arc((k+r,-(d/2+r)),radius=r,start_angle=90,end_angle=180,dxfattribs={_A:_B})
msp.add_line((-5,0),(k+l+5,0),dxfattribs={_D:_K,'ltscale':1.5,_A:_E})
cx=k+l+60
hex_pts=[(cx+e/2*math.cos(math.radians(90+A*60)),e/2*math.sin(math.radians(90+A*60)))for A in range(6)]
msp.add_lwpolyline(hex_pts,dxfattribs={_A:_B}).closed=True
msp.add_circle((cx,0),D/2,dxfattribs={_A:_B})
msp.add_line((cx-e/2-5,0),(cx+e/2+5,0),dxfattribs={_D:_K,_A:_E})
msp.add_line((cx,-e/2-5),(cx,e/2+5),dxfattribs={_D:_K,_A:_E})
msp.add_linear_dim(base=(k+l/2,-e/2-15),p1=(0,d/2),p2=(k+l,d/2),text='',dimstyle=_C).render()
msp.add_linear_dim(base=(k+l-b/2,-e/2-7.5),p1=(k+l-b,-d/2),p2=(k+l,-d/2),text='',dimstyle=_C).render()
msp.add_linear_dim(base=(k/2,-e/2-7.5),p1=(0,-e/2),p2=(k,-e/2),text='',dimstyle=_C).render()
msp.add_linear_dim(base=(k+l+7.5,0),p1=(k+l-c,-d/2),p2=(k+l-c,d/2),text='M10',angle=90,dimstyle=_C).render()
msp.add_linear_dim(base=(cx+e/2+7.5,0),p1=(cx,-e/2),p2=(cx,e/2),text='',angle=90,dimstyle=_C).render()
msp.add_linear_dim(base=(cx,e/2+7.5),p1=(cx-s/2,0),p2=(cx+s/2,0),text='',dimstyle=_C).render()
msp.add_linear_dim(base=(cx-s/2-7.5,0),p1=(cx,-D/2),p2=(cx,D/2),text='⌀15.2'.replace('.',','),angle=90,dimstyle=_C).render()
msp.add_linear_dim(base=(k+l+10,d/2+7.5),p1=(k+l-c,d/2),p2=(k+l,d/2),text='1.5x45°'.replace('.',','),dimstyle=_I,override={'dimfit':6,'dimtix':0,'dimtoh':1,'dimjust':2}).render()
msp.add_angular_dim_2l(base=(0,e/2+7.5),line1=((0,D/2),(0,D/2+.01)),line2=((0,D/2),(x_edge,e/2)),dimstyle='EZ_CURVED',override={_L:2.5,'dimlfac':1,'dimtxt':2.5,'dimtad':0,'dimtvp':0,'dimdle':0,_M:_H}).render()
sin45=math.sin(math.radians(45))
anchor_r=k+r*(1-sin45),d/2+r*(1-sin45)
add_shelf_leader(msp,anchor_r,'R0,4')
doc.saveas('reproduced_20260201-005214-0.dxf')