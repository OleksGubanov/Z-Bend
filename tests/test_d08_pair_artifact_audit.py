from __future__ import annotations
import hashlib, json, tempfile, unittest
from pathlib import Path
from research import d08_pair_artifact_audit as a

class AuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name); self.out=self.root/'out'; self.out.mkdir()
        self.manifest=self.root/'manifest.json'; self.source=self.root/'z_bend.py'; self.blend=self.root/'probe.blend'
        self.source.write_bytes(b'test source'); self.blend.write_bytes(b'test blend')
        self.original_source_sha=a.BASELINE_SOURCE_SHA256; a.BASELINE_SOURCE_SHA256=hashlib.sha256(self.source.read_bytes()).hexdigest()
        self.m={'schema_version':1,'baseline_commit':a.BASELINE_COMMIT,'baseline_source_sha256':a.BASELINE_SOURCE_SHA256,'fixture_id':'PAIR-AUDIT','probes':[{'profile':p,'stage':s,'object':p+'_'+s,'modifier':'GN'} for p in a.PROFILES for s in ('boolean','post_cleanup')]}
        self.manifest.write_text(json.dumps(self.m,sort_keys=True)); self.msha=a.file_hash(self.manifest); self.bsha=a.file_hash(self.blend); self.isha='c'*64
        self.runtime={'version':a.BLENDER_VERSION,'build_hash':a.BLENDER_BUILD}; self.probes=[]
        for p in self.m['probes']:
            profile,stage=p['profile'],p['stage']; pb,st,eb=a.PROFILES[profile]
            attrs=[{'name':pb,'domain':'POINT','data_type':'INT','values':[0,77,0]},{'name':st,'domain':'POINT','data_type':'FLOAT','values':[0.0,1.25,2.5]},{'name':eb,'domain':'EDGE','data_type':'INT','values':[77,77]}]
            snap={'schema_version':1,'counts':{'points':3,'edges':2,'faces':0,'corners':0},'identity':{'point':False,'edge':False,'face':False},'birth_attributes':{'point':True,'edge':True},'vertices':[{'index':i,'identity':i,'identity_is_stable':False,'birth':b,'co':[float(i),0.0,0.0],'normal':[0.0,0.0,1.0]} for i,b in enumerate([0,77,0])],'edges':[{'index':0,'identity':0,'identity_is_stable':False,'vertices':[0,1],'birth':77,'seam':False,'sharp':False},{'index':1,'identity':1,'identity_is_stable':False,'vertices':[1,2],'birth':77,'seam':False,'sharp':False}],'faces':[],'loops':[],'uv_layers':[],'materials':[],'attributes':attrs,'unsupported_attributes':[]}
            snap['topology_sha256']=a.digest({'point_ids':[0,1,2],'edge_ids_endpoints':[(0,(0,1)),(1,(1,2))],'face_ids_loops':[],'loop_links':[]})
            snap['geometry_sha256']=a.digest({'points':[(v['co'],v['normal']) for v in snap['vertices']],'faces':[],'corners':[]})
            snap['payload_sha256']=a.digest({'uv_layers':[],'materials':[],'attributes':attrs}); snap['snapshot_sha256']=a.digest(snap)
            sn=f'{profile}__{stage}.snapshot.json'; (self.out/sn).write_text(json.dumps(snap,sort_keys=True,indent=2))
            cert={'profile':profile,'identity_scope':'snapshot-local-index','cross_snapshot_edge_rebind_comparable':False,'accepted':[{'point_key':1,'birth_id':77,'station':1.25,'edge_keys':[0,1]}],'rejected':[],'accepted_count':1,'rejected_count':0}
            report={'schema_version':1,'baseline_commit':a.BASELINE_COMMIT,'baseline_source_sha256':a.BASELINE_SOURCE_SHA256,'fixture_id':'PAIR-AUDIT','fixture_manifest_sha256':self.msha,'blend_sha256':self.bsha,'input_object_snapshot_sha256':self.isha,'runtime':self.runtime,'object':p['object'],'modifier':'GN','profile':profile,'stage':stage,'identity_scope':'snapshot-local-index','cross_snapshot_edge_rebind_comparable':False,'snapshot_sha256':snap['snapshot_sha256'],'counts':snap['counts'],'birth_certificate':cert,'snapshot_file':sn}
            (self.out/f'{profile}__{stage}.report.json').write_text(json.dumps(report,sort_keys=True,indent=2))
            self.probes.append({'profile':profile,'stage':stage,'object':p['object'],'modifier':'GN','snapshot_file':sn,'snapshot_sha256':snap['snapshot_sha256'],'counts':snap['counts'],'accepted_candidates':1,'rejected_candidates':0,'identity_scope':'snapshot-local-index'})
        self.probes.sort(key=lambda x:(x['profile'],x['stage']))
        deltas={p:{'accepted_candidate_count_delta':0,'rejected_candidate_count_delta':0,'point_count_delta':0,'edge_count_delta':0,'face_count_delta':0,'corner_count_delta':0} for p in a.PROFILES}
        summary={'schema_version':1,'baseline_commit':a.BASELINE_COMMIT,'baseline_source_sha256':a.BASELINE_SOURCE_SHA256,'fixture_id':'PAIR-AUDIT','fixture_manifest_sha256':self.msha,'blend_sha256':self.bsha,'input_object_snapshot_sha256':self.isha,'runtime':self.runtime,'probe_count':4,'probes':self.probes,'stage_deltas_are_aggregate_only':True,'cross_snapshot_edge_rebind':{'status':'NOT_COMPARABLE','reason':'0.1.0 D08 does not store persistent POINT/EDGE identity attributes'},'stage_deltas':deltas,'seam_policy':'UNRESOLVED_OWNER_DECISION','probe_blend_path':str(self.blend),'source_path':str(self.source)}
        (self.out/'pair_summary.json').write_text(json.dumps(summary,sort_keys=True,indent=2))
    def tearDown(self): a.BASELINE_SOURCE_SHA256=self.original_source_sha; self.tmp.cleanup()
    def verify(self): return a.verify(self.manifest,self.out,self.source,self.blend)
    def test_valid_bundle_and_baseline_pin(self):
        self.assertEqual(a.BASELINE_COMMIT,'367aacffa24b4267b82b87262c35d538a687687f'); self.assertEqual(self.original_source_sha,'6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5')
        r=self.verify(); self.assertEqual(r['status'],'ARTIFACT_INTEGRITY_PASS'); self.assertEqual(r['verified_snapshots'],4); self.assertEqual(r['native_geometry_status'],'NOT_EVALUATED_BY_HOST_AUDITOR')
    def test_snapshot_tamper_rejected(self):
        p=self.out/'slice__boolean.snapshot.json'; p.write_text(p.read_text().replace('1.25','1.5'))
        with self.assertRaises(a.AuditError): self.verify()
    def test_certificate_tamper_rejected(self):
        p=self.out/'slice__boolean.report.json'; d=json.loads(p.read_text()); d['birth_certificate']['accepted_count']=0; p.write_text(json.dumps(d))
        with self.assertRaises(a.AuditError): self.verify()
    def test_path_traversal_rejected(self):
        p=self.out/'slice__boolean.report.json'; d=json.loads(p.read_text()); d['snapshot_file']='../bad.snapshot.json'; p.write_text(json.dumps(d))
        with self.assertRaises(a.AuditError): self.verify()
    def test_source_or_blend_hash_mismatch_rejected(self):
        self.source.write_bytes(b'wrong source')
        with self.assertRaises(a.AuditError): self.verify()
    def test_summary_delta_tamper_rejected(self):
        p=self.out/'pair_summary.json'; d=json.loads(p.read_text()); d['stage_deltas']['slice']['point_count_delta']=5; p.write_text(json.dumps(d))
        with self.assertRaises(a.AuditError): self.verify()
    def test_symlink_snapshot_rejected(self):
        p=self.out/'slice__boolean.snapshot.json'; q=self.root/'outside.json'; q.write_bytes(p.read_bytes()); p.unlink(); p.symlink_to(q)
        with self.assertRaises(a.AuditError): self.verify()
    def test_symlink_source_rejected(self):
        q=self.root/'real-source.py'; q.write_bytes(self.source.read_bytes()); self.source.unlink(); self.source.symlink_to(q)
        with self.assertRaises(a.AuditError): self.verify()
    def test_nonstandard_json_number_rejected(self):
        p=self.out/'slice__boolean.snapshot.json'; p.write_text('{"v":NaN}')
        with self.assertRaises(a.AuditError): self.verify()

if __name__=='__main__': unittest.main()
