import bpy
import os
import traceback

# ============================================================
# CONFIGURATION
# ============================================================

SOURCE_FOLDER = r"D:\Extracted\Lego Universe\res\mesh\factionkit2"

SAVE_FOLDER = r"D:\Extracted\Lego Universe\ExtractedModels\Minifigs\FactionKits\ThirdKits_Bulk"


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

    # Remove unused datablocks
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

    nif_files = sorted([
        f for f in os.listdir(SOURCE_FOLDER)
        if f.lower().endswith(".nif")
    ])

    print("================================")
    print(f"Found {len(nif_files)} NIF files.")
    print("================================")

    successful = 0
    failed = 0

    for index, nif_file in enumerate(nif_files, start=1):

        nif_path = os.path.join(SOURCE_FOLDER, nif_file)

        blend_name = os.path.splitext(nif_file)[0] + ".blend"
        blend_path = os.path.join(SAVE_FOLDER, blend_name)

        print(f"\n[{index}/{len(nif_files)}] Processing: {nif_file}")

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