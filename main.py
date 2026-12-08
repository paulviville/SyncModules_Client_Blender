"""
Blender client of SyncModules_Server: shows the modules of an instance in the current scene.

Run it from the text editor of a .blend file saved in this folder. The controls are in the SyncModules tab
of the 3D view sidebar ( N key ). Or, from the Python console:
`bpy.app.driver_namespace[ "stop" ]( )`, `bpy.app.driver_namespace[ "start" ]( )`.
"""

import logging
import sys
from pathlib import Path

import bpy

client_path = Path( bpy.data.filepath ).parent

### site-packages: websockets, see README.md
for path in ( client_path / "site-packages", client_path ):
	if str( path ) not in sys.path:
		sys.path.insert( 0, str( path ) )

import ConnectionPanel
from ClientManager import ClientManager
from SyncModulesTUI_Blender import GUIRegistry
from SyncModulesViews_Blender import ViewsRegistry

URL = "ws://130.79.90.188"
PORT = 3000
UPDATE_INTERVAL = 1 / 60 ### seconds

logger = logging.getLogger( "SyncModules" )


class BlenderClient:
	"""
	ClientManager, the views and the GUIs of its modules, updated by a Blender timer: the Blender API can only
	be used from the main thread.
	"""

	def __init__ ( self ):
		self._clientManager = ClientManager( )
		self._viewsRegistry = None
		self._guiRegistry = None
		self._connected = False ### when last updated
		self._timer = self._update ### kept: Blender finds timers by identity, self._update is a new object each time

		ConnectionPanel.register( )
		self._clientManager.setInstanceCallbacks(
			onInstancesList=lambda instancesList: ConnectionPanel.redraw( ),
			onInstanceChange=lambda instanceUUID: ConnectionPanel.redraw( )
		)

	@property
	def clientManager ( self ) -> ClientManager:
		return self._clientManager

	@property
	def viewsRegistry ( self ) -> ViewsRegistry:
		"""
		:return: None when stopped
		"""
		return self._viewsRegistry

	@property
	def guiRegistry ( self ) -> GUIRegistry:
		"""
		:return: None when stopped
		"""
		return self._guiRegistry

	def start ( self, url: str=URL, port: int=PORT ) -> None:
		"""
		Connects and joins the default instance, stopping first if already started.

		:param url: ws:// or wss://, without port
		:param port: server port
		"""
		self.stop( )

		self._viewsRegistry = ViewsRegistry( self._clientManager.modulesRegistry )
		self._guiRegistry = GUIRegistry( self._clientManager.modulesRegistry, self._viewsRegistry )
		ConnectionPanel.setServer( url, port )
		self._clientManager.connect( url, port )
		bpy.app.timers.register( self._timer )

	def stop ( self ) -> None:
		"""
		Disconnects and removes the views and the GUIs.
		"""
		if self._viewsRegistry is None:
			return

		if bpy.app.timers.is_registered( self._timer ):
			bpy.app.timers.unregister( self._timer )

		self._clientManager.disconnect( 1 )
		self._clientManager.update( ) ### applies the disconnection: drops the modules
		self._guiRegistry.delete( )
		self._guiRegistry = None
		self._viewsRegistry.delete( )
		self._viewsRegistry = None
		ConnectionPanel.redraw( )

	def _update ( self ) -> float:
		"""
		Timer: applies the received messages. An exception would end the timer, it is logged instead.

		:return: seconds before the next call
		"""
		try:
			self._clientManager.update( )
		except Exception:
			logger.exception( "BlenderClient - update failed" )

		if self._clientManager.connected != self._connected:
			self._connected = self._clientManager.connected
			ConnectionPanel.redraw( )
		return UPDATE_INTERVAL


if __name__ == "__main__":
	logging.basicConfig( level=logging.INFO )

	### client of a previous run of this script
	if "stop" in bpy.app.driver_namespace:
		bpy.app.driver_namespace[ "stop" ]( )

	client = BlenderClient( )
	bpy.app.driver_namespace[ "client" ] = client
	bpy.app.driver_namespace[ "start" ] = client.start
	bpy.app.driver_namespace[ "stop" ] = client.stop

	client.start( )
