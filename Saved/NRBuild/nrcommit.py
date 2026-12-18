import sys,unreal,asyncio
import nrqa
async def commit(msg):
    q=nrqa.run_all3()
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    dirty=[x.get_name() for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]+[x.get_name() for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    if any(q.values()) or dirty: return ['NOT COMMITTED',str(q)[:300],dirty]
    pr=await asyncio.create_subprocess_shell('git add -A && git commit -q -m "'+msg.replace('"',"'")+'" && git push -q && git log --oneline -1',cwd='G:/NeonRequiem/NeonRequiem',stdout=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.STDOUT)
    o,_=await pr.communicate(); return ['committed',o.decode(errors='ignore')[-60:]]
