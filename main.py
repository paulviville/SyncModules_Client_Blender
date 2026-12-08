"""
Blender client of SyncModules_Server: shows the modules of an instance in the current scene.

Run it from the text editor of a .blend file saved in this folder. Then, from the Python console:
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

from ClientManager import ClientManager
from SyncModulesViews_Blender import ViewsRegistry

URL = "ws://130.79.90.188"
PORT = 3000
UPDATE_INTERVAL = 1 / 60 ### seconds

logger = logging.getLogger( "SyncModules" )


class BlenderClient:
	"""
	ClientManager and the views of its modules, updated by a Blender timer: the Blender API can only
	be used from the main thread.
	"""

	def __init__ ( self ):
		self._clientManager = ClientManager( )
		self._viewsRegistry = None
		self._timer = self._update ### kept: Blender finds timers by identity, self._update is a new object each time

	@property
	def clientManager ( self ) -> ClientManager:
		return self._clientManager

	@property
	def viewsRegistry ( self ) -> ViewsRegistry:
		"""
		:return: None when stopped
		"""
		return self._viewsRegistry

	def start ( self, url: str=URL, port: int=PORT ) -> None:
		"""
		Connects and joins the default instance, stopping first if already started.

		:param url: ws:// or wss://, without port
		:param port: server port
		"""
		self.stop( )

		self._viewsRegistry = ViewsRegistry( self._clientManager.modulesRegistry )
		self._clientManager.connect( url, port )
		bpy.app.timers.register( self._timer )

	def stop ( self ) -> None:
		"""
		Disconnects and removes the views.
		"""
		if self._viewsRegistry is None:
			return

		if bpy.app.timers.is_registered( self._timer ):
			bpy.app.timers.unregister( self._timer )

		self._clientManager.disconnect( 1 )
		self._clientManager.update( ) ### applies the disconnection: drops the modules
		self._viewsRegistry.delete( )
		self._viewsRegistry = None

	def _update ( self ) -> float:
		"""
		Timer: applies the received messages. An exception would end the timer, it is logged instead.

		:return: seconds before the next call
		"""
		try:
			self._clientManager.update( )
		except Exception:
			logger.exception( "BlenderClient - update failed" )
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
