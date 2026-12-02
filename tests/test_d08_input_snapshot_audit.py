from __future__ import annotations
import hashlib, json, tempfile, unittest
from pathlib import Path
from research import d08_birth_pair_contract as pair
from research import d08_input_snapshot_audit as audit

class InputSnapshotAuditTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name); self.out=self.root/'out'; self.out.mkdir()
  self.manifest_path=self.root/'manifest.json'; self.source=self.root/'z_bend.py'; self.blend=self.root/'probe.blend'
  self.source.write_bytes(b'test stand-in'); self.blend.write_bytes(b'blend stand-in')
  self.old_a=audit.BASELINE_SOURCE_SHA256; self.old_p=pair.BASELINE_SOURCE_SHA256; self.src=hashlib.sha256(self.source.read_bytes()).hexdigest(); audit.BASELINE_SOURCE_SHA256=pair.BASELINE_SOURCE_SHA256=self.src
  self.manifest={'schema_version':1,'baseline_commit':pair.BASELINE_COMMIT,'baseline_source_sha256':self.src,'fixture_id':'HOST-D08','probes':[{'profile':p,'stage':s,'object':f'{p}_{s}','modifier':'ZB Probe'} for p in ('slice','planar_support') for s in ('boolean','post_cleanup')]}
  self.write(self.manifest_path,self.manifest); self.msha=audit.file_sha(self.manifest_path); self.bsha=audit.file_sha(self.blend); self.runtime={'version':pair.BLENDER_VERSION,'build_hash':pair.BLENDER_BUILD}; self.snap=self.make_snapshot(); self.ssha=self.snap['snapshot_sha256']; self.sp=self.out/'input_object.snapshot.json'; self.write(self.sp,self.snap); self.fsha=audit.file_sha(self.sp)
  norm=pair.validate_manifest(self.manifest); self.objects=[{'object':p['object'],'modifier':p['modifier'],'snapshot_sha256':self.ssha,'counts':self.snap['counts']} for p in norm['probes']]
  self.write(self.out/'input_object.report.json',{'schema_version':1,'baseline_commit':pair.BASELINE_COMMIT,'baseline_source_sha256':self.src,'fixture_id':self.manifest['fixture_id'],'fixture_manifest_sha256':self.msha,'blend_sha256':self.bsha,'runtime':self.runtime,'snapshot_file':'input_object.snapshot.json','input_object_snapshot_sha256':self.ssha,'input_snapshot_file_sha256':self.fsha,'object_count':4,'objects':self.objects,'status':'INPUT_SNAPSHOT_CAPTURED','scope':'ORIGINAL_MESH_AND_OBJECT_TRANSFORM_BEFORE_PROBE_MODIFIER'})
  self.reports=[]
  for p in norm['probes']:
   r={'baseline_commit':pair.BASELINE_COMMIT,'baseline_source_sha256':self.src,'fixture_id':self.manifest['fixture_id'],'fixture_manifest_sha256':self.msha,'blend_sha256':self.bsha,'input_object_snapshot_sha256':self.ssha,'runtime':self.runtime,'object':p['object'],'modifier':p['modifier'],'profile':p['profile'],'stage':p['stage'],'identity_scope':'snapshot-local-index','cross_snapshot_edge_rebind_comparable':False,'snapshot_sha256':'d'*64}
   self.write(self.out/f"{p['profile']}__{p['stage']}.report.json",r); self.reports.append(r)
  probes=[{'profile':p['profile'],'stage':p['stage'],'object':p['object'],'modifier':p['modifier']} for p in norm['probes']]
  self.write(self.out/'pair_summary.json',{'schema_version':1,'baseline_commit':pair.BASELINE_COMMIT,'baseline_source_sha256':self.src,'fixture_id':self.manifest['fixture_id'],'fixture_manifest_sha256':self.msha,'blend_sha256':self.bsha,'input_object_snapshot_sha256':self.ssha,'runtime':self.runtime,'probe_count':4,'probes':probes,'stage_deltas_are_aggregate_only':True,'seam_policy':'UNRESOLVED_OWNER_DECISION','cross_snapshot_edge_rebind':{'status':'NOT_COMPARABLE','reason':'0.1.0 D08 does not store persistent POINT/EDGE identity attributes'}})
 def tearDown(self): audit.BASELINE_SOURCE_SHA256=self.old_a; pair.BASELINE_SOURCE_SHA256=self.old_p; self.tmp.cleanup()
 @staticmethod
 def write(path,obj): path.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
 def make_snapshot(self):
  v=[{'index':i,'identity':i,'co':[float(i),0.,0.],'normal':[0.,0.,1.]} for i in range(3)]
  e=[{'index':0,'identity':0,'vertices':[0,1]},{'index':1,'identity':1,'vertices':[1,2]}]
  attrs=[{'name':'Weight','domain':'POINT','data_type':'FLOAT','values':[.2,.5,.8]}]
  s={'schema_version':1,'counts':{'points':3,'edges':2,'faces':0,'corners':0},'vertices':v,'edges':e,'faces':[],'loops':[],'attributes':attrs,'uv_layers':[],'materials':[],'matrix_world':[[1.,0.,0.,0.],[0.,1.,0.,0.],[0.,0.,1.,0.],[0.,0.,0.,1.]]}
  top={'point_ids':[0,1,2],'edge_ids_endpoints':[(0,(0,1)),(1,(1,2))],'face_ids_loops':[],'loop_links':[]}; geo={'points':[(x['co'],x['normal']) for x in v],'faces':[],'corners':[]}; pay={'uv_layers':[],'materials':[],'attributes':attrs}
  s['topology_sha256']=audit.canonical(top); s['geometry_sha256']=audit.canonical(geo); s['payload_sha256']=audit.canonical(pay); s['snapshot_sha256']=audit.canonical(s); return s
 def verify(self): return audit.verify(self.manifest_path,self.out,self.source,self.blend)
 def test_valid_bundle(self): self.assertEqual(self.verify()['status'],'INPUT_PROVENANCE_PASS')
 def test_payload_tamper(self): self.snap['attributes'][0]['values'][0]=.9; self.write(self.sp,self.snap); self.assertRaises(audit.AuditError,self.verify)
 def test_snapshot_file_tamper(self): self.sp.write_bytes(self.sp.read_bytes()+b' '); self.assertRaises(audit.AuditError,self.verify)
 def test_snapshot_digest_tamper(self): self.snap['snapshot_sha256']='e'*64; self.write(self.sp,self.snap); self.assertRaises(audit.AuditError,self.verify)
 def test_object_name_mismatch(self): p=self.out/'input_object.report.json'; x=json.loads(p.read_text()); x['objects'][0]['object']='wrong'; self.write(p,x); self.assertRaises(audit.AuditError,self.verify)
 def test_modifier_mismatch(self): p=self.out/'input_object.report.json'; x=json.loads(p.read_text()); x['objects'][0]['modifier']='wrong'; self.write(p,x); self.assertRaises(audit.AuditError,self.verify)
 def test_input_hash_mismatch(self): p=self.out/'pair_summary.json'; x=json.loads(p.read_text()); x['input_object_snapshot_sha256']='a'*64; self.write(p,x); self.assertRaises(audit.AuditError,self.verify)
 def test_pair_report_mismatch(self): p=self.out/'slice__boolean.report.json'; x=json.loads(p.read_text()); x['input_object_snapshot_sha256']='b'*64; self.write(p,x); self.assertRaises(audit.AuditError,self.verify)
 def test_wrong_source(self): self.source.write_bytes(b'wrong'); self.assertRaises(audit.AuditError,self.verify)
 def test_wrong_blend(self): self.blend.write_bytes(b'wrong'); self.assertRaises(audit.AuditError,self.verify)
 def test_manifest_mismatch(self): self.manifest['fixture_id']='wrong'; self.write(self.manifest_path,self.manifest); self.assertRaises(audit.AuditError,self.verify)
 def test_path_traversal(self): p=self.out/'input_object.report.json'; x=json.loads(p.read_text()); x['snapshot_file']='../escape'; self.write(p,x); self.assertRaises(audit.AuditError,self.verify)
 def test_symlink_snapshot(self): other=self.root/'outside'; other.write_bytes(self.sp.read_bytes()); self.sp.unlink(); self.sp.symlink_to(other); self.assertRaises(audit.AuditError,self.verify)
 def test_nonfinite_json(self): self.sp.write_text('{"x":NaN}'); self.assertRaises(audit.AuditError,self.verify)
 def test_summary_identity_mismatch(self): p=self.out/'pair_summary.json'; x=json.loads(p.read_text()); x['probes'][0]['object']='wrong'; self.write(p,x); self.assertRaises(audit.AuditError,self.verify)
 def test_missing_pair_report(self): (self.out/'slice__post_cleanup.report.json').unlink(); self.assertRaises(audit.AuditError,self.verify)

if __name__=='__main__': unittest.main()
