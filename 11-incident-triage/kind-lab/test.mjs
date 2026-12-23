import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {readyEndpointUIDs, complete, progressDeadlineExceeded, assertBlocked, assertRecovered} from "./evidence.mjs";

const from = (uid,ready=true,terminating=false) => ({targetRef:{kind:"Pod",uid},conditions:{ready,terminating}});
const slices = (...endpoints) => ({items:[{endpoints}]});
const pod = (uid,ready,phase="Running",deletionTimestamp) => ({metadata:{uid,deletionTimestamp},
  status:{phase,conditions:[{type:"Ready",status:ready?"True":"False"}]}});
const d = (probe="/healthz", reason="NewReplicaSetAvailable", observed=2) => ({
  metadata:{generation:2}, spec:{replicas:2,template:{spec:{containers:[{readinessProbe:{httpGet:{path:probe}}}]}}},
  status:{observedGeneration:observed,replicas:2,updatedReplicas:2,readyReplicas:2,availableReplicas:2,
    conditions:[{type:"Progressing",status:reason==="ProgressDeadlineExceeded"?"False":"True",reason}]}
});
const old = ["a","b"];
const blocked = d("/missing","ProgressDeadlineExceeded");
const oldPods=[pod("a",true),pod("b",true),pod("c",false)];
const oldSlices=slices(from("b"),from("a"),from("c",false));

test("strict ready endpoint selection, deterministic order",()=>{
  assert.deepEqual(readyEndpointUIDs(slices(from("b"),from("a"),from("not-ready",false),from("terminating",true,true))),old);
  assert.throws(()=>readyEndpointUIDs(slices(from("a"),from("a"))));
  assert.throws(()=>readyEndpointUIDs(slices({conditions:{ready:true},targetRef:{kind:"Pod"}})));
});
test("empty null EndpointSlice placeholders cannot produce readiness evidence",()=>{
  assert.deepEqual(readyEndpointUIDs({items:null}),[]);
  assert.deepEqual(readyEndpointUIDs({items:[{endpoints:null}]}),[]);
  assert.deepEqual(readyEndpointUIDs({items:[{endpoints:null},{endpoints:[from("a"),from("b")]}]}),old);
  assert.throws(()=>readyEndpointUIDs({}));
  assert.throws(()=>readyEndpointUIDs({items:[{}]}));
  assert.throws(()=>assertRecovered(d(),{items:[{endpoints:null}]}));
});
test("baseline/recovery requires two updated and available replicas of current generation",()=>{
  assert.equal(complete(d()),true);
  assert.equal(complete(d("/healthz","NewReplicaSetAvailable",1)),false);
  const partial=d(); partial.status.availableReplicas=1;
  assert.equal(complete(partial),false);
  assert.deepEqual(assertRecovered(d(),oldSlices),{readyReplicas:2,readyEndpoints:2});
  assert.throws(()=>assertRecovered(d("/missing"),oldSlices));
  assert.throws(()=>assertRecovered(d(),slices(from("a"))));
});
test("deadline must refer to current generation and be false with the exact reason",()=>{
  assert.equal(progressDeadlineExceeded(blocked),true);
  assert.equal(progressDeadlineExceeded(d("/missing","ProgressDeadlineExceeded",1)),false);
  assert.equal(progressDeadlineExceeded(d()),false);
});
test("blocked rollout requires same old UIDs and running but not-ready surge pod",()=>{
  assert.deepEqual(assertBlocked(blocked,{items:oldPods},oldSlices,old),
    {oldReadyEndpoints:2,newRunningNotReady:1,reason:"ProgressDeadlineExceeded"});
  assert.throws(()=>assertBlocked(blocked,{items:oldPods},slices(from("a"),from("different")),old));
  assert.throws(()=>assertBlocked(blocked,{items:[pod("a",true),pod("b",true),pod("c",true)]},oldSlices,old));
  assert.throws(()=>assertBlocked(blocked,{items:[pod("a",true),pod("b",true),pod("c",false,"Pending")]},oldSlices,old));
  assert.throws(()=>assertBlocked(d("/missing"),{items:oldPods},oldSlices,old));
});
test("manifest: digest-pinned, private Service, non-root, no credentials or privileged mounts",()=>{
  const {items}=JSON.parse(readFileSync(new URL("./readiness-lab.json",import.meta.url),"utf8"));
  assert.deepEqual(items.map(x=>x.kind),["ConfigMap","Deployment","Service","Pod"]);
  const [,deployment,service,client]=items;
  assert.equal(deployment.spec.replicas,2);
  assert.deepEqual(deployment.spec.strategy.rollingUpdate,{maxUnavailable:0,maxSurge:1});
  assert.equal(deployment.spec.template.spec.containers[0].readinessProbe.httpGet.path,"/healthz");
  assert.equal(service.spec.type,"ClusterIP");
  assert.deepEqual(service.spec.selector,{app:"readiness-demo"});
  for(const spec of [deployment.spec.template.spec,client.spec]){
    assert.equal(spec.automountServiceAccountToken,false);
    assert.equal(spec.securityContext.runAsNonRoot,true);
    assert.equal(spec.securityContext.seccompProfile.type,"RuntimeDefault");
    assert.ok(!spec.hostNetwork && !spec.hostPID && !spec.hostIPC);
    for(const c of spec.containers){
      assert.match(c.image,/^docker\.io\/library\/busybox:1\.37\.0@sha256:[a-f0-9]{64}$/);
      assert.equal(c.securityContext.readOnlyRootFilesystem,true);
      assert.equal(c.securityContext.allowPrivilegeEscalation,false);
      assert.deepEqual(c.securityContext.capabilities.drop,["ALL"]);
      assert.ok(!c.securityContext.privileged);
      assert.ok(!c.ports?.some(p=>p.hostPort));
    }
    assert.ok(!spec.volumes?.some(v=>v.hostPath || v.secret));
  }
});
