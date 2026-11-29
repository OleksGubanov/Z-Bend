"""Execute an unmodified contiguous subset of original native generator cases."""
import ast,json,time,sys
from pathlib import Path
p=Path(__file__).resolve().with_name('blender_53_generator.py')
raw=p.read_text()
env={'__file__':str(p),'__name__':'__main__'}
prefix=raw.index('for case,fn in [(')
exec(compile(raw[:prefix],str(p),'exec'),env)
loop=next(n for n in ast.parse(raw).body if isinstance(n,ast.For) and isinstance(n.target,ast.Tuple) and [x.id for x in n.target.elts]==['case','fn'])
cases=eval(compile(ast.Expression(loop.iter),str(p),'eval'),env)
start,end,out=sys.argv[sys.argv.index('--')+1:];start,end=int(start),int(end)
assert len(cases)==57
print('SHARD',start,end,[case for case,fn in cases[start-1:end]],flush=True)
for case,fn in cases[start-1:end]:
    ts=time.monotonic()
    env['run'](case,fn)
    print('CASE_SECONDS',case,time.monotonic()-ts,flush=True)
    report=dict(schema=1,suite='ZB_GENERATOR_CHECKPOINT_51_SHARD',version=list(env['bpy'].app.version),
        build_hash=env['bpy'].app.build_hash.decode(),source_sha256=env['sha256']((p.parent.parent/'z_bend.py').read_bytes()).hexdigest(),
        fixtures_sha256=env['sha256'](p.read_bytes()).hexdigest(),range=[start,end],all_case_ids=[case for case,fn in cases],cases=env['CASES'],manual_qa_ready=False)
    Path(out).write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
if any(c['status']!='PASS' for c in env['CASES']):raise RuntimeError("Native shard failure")
