import bpy
import os

# ============================================================
# CONFIGURATION
# ============================================================

SOURCE_FOLDER = r"D:\Extracted\Lego Universe\res\mesh\factionkit2"
SAVE_FOLDER = r"D:\Extracted\Lego Universe\ExtractedModels\Minifigs\FactionKits\ThirdKits_Bulk"

# ============================================================
# NIF IMPORT / CONVERSION
# ============================================================

def convert_nif_files():

    # Verify folders
    if not os.path.isdir(SOURCE_FOLDER):
        print(f"ERROR: Source folder does not exist: {SOURCE_FOLDER}")
        return

    os.makedirs(SAVE_FOLDER, exist_ok=True)

    # Find all NIF files in source folder
    nif_files = [
        f for f in os.listdir(SOURCE_FOLDER)
        if f.lower().endswith(".nif")
    ]

    print(f"Found {len(nif_files)} NIF files.")

    for index, nif_file in enumerate(nif_files, start=1):

        nif_path = os.path.join(SOURCE_FOLDER, nif_file)

        # Output filename
        blend_name = os.path.splitext(nif_file)[0] + ".blend"
        blend_path = os.path.join(SAVE_FOLDER, blend_name)

        print(f"\n[{index}/{len(nif_files)}] Processing: {nif_file}")

        try:
            # Reset Blender scene
            bpy.ops.wm.read_factory_settings(use_empty=True)

            # Import NIF
            bpy.ops.import_scene.nif(
                filepath=nif_path
            )

            # Save as BLEND
            bpy.ops.wm.save_as_mainfile(
                filepath=blend_path
            )

            print(f"SUCCESS: Saved {blend_path}")

        except Exception as e:
            print(f"FAILED: {nif_file}")
            print(f"Error: {e}")

    print("\n================================")
    print("NIF CONVERSION COMPLETE")
    print("================================")


# ============================================================
# RUN
# ============================================================

convert_nif_files()