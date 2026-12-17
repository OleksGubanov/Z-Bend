"""Run in Blender 5.3.x with a Z-Bend 1.4 object active.

Only the local node group's interface changes. All modifiers using this
group share the new controls. This script never applies modifiers or saves.
"""
import json
import bpy


def update_transit_controls():
    obj = bpy.context.object
    if bpy.app.version[:2] != (5, 3) or not obj:
        raise RuntimeError("Select a Z-Bend 1.4 object in Blender 5.3.x.")
    found = []
    for mod in obj.modifiers:
        if mod.type != 'NODES' or not mod.node_group:
            continue
        tree = mod.node_group
        if tree.get("Z_Bend_stage") != "ROOT":
            continue
        if json.loads(tree.get("Z_Bend_BuildReport", "{}")).get("checkpoint") == "1.4-LOCAL":
            if mod == obj.modifiers.active:
                found = [tree]
                break
            if tree not in found:
                found.append(tree)
    if len(found) != 1:
        raise RuntimeError("Make the desired Z-Bend 1.4 modifier active.")
    tree = found[0]
    if not tree.is_editable or tree.library:
        raise RuntimeError("The Z-Bend group must be local and editable.")

    ids = json.loads(tree["Z_Bend_public_socket_ids"])
    sockets = {s.identifier: s for s in tree.interface.items_tree if s.item_type == 'SOCKET'}
    parent = sockets[ids["thickness_compensation"]].parent
    scales = [sockets[ids["thickness_" + arm + "_scale"]] for arm in ("start", "end")]
    panel = scales[0].parent
    mode = sockets[ids["transit_mode"]]
    if (parent.name != "Thickness Compensation" or panel.name != "Manual Transit"
            or mode.parent != parent
            or any(s.subtype != 'PERCENTAGE' or s.parent != panel for s in scales)):
        raise RuntimeError("Unexpected control layout. No changes made.")
    if panel.parent != parent:
        tree.interface.move_to_parent(panel, parent, len(parent.interface_items))
    for s, side in zip(scales, ("start", "end")):
        s.min_value = 50.0
        s.max_value = 150.0
        s.description = (f"Source span before bending, measured from the {side}. Drag from 50% "
                         "to 150% or type another positive percentage. 100% keeps the original width.")
    mode.description = mode.description.replace("Advanced > Manual Transit", "Thickness Compensation > Manual Transit")
    tree.interface_update(bpy.context)
    print(f"{tree.name} updated. Manual Transit in Thickness Compensation, Scale 50% to 150%.")


if __name__ == "__main__":
    update_transit_controls()
