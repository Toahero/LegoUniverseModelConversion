
import bpy
import os
import traceback

# ============================================================
# CONFIGURATION
# ============================================================

SOURCE_FOLDER = r"D:\Extracted\Lego Universe\res\mesh\minifig\accessories"

SAVE_FOLDER = r"D:\Extracted\Lego Universe\ExtractedModels\Bulk_Extract"

# Only process files containing this string in their name
NAME_FILTER = "FactionKit"

# Maximum recursive directory depth
MAX_DEPTH = 3


# ============================================================
# NIF IMPORTER CHECK
# ============================================================

def check_nif_importer():

    if not hasattr(bpy.ops.import_scene, "nif"):
        print("ERROR: NIF importer is not available!")
        print("Install and enable the NifTools NIF importer.")
        return False

    return True


# ============================================================
# SCENE RESET
# ============================================================

def clear_scene():

    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)

    for datablocks in (
        bpy.data.meshes,
        bpy.data.curves,
        bpy.data.materials,
        bpy.data.cameras,
        bpy.data.lights
    ):
        for datablock in datablocks:
            if datablock.users == 0:
                datablocks.remove(datablock)


# ============================================================
# RECURSIVE NIF SEARCH
# ============================================================

def find_nif_files(source_folder, name_filter="", max_depth=3):

    nif_files = []

    name_filter = name_filter.lower()

    for root, dirs, files in os.walk(source_folder):

        # Calculate current directory depth
        relative_path = os.path.relpath(root, source_folder)

        if relative_path == ".":
            depth = 0
        else:
            depth = relative_path.count(os.sep) + 1

        # Stop recursion beyond maximum depth
        if depth >= max_depth:
            dirs[:] = []

        for filename in files:

            # Check extension
            if not filename.lower().endswith(".nif"):
                continue

            # Check if filename contains requested string
            if name_filter and name_filter not in filename.lower():
                continue

            nif_files.append(os.path.join(root, filename))

    return sorted(nif_files)


# ============================================================
# NIF IMPORT / CONVERSION
# ============================================================

def convert_nif_files():

    if not os.path.isdir(SOURCE_FOLDER):
        print("ERROR: Source folder does not exist:")
        print(SOURCE_FOLDER)
        return

    os.makedirs(SAVE_FOLDER, exist_ok=True)

    if not check_nif_importer():
        return

    # Find matching NIF files recursively
    nif_files = find_nif_files(
        SOURCE_FOLDER,
        NAME_FILTER,
        MAX_DEPTH
    )

    print("================================")
    print(f"Name filter: {NAME_FILTER}")
    print(f"Maximum depth: {MAX_DEPTH}")
    print(f"Found {len(nif_files)} matching NIF files.")
    print("================================")

    successful = 0
    failed = 0

    for index, nif_path in enumerate(nif_files, start=1):

        nif_file = os.path.basename(nif_path)

        output_folder = SAVE_FOLDER

        blend_name = os.path.splitext(nif_file)[0] + ".blend"
        blend_path = os.path.join(output_folder, blend_name)

        print(f"\n[{index}/{len(nif_files)}] Processing: {nif_path}")

        try:

            # Clear previous imported model
            clear_scene()

            # Import NIF
            result = bpy.ops.import_scene.nif(
                filepath=nif_path
            )

            if 'FINISHED' not in result:
                raise RuntimeError(f"NIF importer returned: {result}")

            # Save BLEND
            bpy.ops.wm.save_as_mainfile(
                filepath=blend_path
            )

            if not os.path.isfile(blend_path):
                raise RuntimeError("BLEND file was not created.")

            print(f"SUCCESS: {blend_path}")
            successful += 1

        except Exception as e:

            print(f"FAILED: {nif_file}")
            print(f"Error: {e}")
            traceback.print_exc()

            failed += 1

    print("\n================================")
    print("NIF CONVERSION COMPLETE")
    print("================================")
    print(f"Total files: {len(nif_files)}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print("================================")


# ============================================================
# RUN
# ============================================================

convert_nif_files()
