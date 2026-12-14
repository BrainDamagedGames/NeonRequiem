
import unreal, os, asyncio, json
ROOT=os.path.join(os.path.abspath(unreal.Paths.project_saved_dir()),'TexResize')
PS1=os.path.join(ROOT,'resize.ps1')
CONTENT=os.path.abspath(unreal.Paths.project_content_dir())
def todo():
    used=open(os.path.join(unreal.Paths.project_saved_dir(),'NRBuild','used_assets.txt')).read().split('\n')
    out=[]
    for p in used:
        if not any(p.startswith('/Game/'+k+'/') for k in ['Office_Pack_Vol_1','CyberpunkIndustries','LowerSector_Mod']): continue
        d=unreal.EditorAssetLibrary.find_asset_data(p)
        if str(d.asset_class_path.asset_name)!='Texture2D': continue
        t=d.get_asset(); f=os.path.join(CONTENT,p[6:].replace('/',os.sep)+'.uasset')
        if t.blueprint_get_size_x()>2048 or os.path.getsize(f)>12e6:
            out.append(p)
    return out
async def one(call_tool, p):
    name=p.split('/')[-1]
    size=2048 if 'KitBash' in name else 1024
    t=unreal.load_asset(p)
    keep={k:t.get_editor_property(k) for k in ['compression_settings','srgb','lod_group','address_x','address_y','flip_green_channel']}
    src=os.path.join(ROOT,name+'_src.png'); dst=os.path.join(ROOT,name+'.png')
    await call_tool('EditorToolset.TextureToolset.ExportPng', texture={'refPath':p+'.'+name}, filePath=src)
    pr=await asyncio.create_subprocess_shell(f'powershell -NoProfile -ExecutionPolicy Bypass -File "{PS1}" -In "{src}" -Out "{dst}" -Size {size}', stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT)
    o,_=await pr.communicate()
    if not os.path.exists(dst): return (name,'resize failed',o.decode(errors='replace')[-200:])
    task=unreal.AssetImportTask()
    for k,v in (('filename',dst),('destination_path','/'.join(p.split('/')[:-1])),('destination_name',name),('replace_existing',True),('replace_existing_settings',False),('automated',True),('save',False)):
        task.set_editor_property(k,v)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    t=unreal.load_asset(p); t.modify()
    for k,v in keep.items(): t.set_editor_property(k,v)
    unreal.EditorAssetLibrary.save_loaded_asset(t, False)
    for f in (src,dst):
        try: os.remove(f)
        except Exception: pass
    return (name, t.blueprint_get_size_x())
