"""Shrinks the CC0 Poly Haven props: decimate, 512px textures, one GLB each."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
SRC = os.path.join(ROOT, 'pipeline/source/models'); part, parts = int(sys.argv[-2]), int(sys.argv[-1])
BUD = dict(tea_set_01=2600, rubber_boots=1500, tree_stump_01=1500, wicker_basket_01=2200, wine_bottles_01=2200, stone_01=250, potted_plant_04=3000)
SMALL = {'yellow_onion', 'food_apple_01', 'food_pomegranate_01', 'long_life_food', 'wooden_bowl_01', 'wooden_cutting_board', 'brass_pan_01', 'jug_01', 'vintage_electric_kettle', 'wall_clock', 'planter_pot_clay', 'metal_jug'}
for a in sorted(os.listdir(SRC))[part::parts]:
    reset(); bpy.ops.import_scene.gltf(filepath=f'{SRC}/{a}/{a}.gltf')
    obs = [o for o in bpy.data.objects if o.type == 'MESH']; tot = sum(len(p.vertices)-2 for o in obs for p in o.data.polygons)
    bud = BUD.get(a, 700 if a in SMALL else 1400)
    for o in obs:
        if tot > bud: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = bud/tot
    for im in bpy.data.images:
        if im.size[0]: k = 256 if a in SMALL else 512; im.scale(k, k)
    for mt in bpy.data.materials:   # keep colour + normal, drop packed roughness maps
        if mt.node_tree:
            b = next((n for n in mt.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if b:
                for s, v in (('Roughness', .75), ('Metallic', 0)):
                    if b.inputs[s].is_linked: mt.node_tree.links.remove(b.inputs[s].links[0]); b.inputs[s].default_value = v
    p = os.path.join(ROOT, f'assets/models/props/{a}.glb'); os.makedirs(os.path.dirname(p), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=p, export_format='GLB', export_apply=True, export_image_format='JPEG', export_image_quality=85, export_animations=False)
    mn = [min((o.matrix_world@V(c))[i] for o in obs for c in o.bound_box) for i in range(3)]; mx = [max((o.matrix_world@V(c))[i] for o in obs for c in o.bound_box) for i in range(3)]
    print('PROP', a, len(obs), tot, 'size xyz(godot) %.2f %.2f %.2f' % (mx[0]-mn[0], mx[2]-mn[2], mx[1]-mn[1]), 'min %.2f %.2f %.2f' % (mn[0], mn[2], -mx[1]), os.path.getsize(p)//1024, 'KB')
