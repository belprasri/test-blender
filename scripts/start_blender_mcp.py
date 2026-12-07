"""Launch Blender with the MCP for Blender add-on enabled.

This script is meant to be passed to Blender's --python flag. It enables the
MCP add-on for the current session only (it does not save user preferences) and
lets the add-on start its localhost server on port 9876.

Usage:
    "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe" \
        --python "C:\\blender-test\\scripts\\start_blender_mcp.py"
"""

import os
import sys

import addon_utils
import bpy

ADDON_DIR = os.path.join(
    os.environ.get("APPDATA", ""),
    "Blender Foundation",
    "Blender",
    "5.2",
    "scripts",
    "addons",
)

if ADDON_DIR not in sys.path:
    sys.path.append(ADDON_DIR)

if "blender_mcp" not in bpy.context.preferences.addons:
    addon_utils.enable("blender_mcp", default_set=True)

scene = bpy.context.scene
scene.blendermcp_port = 9876
scene.blendermcp_auto_start_server = True

print("MCP for Blender: enabled, server port", scene.blendermcp_port)
