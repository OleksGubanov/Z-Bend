"""Run on a 1.4 example, with either placement of the manual controls."""
import json
from pathlib import Path
import runpy
import bpy

assert bpy.app.version[:2]==(5,3)
obj=bpy.context.object
m=obj.modifiers[0]
tree=m.node_group
ids=json.loads(tree['Z_Bend_public_socket_ids'])
script=Path(__file__).resolve().parents[1]/'tools'/'update_transit_controls.py'
def value(k):return getattr(m.properties.inputs,ids[k])
def item(k):
    return next(i for i in tree.interface.items_tree if i.identifier==ids[k])
def snapshot():
    obj.update_tag()
    dg=bpy.context.evaluated_depsgraph_get()
    dg.update()
    mesh=obj.evaluated_get(dg).data
    assert not list(m.node_warnings)
    return ([tuple(p.co) for p in mesh.vertices],
            [tuple(p.vertices) for p in mesh.polygons],
            [tuple(p.uv) for p in mesh.uv_layers.active.data])

# Use both sides outside the soft range, without hitting a protective boundary.
value('transit_mode').value='Manual'
for side,s in [('start',25.),('end',200.)]:
    value('thickness_'+side+'_cuts').value=(.85,1.05)
    value('thickness_'+side+'_angles').value=(0.,0.)
    value('thickness_'+side+'_scale').value=s
before=snapshot()
original=(len(tree.nodes),len(tree.links),len(obj.modifiers),tree.users)
for _ in range(2):
    runpy.run_path(str(script),run_name='__main__')
    assert m.node_group==tree
    assert (len(tree.nodes),len(tree.links),len(obj.modifiers),tree.users)==original
    assert ids==json.loads(tree['Z_Bend_public_socket_ids'])
    assert value('transit_mode').value=='Manual'
    for side,s in [('start',25.),('end',200.)]:
        k='thickness_'+side+'_scale'
        assert item(k).parent.parent==item('thickness_compensation').parent
        assert item(k).min_value==50. and item(k).max_value==150.
        assert value(k).value==s
    assert before==snapshot()
print("PASS: live update and second run preserve the graph, values, geometry and UVs.")
