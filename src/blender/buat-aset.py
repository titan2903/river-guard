"""Bangun aset 3D sederhana RIVER-GUARD dan ekspor ke .glb (rencana cadangan bpy, proposal §4.9).

Jalankan (headless):
    blender -b --factory-startup -P src/blender/buat-aset.py -- src/scene3d/public/models

Satuan meter. Titik asal tiap model di dasar (tanah). Blender Z-atas; eksporter glTF
mengubahnya ke Y-atas, sehingga sumbu X Blender = X scene dan -Y Blender = Z scene.
Ukuran mengikuti konstanta di src/scene3d/src/Scene.jsx (saluran lebar 1,6 m, kolam KP4 dalam 2,5 m).
tangki.glb kini hanya dipakai bejana jar-test S11 (skala 0,35).
"""
import os
import sys

import bpy

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "."
os.makedirs(OUT, exist_ok=True)

_mats = {}


def mat(name, rgb, metal=0.0, rough=0.6):
    if name not in _mats:
        m = bpy.data.materials.new(name)
        b = m.node_tree.nodes["Principled BSDF"] if m.use_nodes else None
        if b is None:
            m.use_nodes = True
            b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*rgb, 1)
        b.inputs["Metallic"].default_value = metal
        b.inputs["Roughness"].default_value = rough
        _mats[name] = m
    return _mats[name]


def done(obj, name, material):
    obj.name = name
    obj.data.materials.append(material)
    return obj


def box(name, size, loc, material):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return done(o, name, material)


def cyl(name, r, depth, loc, material, rot=(0, 0, 0), verts=32, fill="NGON"):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts, end_fill_type=fill)
    return done(bpy.context.object, name, material)


def reset():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()


def export(fname):
    path = os.path.join(OUT, fname)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True)
    assert os.path.getsize(path) > 0, path
    print("diekspor:", path)


BAJA = (0.45, 0.5, 0.55)
BETON = (0.62, 0.62, 0.6)
KUNING = (0.88, 0.63, 0.19)
BIRU = (0.3, 0.55, 0.84)
GELAP = (0.15, 0.17, 0.2)
PUTIH = (0.92, 0.92, 0.9)
MERAH = (0.75, 0.12, 0.1)


def gerbang():
    # Rangka 1,8 x 1,8 m di atas saluran + daun pintu "daun" (scene memutarnya 90° melintang saluran lalu menaikkan = buka / menurunkan = tutup).
    reset()
    for i, (x, y) in enumerate([(-0.85, -0.85), (0.85, -0.85), (-0.85, 0.85), (0.85, 0.85)]):
        box(f"tiang{i}", (0.1, 0.1, 1.8), (x, y, 0.9), mat("baja", BAJA, 0.6, 0.4))
    box("balok", (1.8, 1.8, 0.12), (0, 0, 1.86), mat("baja", BAJA, 0.6, 0.4))
    box("aktuator", (0.5, 0.4, 0.4), (0, 0, 2.12), mat("aktuator", GELAP))
    cyl("poros", 0.04, 1.3, (0, 0, 1.25), mat("baja", BAJA, 0.6, 0.4))
    d = box("daun", (1.5, 0.08, 1.0), (0, 0, 0.55), mat("daun", KUNING, 0.2, 0.5))
    assert abs(d.location.z - 0.55) < 1e-6  # titik asal di pusat daun -> rotasi di sumbu porosnya
    export("gerbang.glb")


def tangki():
    # Bejana jar-test S11 terbuka (atas tanpa tutup) agar permukaan air terlihat dari atas.
    reset()
    m = mat("beton", BETON, 0, 0.9)
    shell = cyl("dinding", 3.2, 5.6, (0, 0, 2.8), m, verts=64, fill="NOTHING")
    mod = shell.modifiers.new("tebal", "SOLIDIFY")
    mod.thickness = 0.2
    mod.offset = -1
    cyl("dasar", 3.2, 0.2, (0, 0, -0.1), m, verts=64)
    bpy.ops.mesh.primitive_torus_add(major_radius=3.1, minor_radius=0.12, location=(0, 0, 5.6))
    done(bpy.context.object, "bibir", mat("baja", BAJA, 0.6, 0.4))
    for i in range(12):  # tangga sisi depan
        box(f"anak-tangga{i}", (0.6, 0.05, 0.05), (0, -3.3, 0.4 + i * 0.45), mat("baja", BAJA, 0.6, 0.4))
    for x in (-0.3, 0.3):
        box("rel-tangga", (0.05, 0.05, 5.8), (x, -3.3, 2.9), mat("baja", BAJA, 0.6, 0.4))
    export("tangki.glb")


