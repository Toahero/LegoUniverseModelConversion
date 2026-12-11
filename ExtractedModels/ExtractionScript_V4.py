
import bpy
import os
import math

# ============================================================
# CONFIGURATION
# ============================================================

SEARCH_FOLDER = r"D:\Extracted\Lego Universe\res\mesh\nexustower\minifig\accessories"
DESTINATION_FOLDER = r"D:\Extracted\Lego Universe\ExtractedModels\Bulk_Extract"

SEARCH_KEYWORD = "MyKeyword"

# 0 = search only the root folder
# 1 = root folder + immediate subfolders
# 2 = root folder + two levels of subfolders, etc.
MAX_RECURSIONS = 3


# ============================================================
# FIND MATCHING NIF FILES
# ============================================================

def find_nif_files(search_folder, keyword, max_recursions):

    matches = []

    search_folder = os.path.abspath(search_folder)

    for root, dirs, files in os.walk(search_folder):

        relative_path = os.path.relpath(root, search_folder)

        if relative_path == ".":
            depth = 0
        else:
            depth = relative_path.count(os.sep) + 1

        # Prevent traversal beyond maximum recursion depth
        if depth >= max_recursions:
            dirs[:] = []

        for filename in files:

            if (
                filename.lower().endswith(".nif")
                and keyword.lower() in filename.lower()
            ):
                matches.append(os.path.join(root, filename))

    return matches


# ============================================================
# IMPORT NIF FILE
# ============================================================

def import_nif(filepath):

    # Import using the Niftools Blender addon
    bpy.ops.import_scene.nif(filepath=filepath)


# ============================================================
# ROTATE IMPORTED OBJECTS
# ============================================================

def rotate_objects(objects):

    rotation = math.radians(90)

    for obj in objects:

        if obj.type == 'MESH':
            obj.rotation_mode = 'XYZ'
            obj.rotation_euler.rotate_axis('X', rotation)


# ============================================================
# UPDATE MATERIALS
# ============================================================

def update_materials(objects):

    for obj in objects:

        if not hasattr(obj.data, "materials"):
            continue

        for material in obj.data.materials:

            if material is None:
                continue

            # Enable nodes if necessary
            material.use_nodes = True

            nodes = material.node_tree.nodes
            links = material.node_tree.links

            # Find Diffuse BSDF node
            diffuse_node = None

            for node in nodes:

                if (
                    node.type == 'BSDF_DIFFUSE'
                    and node.name == "Diffuse BSDF"
                ):
                    diffuse_node = node
                    break

            if diffuse_node is None:
                continue

            # Avoid adding duplicate Color Attribute nodes
            color_attribute_node = None

            for node in nodes:

                if node.type == 'VERTEX_COLOR':
                    color_attribute_node = node
                    break

            if color_attribute_node is None:

                color_attribute_node = nodes.new(
                    type='ShaderNodeVertexColor'
                )

                color_attribute_node.location = (
                    diffuse_node.location.x - 250,
                    diffuse_node.location.y
                )

            # Connect Color Attribute Color output
            # to Diffuse BSDF Color input

            color_output = color_attribute_node.outputs.get("Color")
            color_input = diffuse_node.inputs.get("Color")

            if color_output and color_input:

                # Remove existing connections to the Color input
                for link in list(color_input.links):
                    links.remove(link)

                links.new(color_output, color_input)


# ============================================================
# CLEAR SCENE
# ============================================================

def clear_scene():

    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)

    # Remove orphaned data
    for datablocks in (
        bpy.data.meshes,
        bpy.data.curves,
        bpy.data.materials,
        bpy.data.armatures,
        bpy.data.cameras,
        bpy.data.lights
    ):

        for datablock in list(datablocks):

            if datablock.users == 0:
                datablocks.remove(datablock)


# ============================================================
# SAVE BLEND FILE
# ============================================================

def save_blend(filepath, destination_folder):

    filename = os.path.splitext(os.path.basename(filepath))[0]

    output_path = os.path.join(
        destination_folder,
        filename + ".blend"
    )

    # Avoid overwriting files with the same name
    counter = 1

    while os.path.exists(output_path):

        output_path = os.path.join(
            destination_folder,
            f"{filename}_{counter}.blend"
        )

        counter += 1

    bpy.ops.wm.save_as_mainfile(filepath=output_path)

    print(f"Saved: {output_path}")


# ============================================================
# MAIN PROCESSING
# ============================================================

def main():

    if not os.path.isdir(SEARCH_FOLDER):
        raise ValueError("Search folder does not exist.")

    os.makedirs(DESTINATION_FOLDER, exist_ok=True)

    nif_files = find_nif_files(
        SEARCH_FOLDER,
        SEARCH_KEYWORD,
        MAX_RECURSIONS
    )

    print(f"Found {len(nif_files)} matching NIF files.")

    for index, filepath in enumerate(nif_files, start=1):

        print(
            f"\nProcessing {index}/{len(nif_files)}: "
            f"{filepath}"
        )

        try:

            # Start with an empty scene
            clear_scene()

            # Import NIF
            import_nif(filepath)

            # Capture imported objects
            imported_objects = list(bpy.context.scene.objects)

            if not imported_objects:
                print("No objects imported. Skipping.")
                continue

            # Rotate imported objects
            rotate_objects(imported_objects)

            # Update materials
            update_materials(imported_objects)

            # Save result
            save_blend(filepath, DESTINATION_FOLDER)

        except Exception as error:

            print(f"ERROR processing {filepath}: {error}")

    print("\n================================")
    print("Batch processing complete.")
    print(f"Processed {len(nif_files)} matching files.")
    print("================================")


# ============================================================
# EXECUTE
# ============================================================

main()
