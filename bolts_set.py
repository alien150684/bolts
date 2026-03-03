import cadquery as cq
from cadquery import exporters
import ezdxf
from ezdxf.math import Vec2
import math 
import os
import pandas as pd
import python_minifier
import time
 

# 1. Данные
df = pd.read_csv('bolts_sizes.csv', sep=';')

# Вспомогательный код, который будет в начале каждого генерируемого файла
helper_code = """import ezdxf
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

"""

for index, row in df.iterrows():
    # Список-сборщик строк кода конкретного типоразмера
    python_code = [helper_code]
    
    # Записываем значения переменных для конретного болта
    d, l, b, k, c, r, s = row['d'].astype(int), row['l'], row['b'], row['k'], row['c'], row['r'], row['s']
    python_code.append(f"d, l, b, k, c, r, s = {d}, {l}, {b}, {k}, {c}, {r}, {s}\n")

    # Каталог для записи
    timestr = time.strftime('%Y%m%d-%H%M%S-') + str(index)
    output_dir = f"./bolt_M{d}" 
    if not os.path.exists(output_dir): os.makedirs(output_dir)
    
    # Инициализация DXF
    doc = ezdxf.new('R2010', setup=True, units=4)
    msp = doc.modelspace()
    python_code.append(f"doc = ezdxf.new('R2010', setup=True, units=4)\n")
    python_code.append(f"msp = doc.modelspace()\n")
    
    # Чтобы exec() работал правильно, создадим словарь окружения
    # В нем должны быть все функции и объекты, нужные для рисования
    context = {"doc": doc, "msp": msp, 
               "d": d, "l": l, "b": b, "k": k, "c": c, "r": r, "s": s}

    # Выполняем helper_code в контексте, чтобы функции стали доступны
    exec(helper_code, context)

    # Функция выполняет строку кода и сохраняет её в список
    # При таком подходе не нужно дублировать код
    def run(cmd):
        exec(cmd, context)
        python_code.append(cmd)

    # --- Вспомогательные параметры ---
    # Для генерации 2D чертежа в рамках отдельных скриптов
    run("cos30 = math.cos(math.radians(30))")
    run("tan30 = math.tan(math.radians(30))")
    run("e = round(s/cos30, 2)")
    run("D = round(0.95*s, 2)")
    run("x_edge = (e/2 - D/2) * tan30")
    run("x_flat = (s/2 - D/2) * tan30")

    # Для генерации 3D модели
    tan30 = math.tan(math.radians(30))
    cos30 = math.cos(math.radians(30))
    e = round(s/cos30, 2)
    D = round(0.95*s, 2)
    x_edge = (e/2 - D/2) * tan30

    # --- 2D ЧЕРТЁЖ ---
    # Стили размеров
    run("setup_dim_style(doc)")
    
    # Слои
    run("doc.layers.add(name='Main', color=7, lineweight=50)")
    run("doc.layers.add(name='Thread', color=4, lineweight=25)")
    run("doc.layers.add(name='Measure', color=1, lineweight=25)")
    run("doc.layers.add(name='Axis', color=6, lineweight=25)")

    # --- ГЛАВНЫЙ ВИД ---   
    # Головка

    run("msp.add_line((x_edge, e/2), (k, e/2), dxfattribs={'layer': 'Main'})")
    run("msp.add_line((x_edge, -e/2), (k, -e/2), dxfattribs={'layer': 'Main'})")
    run("msp.add_line((k, e/2), (k, -e/2), dxfattribs={'layer': 'Main'})")
    run("msp.add_line((0, D/2), (0, -D/2), dxfattribs={'layer': 'Main'})")
    run("msp.add_line((x_edge, e/4), (k, e/4), dxfattribs={'layer': 'Main'})")
    run("msp.add_line((x_edge, -e/4), (k, -e/4), dxfattribs={'layer': 'Main'})")

    # Дуги: Ry (центральная) и Rx (боковые)
    run("add_arc_3p_bulge(msp, (x_edge, e/4), (0, 0), (x_edge, -e/4))")
    run("add_arc_3p_bulge(msp, (x_edge, e/2), (x_flat, (e/2+e/4)/2 + 0.1), (x_edge, e/4))")
    run("add_arc_3p_bulge(msp, (x_edge, -e/2), (x_flat, -(e/2+e/4)/2 - 0.1), (x_edge, -e/4))")

    # Фаска головки
    run("msp.add_line((0, D/2), (x_edge, e/2), dxfattribs={'layer': 'Main'})")
    run("msp.add_line((0, -D/2), (x_edge, -e/2), dxfattribs={'layer': 'Main'})")
    
    # Стержень: от галтели r до фаски c
    run("msp.add_line((k+r, d/2), (k+l-c, d/2), dxfattribs={'layer': 'Main'})")
    run("msp.add_line((k+r, -d/2), (k+l-c, -d/2), dxfattribs={'layer': 'Main'})")
    
    # Фаска стержня
    run("msp.add_line((k+l-c, d/2), (k+l, d/2-c), dxfattribs={'layer': 'Main'})")
    run("msp.add_line((k+l-c, -d/2), (k+l, -(d/2-c)), dxfattribs={'layer': 'Main'})")
    run("msp.add_line((k+l, d/2-c), (k+l, -(d/2-c)), dxfattribs={'layer': 'Main'})")
    run("msp.add_line((k+l-c, d/2), (k+l-c, -d/2), dxfattribs={'layer': 'Main'})")
    
    # Резьба
    run("msp.add_line((k+l-b, d/2), (k+l-b, -d/2), dxfattribs={'layer': 'Main'})") 
    run("x_tr_end = (k+l-c) + (d/2 - d*0.42)")
    run("msp.add_line((k+l-b, d*0.42), (x_tr_end, d*0.42), dxfattribs={'layer': 'Thread'})")
    run("msp.add_line((k+l-b, -d*0.42), (x_tr_end, -d*0.42), dxfattribs={'layer': 'Thread'})")

    # Галтель r
    run("msp.add_arc((k + r, d/2 + r), radius=r, start_angle=180, end_angle=270, dxfattribs={'layer': 'Main'})")
    run("msp.add_arc((k + r, -(d/2 + r)), radius=r, start_angle=90, end_angle=180, dxfattribs={'layer': 'Main'})")
    
    # Осевая
    run("msp.add_line((-5, 0), (k + l + 5, 0), dxfattribs={'linetype': 'CENTER', 'ltscale': 1.5, 'layer': 'Axis'})")

    # --- ВИД СЛЕВА ---
    run("cx = k + l + 60")

    # Шестигранник (вершина вверх)
    run("hex_pts = [(cx + e/2*math.cos(math.radians(90+i*60)), e/2*math.sin(math.radians(90+i*60))) for i in range(6)]")
    run("msp.add_lwpolyline(hex_pts, dxfattribs={'layer': 'Main'}).closed = True")
    
    # Круглый торец
    run("msp.add_circle((cx, 0), D/2, dxfattribs={'layer': 'Main'})")
    
    # Осевые
    run("msp.add_line((cx - e/2 - 5, 0), (cx + e/2 + 5, 0), dxfattribs={'linetype': 'CENTER','layer': 'Axis'})")
    run("msp.add_line((cx, -e/2 - 5), (cx, e/2 + 5), dxfattribs={'linetype': 'CENTER', 'layer': 'Axis'})")

    # --- РАЗМЕРЫ ---
    # l (7.5мм от d/2)
    run("msp.add_linear_dim(base=(k+l/2, -e/2-15), p1=(0, d/2), p2=(k+l, d/2), text='', dimstyle='BOLT_STYLE').render()")
    
    # b (7.5мм от d/2, параллельно l)
    run("msp.add_linear_dim(base=(k+l-b/2, -e/2-7.5), p1=(k+l-b, -d/2), p2=(k+l, -d/2), text='', dimstyle='BOLT_STYLE').render()")
    
    # k (7.5мм от -e/2, параллельно b)
    run("msp.add_linear_dim(base=(k/2, -e/2-7.5), p1=(0, -e/2), p2=(k, -e/2), text='', dimstyle='BOLT_STYLE').render()")
    
    # d (вертикально, 7.5мм от (k+l))
    run(f"msp.add_linear_dim(base=(k+l+7.5, 0), p1=(k+l-c, -d/2), p2=(k+l-c, d/2), text='M{d}', angle=90, dimstyle='BOLT_STYLE').render()")
    
    # e (вертикально, 7.5мм от (cx+e/2))
    run("msp.add_linear_dim(base=(cx+e/2+7.5, 0), p1=(cx, -e/2), p2=(cx, e/2), text='', angle=90, dimstyle='BOLT_STYLE').render()")
    
    # s (7.5 мм от e/2, привязка к плоским граням)
    run("msp.add_linear_dim(base=(cx, e/2+7.5), p1=(cx-s/2, 0), p2=(cx+s/2, 0), text='', dimstyle='BOLT_STYLE').render()")
    
    # D (вертикально, 7.5 мм от (cx+e/2))
    run(f"msp.add_linear_dim(base=(cx-s/2-7.5, 0), p1=(cx, -D/2), p2=(cx, D/2), text='⌀{D}'.replace('.', ','), angle=90, dimstyle='BOLT_STYLE').render()")
    
    # Фаска c (выносные линии)
    run(f"msp.add_linear_dim(base=(k+l+10, d/2+7.5), p1=(k+l-c, d/2), p2=(k+l, d/2), text='{c}x45°'.replace('.', ','), dimstyle='CHAMFER_STYLE', override={{'dimfit': 6, 'dimtix': 0, 'dimtoh': 1, 'dimjust': 2}}).render()")

    # Фаска головки 30°
    run("msp.add_angular_dim_2l(base=(0, e/2+7.5), line1=((0, D/2), (0, D/2+0.01)), line2=((0, D/2), (x_edge, e/2)), dimstyle='EZ_CURVED', override={'dimasz': 2.5, 'dimlfac': 1, 'dimtxt': 2.5,  'dimtad': 0, 'dimtvp': 0, 'dimdle': 0, 'dimblk': 'EZ_ARROW_FILLED'}).render()")
    
    # Галтель r (полка с текстом R)
    run("sin45 = math.sin(math.radians(45))")
    run("anchor_r = (k + r * (1 - sin45), d/2 + r * (1 - sin45))")
    run(f"add_shelf_leader(msp, anchor_r, 'R{str(r).replace('.', ',')}')")

    # Сохранение и минификация
    py_path = f"{output_dir}/{timestr}_3.py"
    python_code.append(f"doc.saveas('reproduced_{timestr}.dxf')")
    with open(py_path, "w", encoding="utf-8") as f:
        f.write("\n".join(python_code))

    try:
        minified = python_minifier.minify("\n".join(python_code))
        with open(f"{output_dir}/{timestr}_4.py", "w", encoding="utf-8") as f:
            f.write(minified)
    except: pass

    doc.saveas(f"{output_dir}/{timestr}_1_2D.dxf")

    # --- 3D МОДЕЛЬ --- 
    profile_3d = [(0, 0), (0, D/2), (x_edge, e/2), (k, e/2), (k, d/2), (k+r, d/2), (k+l-c, d/2), (k+l, d/2-c), (k+l, 0)]
    
    # Создаем тело вращения.
    bolt_revolved_raw = cq.Workplane("XZ").moveTo(0,0).polyline(profile_3d).close().revolve(360, (0,0,0), (1,0,0))
    
    # Создаем шестигранную призму для головки
    hex_prism = cq.Workplane("YZ").polygon(6, e).extrude(k)
    head_bounding_cyl = cq.Workplane("YZ").circle(e/2 + 1).extrude(k) 
    shank_only = bolt_revolved_raw.cut(head_bounding_cyl)
    head_hex_faceted = bolt_revolved_raw.intersect(head_bounding_cyl).intersect(hex_prism)
    result_3d = head_hex_faceted.union(shank_only)
    exporters.export(result_3d, f"{output_dir}/{timestr}_2_3D.stp", exportType=cq.exporters.ExportTypes.STEP)
    print(f"Болт M{d} (индекс {index}) готов.")
    print('sleeping 1 secs..')
    time.sleep(1)