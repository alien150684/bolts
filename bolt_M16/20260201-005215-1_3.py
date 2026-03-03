import ezdxf
import math
from ezdxf.math import Vec2

def add_arc_3p_bulge(msp, p1, p2, p3, linetype="CONTINUOUS", layer="Main"):
    p1_v, p2_v, p3_v = Vec2(p1), Vec2(p2), Vec2(p3)
    vec_p1p2, vec_p1p3 = p2_v - p1_v, p3_v - p1_v
    cp = vec_p1p2.x * vec_p1p3.y - vec_p1p2.y * vec_p1p3.x
    if abs(cp) < 1e-9: 
        msp.add_line(p1_v, p3_v, dxfattribs={'layer': layer})
        return
    dx, dy, sx, sy = p2_v.x - p1_v.x, p2_v.y - p1_v.y, p3_v.x - p1_v.x, p3_v.y - p1_v.y
    bulge = ((dx * sy - dy * sx) * 2) / (sx * sx + sy * sy) 
    msp.add_lwpolyline([(p1_v.x, p1_v.y, 0, 0, bulge), (p3_v.x, p3_v.y, 0, 0, 0)], dxfattribs={'linetype': linetype, 'layer': layer})

def add_shelf_leader(msp, anchor_point, text, offset_x=5, offset_y=5, shelf_length=10, text_align='left', layer="Measure"):
    bend_point = (anchor_point[0] + offset_x, anchor_point[1] + offset_y)
    shelf_end = (bend_point[0] + shelf_length * (1 if text_align == 'left' else -1), bend_point[1])
    msp.add_leader(vertices=[anchor_point, bend_point, shelf_end], override={"dimasz": 2.5, "dimblk": "EZ_ARROW_FILLED"}, dxfattribs={"layer": "Measure"})
    tx = bend_point[0] + 1 if text_align == 'left' else shelf_end[0] - len(text) * 0.7 
    msp.add_text(text, dxfattribs={'height': 2.5, 'layer': layer}).set_placement((tx, bend_point[1] + 1.5))

def setup_dim_style(doc):
    if "BOLT_STYLE" not in doc.dimstyles:
        ds = doc.dimstyles.new("BOLT_STYLE", dxfattribs=(doc.dimstyles.get("STANDARD").dxf.all_existing_dxf_attribs()))
        ds.dxf.dimblk, ds.dxf.dimasz, ds.dxf.dimtxt, ds.dxf.dimdsep = "EZ_ARROW_FILLED", 2.0, 2.5, ord(",")
    if "CHAMFER_STYLE" not in doc.dimstyles:
        ds_c = doc.dimstyles.new("CHAMFER_STYLE", dxfattribs=(doc.dimstyles.get("BOLT_STYLE").dxf.all_existing_dxf_attribs()))
        ds_c.dxf.dimtix, ds_c.dxf.dimfit = 0, 5


d, l, b, k, c, r, s = 16, 50.0, 38.0, 10.0, 2.0, 0.6, 24.0

doc = ezdxf.new('R2010', setup=True, units=4)

msp = doc.modelspace()

