// Pure evidence checks; only synthetic Kubernetes JSON is handled here.
import assert from "node:assert/strict";

export function readyEndpointUIDs(slices) {
  // Kubernetes can serialize empty repeated fields as null; never count them as ready.
  // https://github.com/kubernetes/kubernetes/issues/135968
  const items = slices.items === null ? [] : slices.items;
  assert.ok(Array.isArray(items), "missing EndpointSlice list");
  const ready = items.flatMap(slice => {
    const endpoints = slice.endpoints === null ? [] : slice.endpoints;
    assert.ok(Array.isArray(endpoints), "missing endpoints");
    return endpoints.filter(ep => ep.conditions?.ready === true &&
      ep.conditions?.terminating !== true).map(ep => {
      assert.equal(ep.targetRef?.kind, "Pod", "ready endpoint has no Pod target");
      assert.ok(typeof ep.targetRef.uid === "string" && ep.targetRef.uid.length > 0,
        "ready endpoint has no Pod UID");
      return ep.targetRef.uid;
    });
  });
  assert.equal(new Set(ready).size, ready.length, "duplicate ready endpoints");
  return ready.sort();
}
export const generationObserved = deploy =>
  Number.isInteger(deploy.metadata?.generation) &&
  deploy.status?.observedGeneration === deploy.metadata.generation;

// Compare the single container's full probe, allowing for API defaulting.
export function assertProbeMatches(desired, live) {
  const probe = deployment => {
    const containers = deployment.spec.template.spec.containers;
    assert.equal(containers.length, 1);
    assert.equal(containers[0].name, "http");
    const p = containers[0].readinessProbe;
    assert.ok(p?.httpGet);
    return {initialDelaySeconds:0, successThreshold:1, ...p, httpGet:{scheme:"HTTP", ...p.httpGet}};
  };
  assert.deepEqual(probe(live), probe(desired), "readiness probe differs from Git");
}

// At steady state this lab has two selected pods and no pending evictions.
// The controller may lag behind the Deployment after a rollout.
export function budgetMatches(budget, deployment) {
  const {spec, status} = budget;
  assert.equal(spec.minAvailable, 1);
  assert.equal(spec.maxUnavailable, undefined);
  assert.deepEqual(spec.selector, {matchLabels:{app:"readiness-demo"}});
  assert.deepEqual(spec.selector, deployment.spec.selector);
  const healthy = deployment.status?.readyReplicas;
  return generationObserved(budget) && generationObserved(deployment) &&
    deployment.spec.replicas === 2 && deployment.status.replicas === 2 &&
    Number.isInteger(healthy) && healthy >= 0 && healthy <= 2 &&
    status.expectedPods === 2 && status.desiredHealthy === 1 &&
    status.currentHealthy === healthy && status.disruptionsAllowed === Math.max(0, healthy - 1);
}
export const complete = deploy => generationObserved(deploy) &&
  deploy.spec?.replicas === 2 && deploy.status?.replicas === 2 &&
  deploy.status?.updatedReplicas === 2 && deploy.status?.readyReplicas === 2 &&
  deploy.status?.availableReplicas === 2;
export const progressDeadlineExceeded = deploy => generationObserved(deploy) &&
  deploy.status.conditions?.some(c => c.type === "Progressing" && c.status === "False" &&
    c.reason === "ProgressDeadlineExceeded") === true;
export function assertBlocked(deploy, pods, slices, baseline) {
  assert.equal(deploy.spec.template.spec.containers[0].readinessProbe.httpGet.path, "/missing");
  assert.ok(progressDeadlineExceeded(deploy), "expected rollout deadline failure");
  assert.deepEqual(readyEndpointUIDs(slices), baseline, "old ready endpoints changed");
  const active = pods.items.filter(p => !p.metadata.deletionTimestamp);
  const old = active.filter(p => baseline.includes(p.metadata.uid));
  assert.equal(old.length, 2, "old pod count");
  assert.ok(old.every(p => p.status.conditions?.some(c => c.type === "Ready" && c.status === "True")));
  const fresh = active.filter(p => !baseline.includes(p.metadata.uid));
  assert.equal(fresh.length, 1, "one surge pod expected");
  assert.equal(fresh[0].status.phase, "Running");
  assert.ok(fresh[0].status.conditions?.some(c => c.type === "Ready" && c.status === "False"),
    "new pod should be Running but not Ready");
  return {oldReadyEndpoints: 2, newRunningNotReady: 1, reason: "ProgressDeadlineExceeded"};
}
export function assertRecovered(deploy, slices) {
  assert.ok(complete(deploy), "two updated and available replicas expected");
  assert.equal(deploy.spec.template.spec.containers[0].readinessProbe.httpGet.path, "/healthz");
  assert.equal(readyEndpointUIDs(slices).length, 2);
  return {readyReplicas: 2, readyEndpoints: 2};
}
