"""
Connection panel of the client, in the SyncModules tab of the 3D view sidebar: server, connect and
disconnect buttons, instances.

Registered once and never unregistered, it uses the client of the last run of main.py.
"""

import bpy
from bpy.props import IntProperty, StringProperty

from SyncModulesTUI_Blender import GUICore


def getClient ( ):
	"""
	:return: BlenderClient of the last run of main.py, None if none
	"""
	return bpy.app.driver_namespace.get( "client" )


class ConnectOperator ( bpy.types.Operator ):
	"""Connect to the server and show its modules"""

	bl_idname = "syncmodules.connect"
	bl_label = "Connect"

	@classmethod
	def poll ( cls, context ) -> bool:
		return getClient( ) is not None

	def execute ( self, context ) -> set:
		windowManager = context.window_manager
		getClient( ).start( windowManager.syncModulesURL, windowManager.syncModulesPort )
		return { "FINISHED" }


class DisconnectOperator ( bpy.types.Operator ):
	"""Disconnect from the server and remove the views"""

	bl_idname = "syncmodules.disconnect"
	bl_label = "Disconnect"

	@classmethod
	def poll ( cls, context ) -> bool:
		return getClient( ) is not None

	def execute ( self, context ) -> set:
		getClient( ).stop( )
		return { "FINISHED" }


class JoinInstanceOperator ( bpy.types.Operator ):
	"""Join this instance, leaving the current one"""

	bl_idname = "syncmodules.join_instance"
	bl_label = "Join instance"

	instanceUUID: StringProperty( )

	def execute ( self, context ) -> set:
		getClient( ).clientManager.joinInstance( self.instanceUUID )
		return { "FINISHED" }


class AddInstanceOperator ( bpy.types.Operator ):
	"""Add an instance on the server"""

	bl_idname = "syncmodules.add_instance"
	bl_label = "New instance"

	def execute ( self, context ) -> set:
		getClient( ).clientManager.addInstance( )
		return { "FINISHED" }


class InstanceMenu ( bpy.types.Menu ):
	"""Join another instance"""

	bl_idname = "SYNCMODULES_MT_instance"
	bl_label = "Instance"

	def draw ( self, context ) -> None:
		for instanceUUID in getClient( ).clientManager.instancesList:
			self.layout.operator( JoinInstanceOperator.bl_idname, text=instanceUUID ).instanceUUID = instanceUUID
		self.layout.separator( )
		self.layout.operator( AddInstanceOperator.bl_idname, icon="ADD" )


class ConnectionPanel ( bpy.types.Panel ):
	"""
	Server, connection and instance.
	"""

	bl_idname = "SYNCMODULES_PT_connection"
	bl_label = "Connection"
	bl_space_type = "VIEW_3D"
	bl_region_type = "UI"
	bl_category = "SyncModules"
	bl_order = 0

	@classmethod
	def poll ( cls, context ) -> bool:
		return getClient( ) is not None

	def draw ( self, context ) -> None:
		clientManager = getClient( ).clientManager
		started = getClient( ).viewsRegistry is not None
		connected = started and clientManager.connected

		column = self.layout.column( )
		column.use_property_split = True
		column.use_property_decorate = False
		column.enabled = not connected
		column.prop( context.window_manager, "syncModulesURL" )
		column.prop( context.window_manager, "syncModulesPort" )

		if not connected:
			self.layout.operator( ConnectOperator.bl_idname, icon="LINKED" )
		if started:
			self.layout.operator( DisconnectOperator.bl_idname, icon="UNLINKED" )

		if connected:
			self.layout.menu( InstanceMenu.bl_idname, text=f"instance: { clientManager.instanceUUID or 'none' }" )
		else:
			self.layout.label( text="Not connected", icon="INFO" )


_classes = [ ConnectOperator, DisconnectOperator, JoinInstanceOperator, AddInstanceOperator, InstanceMenu, ConnectionPanel ]


def register ( ) -> None:
	"""
	Registers the classes in Blender, the first time only.
	"""
	if hasattr( bpy.types.WindowManager, "syncModulesURL" ):
		return

	bpy.types.WindowManager.syncModulesURL = StringProperty( name="url", description="ws:// or wss://, without port", options={ "SKIP_SAVE" } )
	bpy.types.WindowManager.syncModulesPort = IntProperty( name="port", min=1, max=65535, default=3000, options={ "SKIP_SAVE" } )

	for Class in _classes:
		bpy.utils.register_class( Class )


def setServer ( url: str, port: int ) -> None:
	"""
	Server shown by the panel.

	:param url: ws:// or wss://, without port
	:param port: server port
	"""
	bpy.data.window_managers[ 0 ].syncModulesURL = url
	bpy.data.window_managers[ 0 ].syncModulesPort = port
	redraw( )


def redraw ( ) -> None:
	"""
	To call when the state of the connection changes.
	"""
	GUICore.redraw( )