def titik_ukur():
    # Tiang di tepi saluran; lengan menjulur ke tengah saluran (-Y Blender = +Z scene) membawa probe + kamera.
    reset()
    m = mat("tiang", BIRU, 0.3, 0.5)
    box("tiang", (0.15, 0.15, 2.4), (0, 0, 1.2), m)
    box("lengan", (0.1, 1.2, 0.1), (0, -0.55, 2.3), m)
    cyl("probe", 0.04, 1.7, (0, -1.05, 1.4), mat("probe", GELAP))
    box("kamera", (0.2, 0.25, 0.15), (0, -0.9, 2.17), mat("kamera", GELAP))
    box("panel", (0.4, 0.15, 0.5), (0, 0.15, 1.3), mat("panel", (0.85, 0.85, 0.82)))
    export("titik-ukur.glb")


def pompa():
    # Pompa dosing; bola "lampu" diwarnai scene sesuai status ON/off.
    reset()
    box("alas", (1.2, 0.8, 0.1), (0, 0, 0.05), mat("baja", BAJA, 0.6, 0.4))
    cyl("motor", 0.22, 0.6, (-0.2, 0, 0.4), mat("motor", BIRU, 0.3, 0.5), rot=(0, 1.5708, 0))
    cyl("kepala", 0.28, 0.25, (0.3, 0, 0.4), mat("kepala", GELAP), rot=(0, 1.5708, 0))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08, location=(-0.2, 0, 0.72))
    done(bpy.context.object, "lampu", mat("lampu", (0.35, 0.36, 0.39)))
    export("pompa.glb")


def silo_kapur():
    # Silo kapur Ca(OH)2 di tepi KP1: badan silinder di atas 4 kaki, corong bawah ke tangki pelarut (slurry).
    reset()
    m = mat("silo", PUTIH, 0.2, 0.5)
    for i, (x, y) in enumerate([(-0.9, -0.9), (0.9, -0.9), (-0.9, 0.9), (0.9, 0.9)]):
        box(f"kaki{i}", (0.12, 0.12, 2.6), (x, y, 1.3), mat("baja", BAJA, 0.6, 0.4))
    cyl("badan", 1.2, 3.5, (0, 0, 4.35), m, verts=48)
    bpy.ops.mesh.primitive_cone_add(radius1=0.15, radius2=1.2, depth=1.2, location=(0, 0, 2.0), vertices=48)
    done(bpy.context.object, "corong", m)
    cyl("tutup", 1.25, 0.1, (0, 0, 6.15), mat("baja", BAJA, 0.6, 0.4), verts=48)
    cyl("pelarut", 0.6, 0.9, (1.8, 0, 0.45), mat("pelarut", BIRU, 0.3, 0.5), verts=32)
    export("silo-kapur.glb")


def rambu_duga():
    # Rambu duga (papan skala) 0-2,5 m, titik asal = angka 0 (dasar KP4). Pola E: blok merah 0,1 m bergantian kiri,
    # garis hitam penuh tiap 0,5 m, agar garis air terbaca kamera S. Muka papan menghadap +X (ke kamera S).
    reset()
    box("tiang", (0.1, 0.1, 3.0), (-0.06, 0, 1.5), mat("baja", BAJA, 0.6, 0.4))
    box("papan", (0.02, 0.25, 2.5), (0, 0, 1.25), mat("papan", PUTIH, 0, 0.8))
    for i in range(0, 25, 2):
        box(f"skala{i}", (0.01, 0.12, 0.1), (0.015, 0.06, 0.05 + i * 0.1), mat("skala", MERAH, 0, 0.8))
    for i in range(6):
        box(f"meter{i}", (0.012, 0.25, 0.025), (0.016, 0, min(2.4875, max(0.0125, i * 0.5))), mat("garis", GELAP, 0, 0.8))
    export("rambu-duga.glb")


for f in (gerbang, tangki, titik_ukur, pompa, silo_kapur, rambu_duga):
    f()
