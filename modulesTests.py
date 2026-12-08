"""
Modules and views without network: adds some modules and shows them. Run from the text editor of a
.blend file saved in this folder, running it again uses the current version of the files.

`registry` and `viewsregistry` are in `bpy.app.driver_namespace`.
"""

import sys
from pathlib import Path

import bpy

client_path = Path( bpy.data.filepath ).parent

if str( client_path ) not in sys.path:
	sys.path.insert( 0, str( client_path ) )

### views of a previous run
if "viewsregistry" in bpy.app.driver_namespace:
	bpy.app.driver_namespace[ "viewsregistry" ].delete( )

### imported again, in the right order
for name in [ *sys.modules ]:
	if name.split( "." )[ 0 ] in ( "SyncModulesPython", "SyncModulesViews_Blender" ):
		del sys.modules[ name ]

from SyncModulesPython import ModulesRegistry
from SyncModulesViews_Blender import ViewsRegistry

registry = ModulesRegistry( print )
viewsregistry = ViewsRegistry( registry )

bpy.app.driver_namespace[ "registry" ] = registry
bpy.app.driver_namespace[ "viewsregistry" ] = viewsregistry

camera = registry.addModule( "CameraModule", sync=True )
camera.updateTransform( { "translation": [ 0, 1, 5 ] }, True )
camera.updateCamera( { "fov": 60, "far": 100 }, True )

line = registry.addModule( "LineModule", sync=True )
line.updateLine( { "origin": [ -3, 0, 0 ], "end": [ 3, 0, 0 ] }, True )

parent = registry.addModule( "ObjectModule", sync=True )
parent.updateTransform( { "translation": [ 0, 1, 0 ] }, True )

types = registry.addModule( "OPrimitiveModule", sync=True ).primitiveTypes
for i, primitive in enumerate( ( types.Cube, types.Cone, types.Cylinder, types.Capsule, types.Quad ) ):
	module = registry.addModule( "OPrimitiveModule", sync=True )
	module.setPrimitive( primitive, True )
	module.setColor( [ i / 4, 0.5, 1 - i / 4, 1 ], True )
	module.updateTransform( { "translation": [ 1.5 * ( i - 2 ), 0.5, 0 ] }, True )
	parent.addChildren( [ module.UUID ], True )
