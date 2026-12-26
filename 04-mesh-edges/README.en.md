[Deutsch](README.md) · **English** · [All examples](../README.md)

# What can six edges tell us?

A tetrahedron may look solid even when a triangle is missing, duplicated or reversed. Inspect each edge from the point of view of its neighboring faces.

Select an edge ID in a table row to outline that edge in the diagram. Switching variants preserves the selection.

![A closed tetrahedron and the same model with three red boundary edges after removing ABC.](preview.svg)

## How it works

The three rear faces are `ADB`, `BDC` and `CDA`. Each face contributes three directed edges. Grouping by sorted endpoints puts `AB` and `BA` in one row. A closed, consistently oriented surface needs exactly two opposite traversals per edge. A single traversal indicates an opening. Three or more indicate excess faces. Two in the same direction indicate inconsistent winding.

## Try it offline

**[Download portfolio ZIP](https://github.com/matesc4/github-showcase/archive/refs/heads/main.zip)** · Extract the archive, open the top-level `index.html` and select **EN**. The demo runs offline. [Source](index.html)

1. Choose **Closed**. Adding `ABC` gives six consistent edges and no issues.
2. Select **Missing face**. The three boundary edges AB, AC and BC turn red. Edges leading to D remain consistent.
3. Try **Duplicate face** and **Reversed face**. The same three edges now have three traversals each or two in the same direction. Inspect their arrows in the table.

## Scope

This local check uses shared vertex IDs in a triangle mesh. It cannot certify printability, detect intersections or tell whether all faces point inward together. The projection is fixed.

## Run the tests

From this folder with Node.js 20 or later, without additional packages

```sh
node test.mjs
```

The tests cover all four shapes, invalid triangles, cyclic permutations, reversal of every triangle and face order. The tests run the JavaScript embedded in the demo and check both languages with a small DOM stub.
