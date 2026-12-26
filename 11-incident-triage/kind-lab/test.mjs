import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {readyEndpointUIDs, complete, progressDeadlineExceeded, assertBlocked, assertRecovered,
  assertProbeMatches, budgetMatches} from "./evidence.mjs";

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

const local = file => readFileSync(new URL(file,import.meta.url),"utf8").replaceAll("\r\n","\n").trimEnd();
const [,desired,service,client] = JSON.parse(local("./readiness-lab.json")).items;
const fixture = (ready=2) => ({
  deployment:{...d(),spec:structuredClone(desired.spec),status:{...d().status,readyReplicas:ready}},
  budget:{metadata:{generation:1},spec:{minAvailable:1,selector:{matchLabels:{app:"readiness-demo"}}},
    status:{observedGeneration:1,expectedPods:2,desiredHealthy:1,currentHealthy:ready,
      disruptionsAllowed:ready===2 ? 1 : 0}}
});

test("Kustomization lists only reviewed local files and the budget targets the workload",()=>{
  // Pin the complete tiny manifests without adding a YAML parser to the offline suite.
  assert.equal(local("./kustomization.yaml"),`apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - readiness-lab.json
  - budget.yaml`);
  assert.equal(local("./budget.yaml"),`apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: readiness-demo
spec:
  minAvailable: 1
  selector:
    matchLabels:
      app: readiness-demo`);
  const labels = {app:"readiness-demo"};
  assert.deepEqual(desired.spec.selector,{matchLabels:labels});
  assert.deepEqual(desired.spec.template.metadata.labels,labels);
  assert.deepEqual(service.spec.selector,labels);
  assert.notEqual(client.metadata.labels.app,labels.app);
});
test("the complete readiness probe must return to the checked-in spec, allowing API defaults",()=>{
  const {deployment} = fixture();
  const probe = deployment.spec.template.spec.containers[0].readinessProbe;
  probe.httpGet.scheme="HTTP";
  probe.successThreshold=1;
  probe.initialDelaySeconds=0;
  assert.doesNotThrow(()=>assertProbeMatches(desired,deployment));
  for (const change of [{httpGet:{...probe.httpGet,path:"/missing"}},
    {httpGet:{...probe.httpGet,port:8081}}, {periodSeconds:7}, {failureThreshold:9}]){
    const mutated = structuredClone(deployment);
    Object.assign(mutated.spec.template.spec.containers[0].readinessProbe,change);
    assert.throws(()=>assertProbeMatches(desired,mutated));
  }
});
test("with minAvailable 1 a second healthy pod permits one voluntary disruption",()=>{
  for(const ready of [0,1,2]){
    const {budget,deployment} = fixture(ready);
    assert.equal(budgetMatches(budget,deployment),true);
    budget.status.disruptionsAllowed = ready===2 ? 0 : 1;
    assert.equal(budgetMatches(budget,deployment),false);
  }
});
test("stale generations, lagging counts and incorrect selectors cannot prove budget convergence",()=>{
  for(const mismatch of [{observedGeneration:0},{expectedPods:3},{desiredHealthy:0},{currentHealthy:1}]){
    const {budget,deployment}=fixture();
    Object.assign(budget.status,mismatch);
    assert.equal(budgetMatches(budget,deployment),false);
  }
  const {budget,deployment}=fixture();
  deployment.status.observedGeneration=1;
  assert.equal(budgetMatches(budget,deployment),false);
  for(const bad of [{selector:{}},{selector:{matchLabels:{app:"readiness-client"}}},
    {minAvailable:0},{maxUnavailable:1}]){
    const pair=fixture();
    Object.assign(pair.budget.spec,bad);
    assert.throws(()=>budgetMatches(pair.budget,pair.deployment));
  }
});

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

test("both published tables reproduce the recorded run 27 checkpoints",()=>{
  const result=JSON.parse(local("./run-27.json"));
  assert.equal(result.status,"passed");
  assert.equal(result.cleanup,"completed");
  assert.equal(result.regression.reason,"ProgressDeadlineExceeded");
  assert.equal(result.regression.newRunningNotReady,1);
  for(const row of [result.baseline,result.rollback]){
    assert.equal(row.probeMatchesGit,true);
    assert.equal(row.disruptionsAllowed,1);
  }
  for(const file of ["README.md","README.en.md"]){
    const text=local(file);
    assert.ok(text.includes("/actions/runs/51946094602/job/160607299244"));
    assert.ok(text.includes("(run-27.json)"));
    assert.ok(text.includes(result.kind) && text.includes(result.kubernetes));
    const rows=text.split("\n").filter(line=>line.startsWith("| ")).slice(2);
    assert.equal(rows.length,3);
    [result.baseline,result.regression,result.rollback].forEach((checkpoint,i)=>{
      const [, ,desired,probe,endpoints,http]=rows[i].split("|").map(value=>value.trim());
      assert.match(desired,/^2 .*\/healthz/);
      assert.equal(probe,i===1?"`/missing`":"`/healthz`");
      assert.equal(parseInt(endpoints,10),checkpoint.readyEndpoints??checkpoint.oldReadyEndpoints);
      assert.equal(http,"`"+checkpoint.http+"`");
    });
  }
});