cos30 = math.cos(math.radians(30))
tan30 = math.tan(math.radians(30))
e = round(s/cos30, 2)
D = round(0.95*s, 2)
x_edge = (e/2 - D/2) * tan30
x_flat = (s/2 - D/2) * tan30
setup_dim_style(doc)
doc.layers.add(name='Main', color=7, lineweight=50)
doc.layers.add(name='Thread', color=4, lineweight=25)
doc.layers.add(name='Measure', color=1, lineweight=25)
doc.layers.add(name='Axis', color=6, lineweight=25)
msp.add_line((x_edge, e/2), (k, e/2), dxfattribs={'layer': 'Main'})
msp.add_line((x_edge, -e/2), (k, -e/2), dxfattribs={'layer': 'Main'})
msp.add_line((k, e/2), (k, -e/2), dxfattribs={'layer': 'Main'})
msp.add_line((0, D/2), (0, -D/2), dxfattribs={'layer': 'Main'})
msp.add_line((x_edge, e/4), (k, e/4), dxfattribs={'layer': 'Main'})
msp.add_line((x_edge, -e/4), (k, -e/4), dxfattribs={'layer': 'Main'})
add_arc_3p_bulge(msp, (x_edge, e/4), (0, 0), (x_edge, -e/4))
add_arc_3p_bulge(msp, (x_edge, e/2), (x_flat, (e/2+e/4)/2 + 0.1), (x_edge, e/4))
add_arc_3p_bulge(msp, (x_edge, -e/2), (x_flat, -(e/2+e/4)/2 - 0.1), (x_edge, -e/4))
msp.add_line((0, D/2), (x_edge, e/2), dxfattribs={'layer': 'Main'})
msp.add_line((0, -D/2), (x_edge, -e/2), dxfattribs={'layer': 'Main'})
msp.add_line((k+r, d/2), (k+l-c, d/2), dxfattribs={'layer': 'Main'})
msp.add_line((k+r, -d/2), (k+l-c, -d/2), dxfattribs={'layer': 'Main'})
msp.add_line((k+l-c, d/2), (k+l, d/2-c), dxfattribs={'layer': 'Main'})
msp.add_line((k+l-c, -d/2), (k+l, -(d/2-c)), dxfattribs={'layer': 'Main'})
msp.add_line((k+l, d/2-c), (k+l, -(d/2-c)), dxfattribs={'layer': 'Main'})
msp.add_line((k+l-c, d/2), (k+l-c, -d/2), dxfattribs={'layer': 'Main'})
msp.add_line((k+l-b, d/2), (k+l-b, -d/2), dxfattribs={'layer': 'Main'})
x_tr_end = (k+l-c) + (d/2 - d*0.42)
msp.add_line((k+l-b, d*0.42), (x_tr_end, d*0.42), dxfattribs={'layer': 'Thread'})
msp.add_line((k+l-b, -d*0.42), (x_tr_end, -d*0.42), dxfattribs={'layer': 'Thread'})
msp.add_arc((k + r, d/2 + r), radius=r, start_angle=180, end_angle=270, dxfattribs={'layer': 'Main'})
msp.add_arc((k + r, -(d/2 + r)), radius=r, start_angle=90, end_angle=180, dxfattribs={'layer': 'Main'})
msp.add_line((-5, 0), (k + l + 5, 0), dxfattribs={'linetype': 'CENTER', 'ltscale': 1.5, 'layer': 'Axis'})
cx = k + l + 60
hex_pts = [(cx + e/2*math.cos(math.radians(90+i*60)), e/2*math.sin(math.radians(90+i*60))) for i in range(6)]
msp.add_lwpolyline(hex_pts, dxfattribs={'layer': 'Main'}).closed = True
msp.add_circle((cx, 0), D/2, dxfattribs={'layer': 'Main'})
msp.add_line((cx - e/2 - 5, 0), (cx + e/2 + 5, 0), dxfattribs={'linetype': 'CENTER','layer': 'Axis'})
msp.add_line((cx, -e/2 - 5), (cx, e/2 + 5), dxfattribs={'linetype': 'CENTER', 'layer': 'Axis'})
msp.add_linear_dim(base=(k+l/2, -e/2-15), p1=(0, d/2), p2=(k+l, d/2), text='', dimstyle='BOLT_STYLE').render()
msp.add_linear_dim(base=(k+l-b/2, -e/2-7.5), p1=(k+l-b, -d/2), p2=(k+l, -d/2), text='', dimstyle='BOLT_STYLE').render()
msp.add_linear_dim(base=(k/2, -e/2-7.5), p1=(0, -e/2), p2=(k, -e/2), text='', dimstyle='BOLT_STYLE').render()
msp.add_linear_dim(base=(k+l+7.5, 0), p1=(k+l-c, -d/2), p2=(k+l-c, d/2), text='M16', angle=90, dimstyle='BOLT_STYLE').render()
msp.add_linear_dim(base=(cx+e/2+7.5, 0), p1=(cx, -e/2), p2=(cx, e/2), text='', angle=90, dimstyle='BOLT_STYLE').render()
msp.add_linear_dim(base=(cx, e/2+7.5), p1=(cx-s/2, 0), p2=(cx+s/2, 0), text='', dimstyle='BOLT_STYLE').render()
msp.add_linear_dim(base=(cx-s/2-7.5, 0), p1=(cx, -D/2), p2=(cx, D/2), text='⌀22.8'.replace('.', ','), angle=90, dimstyle='BOLT_STYLE').render()
msp.add_linear_dim(base=(k+l+10, d/2+7.5), p1=(k+l-c, d/2), p2=(k+l, d/2), text='2.0x45°'.replace('.', ','), dimstyle='CHAMFER_STYLE', override={'dimfit': 6, 'dimtix': 0, 'dimtoh': 1, 'dimjust': 2}).render()
msp.add_angular_dim_2l(base=(0, e/2+7.5), line1=((0, D/2), (0, D/2+0.01)), line2=((0, D/2), (x_edge, e/2)), dimstyle='EZ_CURVED', override={'dimasz': 2.5, 'dimlfac': 1, 'dimtxt': 2.5,  'dimtad': 0, 'dimtvp': 0, 'dimdle': 0, 'dimblk': 'EZ_ARROW_FILLED'}).render()
sin45 = math.sin(math.radians(45))
anchor_r = (k + r * (1 - sin45), d/2 + r * (1 - sin45))
add_shelf_leader(msp, anchor_r, 'R0,6')
doc.saveas('reproduced_20260201-005215-1.dxf')