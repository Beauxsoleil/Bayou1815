"""Create two original mono sound effects and import with Unreal Python."""
import random, wave, math, array
from pathlib import Path
import unreal as u
rate=44100
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
for name,events in [('Report',[0.]),('Volley',[0.,.03,.079,.125,.212,.266,.403])]:
    rng=random.Random(8115)
    total=rate*3
    samples=[0.]*total
    for start in events:
        bass=rumble=0.
        heavy=name=='Report'
        pitch=rng.uniform(.91,1.16)
        for j in range(int((2.1 if heavy else 1.3)*rate)):
            t=j/rate
            noise=rng.uniform(-1,1)
            bass=.933*bass+.067*noise
            rumble=.986*rumble+.014*noise
            hit=noise*math.exp(-t*(72 if heavy else 115))*.64
            hit+=bass*math.exp(-t*(7 if heavy else 19))*1.67
            hit+=rumble*math.exp(-t*(2.65 if heavy else 5.5))*(5 if heavy else 1.75)
            hit+=math.sin(pitch*(t*(345 if heavy else 723)+17*(1-math.exp(-t*63))))*.32*math.exp(-t*13)
            samples[int(start*rate)+j]+=hit*min(1,t*2900)
    for offset,gain in [(.174,.25),(.283,.11),(.48,.08)]:
        off=int(offset*rate)
        for j in range(total-off):samples[j+off]+=samples[j]*gain
    path=root/(name+'.wav')
    with wave.open(str(path),'wb') as f:
        f.setparams((1,2,rate,0,'NONE','NONE'))
        f.writeframes(array.array('h',[int(29500*math.tanh(i)) for i in samples]).tobytes())
    task=u.AssetImportTask()
    for k,v in dict(filename=str(path),destination_path='/Game/Bayou',automated=True,replace_existing=True,save=True).items():task.set_editor_property(k,v)
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    assert u.EditorAssetLibrary.does_asset_exist('/Game/Bayou/'+name)
    u.log('BAYOU_SOUND '+name)
