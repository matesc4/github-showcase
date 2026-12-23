// Extract only the exact, checked-in fixture script layout used by these tests.
// This is deliberately not a generic HTML parser, HTML sanitizer or input boundary.
// Unexpected, extra or malformed script markers fail closed rather than being executed.
import assert from "node:assert/strict";

export function fixtureScripts(markup, openings) {
  assert.equal(typeof markup, "string");
  assert.ok(Array.isArray(openings) && openings.length > 0);
  const lower = markup.replace(/[A-Z]/g, c => c.toLowerCase());
  const close = "</script>";
  let cursor = 0;
  const bodies = [];
  for (const opening of openings) {
    assert.ok(typeof opening === "string" && (opening === "<script>" || opening.startsWith("<script ")) && opening.endsWith(">"),
      "invalid fixture marker");
    // Match exact markup, not an unrestricted regular expression over possible HTML.
    const start = lower.indexOf("<script", cursor);
    assert.ok(start >= cursor && markup.startsWith(opening, start),
      "unexpected or missing fixture script opening");
    const prefix = markup.slice(cursor,start);
    assert.ok(prefix.lastIndexOf("<!--") <= prefix.lastIndexOf("-->"), "commented fixture script");
    const unexpectedClose = lower.indexOf("</script", cursor);
    assert.ok(unexpectedClose >= start, "unmatched fixture script closing");
    const bodyStart = start + opening.length;
    const end = lower.indexOf("</script", bodyStart);
    assert.ok(end >= bodyStart && markup.startsWith(close, end),
      "missing or noncanonical fixture script closing");
    const nested = lower.indexOf("<script", bodyStart);
    assert.ok(nested < 0 || nested >= end, "nested fixture script marker");
    bodies.push(markup.slice(bodyStart,end));
    cursor = end + close.length;
  }
  assert.equal(lower.indexOf("<script",cursor),-1,"extra fixture script opening");
  assert.equal(lower.indexOf("</script",cursor),-1,"extra fixture script closing");
  return bodies;
}
