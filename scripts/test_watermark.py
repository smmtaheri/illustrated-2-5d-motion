"""Verify persistent screen-space credit across a cut and a dissolve."""
from pathlib import Path
import copy
import json
import os
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / 'engine/scripts'

def main():
    source = (ROOT / 'references/recipe-format.md').read_text()
    recipe = json.loads(re.search(r'```json\n(.*?)\n```', source, re.S)[1])
    recipe['width'] = 360
    first = recipe['shots'][0]
    first['frames'] = 15
    first['action']['active_frames'] = [0, 15]
    first['layers'][-1]['x']['keys'] = [[0, 150], [.5, 390]]
    second = copy.deepcopy(first)
    second.update(id='return', layout='return-path', information='The token returns to the start.',
                  transition={'type': 'dissolve', 'duration_seconds': .2})
    second['action']['description'] = 'The token rolls back from right to left.'
    second['layers'][-1]['x']['keys'] = [[0, 390], [.5, 150]]
    third = copy.deepcopy(first)
    third.update(id='rise', layout='vertical-path', information='The token rises above the surface.')
    third['action']['description'] = 'The token moves upward.'
    third['layers'][-1].update(x=150, y={'keys': [[0, 490], [.5, 355]], 'ease': 'smooth'})
    recipe['shots'].extend([second, third])
    with tempfile.TemporaryDirectory(prefix='screen-credit-') as name:
        work = Path(name)
        (work/'test-mark.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" width="100" height="22"><rect width="100" height="22" fill="#FD02F4"/></svg>')
        recipe['assets'] = [{'id':'credit','kind':'illustration','path':'test-mark.svg'}]
        recipe['watermark'] = {'asset_id': 'credit', 'opacity': 1, 'shot_anchors': {'return': 'bottom-left'}}
        path = work/'recipe.json'
        path.write_text(json.dumps(recipe))
        target = work/'project'
        subprocess.run([sys.executable,str(ENGINE/'compile_scenario.py'),'--recipe',str(path),'--out',str(target)],check=True)
        code = r"""
const path = require('node:path');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const {Module}=require('node:module');
process.env.NODE_PATH=path.join(process.argv[2],'node_modules');
Module._initPaths();
const dir = process.argv[1];
const {createProject}=require(path.join(dir,'scripts/scene_runtime.cjs'));
(async()=>{
 const options={base:dir,width:360};
 const plan=JSON.parse(fs.readFileSync(path.join(dir,'plan.json')));
 const plain={...plan}; delete plain.watermark;
 const a=await createProject(plan,options), b=await createProject(plain,options);
 for(const frame of [0,14,15,16,19,29,30,44,0]){
   const canvas=a.renderFrame(frame), clean=b.renderFrame(frame);
   const p=(c,x,y)=>Array.from(c.getContext('2d').getImageData(x,y,1,1).data);
   const top=36,bottom=522;
   const low=frame>=15 && frame<30;
   const near=low?bottom:top, far=low?top:bottom;
   assert.deepEqual(p(canvas,40,near),[253,2,244,255]);
   assert.deepEqual(p(canvas,40,far),p(clean,40,far));
   assert.deepEqual(p(canvas,180,320),p(clean,180,320));
 }
 assert(a.consumed.has('credit'));
})().catch(err=>{console.error(err);process.exit(1)});
"""
        subprocess.run(['node','-e',code,str(target),str(ROOT)],check=True)
        subprocess.run(['node',str(target/'scripts/render_project.cjs'),'--plan',str(target/'plan.json'),
                        '--out',str(work/'render'),'--probe','--seconds','1.5','--width','360','--picture-only'],check=True,
                       env={**os.environ,'NODE_PATH':str(ROOT/'node_modules')})
        manifest=json.loads((work/'render/render-manifest.json').read_text())
        assert 'credit' in manifest['asset_ids'] and manifest['frames'] == 45
        subprocess.run([sys.executable, str(target/'scripts/check_project.py'), str(target/'plan.json'),
                        '--mode', 'final', '--render-manifest', str(work/'render/render-manifest.json')], check=True)

if __name__ == '__main__':
    main()
