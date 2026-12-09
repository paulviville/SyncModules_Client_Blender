# SyncModules - Blender client

Shows the modules of a SyncModules_Server instance in Blender.

| File | Role |
|---|---|
| `main.py` | the client: connection, views, panels, Blender timer |
| `ConnectionPanel.py` | connection panel: server, connect, disconnect, instances |
| `ClientManager.py`, `ClientNetwork.py` | network, copied from SyncModulesPython_Client |
| `modulesTests.py` | modules and views, without network |
| `viewsTests.py` | test of the Blender callbacks on moved objects |
| `SyncModulesPython`, `SyncModulesViews_Blender`, `SyncModulesTUI_Blender` | submodules: modules, Blender views, Blender panels |

## Install

```
git submodule update --init
```

Blender does not come with `websockets`. Install it in `site-packages` ( ignored by git ) with the Python of Blender, from this folder:

```
& "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -m pip install --target site-packages -r requirements.txt
```

## Run

Set `URL` and `PORT` in `main.py`. Open `test.blend` ( or any .blend file saved in this folder ), open `main.py` from the disk in the text editor and run it. Or:

```
blender test.blend --python main.py
```

The controls are in the SyncModules tab of the 3D view sidebar ( N key ): connection, instances, modules, glb / image / audio imports.

Running the script again restarts the client. From the Python console:

```python
bpy.app.driver_namespace[ "stop" ]( ) ### disconnects and removes the views
bpy.app.driver_namespace[ "start" ]( "ws://localhost", 3000 )
bpy.app.driver_namespace[ "client" ].clientManager.modulesRegistry
```

Stop the client before saving the file or opening another one: the views are saved like any other object, and Blender ends the timer when it opens a file.

Undo ( Ctrl Z ) can disconnect the views from their modules: use Disconnect then Connect to make them again.
