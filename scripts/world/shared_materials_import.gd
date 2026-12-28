@tool
extends EditorScenePostImport
## Runs when a .glb is imported: surfaces whose material name matches a file in
## assets/materials/ use that shared material, so editing one file updates every model.
func _post_import(scene: Node) -> Object:
	_visit(scene)
	return scene

func _visit(node: Node) -> void:
	if node is MeshInstance3D and node.mesh:
		for i in node.mesh.get_surface_count():
			var material: Material = node.mesh.surface_get_material(i)
			if material:
				var path := "res://assets/materials/%s.tres" % material.resource_name
				if ResourceLoader.exists(path):
					node.mesh.surface_set_material(i, load(path))
	for child in node.get_children():
		_visit(child)
