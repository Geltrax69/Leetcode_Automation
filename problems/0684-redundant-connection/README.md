# 0684. Redundant Connection

- **Difficulty:** Medium
- **Topics:** Depth-First Search, Breadth-First Search, Union-Find, Graph Theory
- **Link:** https://leetcode.com/problems/redundant-connection/
- **Five-a-day:** 2026-12-02 (source: leetcode-api-pied.vercel.app/problem)
- **Status:** Not started
- **Likes:** 7346

## Statement

In this problem, a tree is an **undirected graph** that is connected and has no cycles.

You are given a graph that started as a tree with `n` nodes labeled from `1` to `n`, with one additional edge added. The added edge has two **different** vertices chosen from `1` to `n`, and was not an edge that already existed. The graph is represented as an array `edges` of length `n` where `edges[i] = [ai, bi]` indicates that there is an edge between nodes `ai` and `bi` in the graph.

Return *an edge that can be removed so that the resulting graph is a tree of *`n`* nodes*. If there are multiple answers, return the answer that occurs last in the input.

**Example 1:**

```
**Input:** edges = [[1,2],[1,3],[2,3]]
**Output:** [2,3]
```

**Example 2:**

```
**Input:** edges = [[1,2],[2,3],[3,4],[1,4],[1,5]]
**Output:** [1,4]
```

**Constraints:**

- `n == edges.length`
- `3 <= n <= 1000`
- `edges[i].length == 2`
- `1 <= ai < bi <= edges.length`
- `ai != bi`
- There are no repeated edges.
- The given graph is connected.

## Example test cases

Not supplied by this mirror — see the examples in the statement above.

## Similar questions

- Redundant Connection II (Hard) — https://leetcode.com/problems/redundant-connection-ii/
- Accounts Merge (Medium) — https://leetcode.com/problems/accounts-merge/
- Maximum Employees to Be Invited to a Meeting (Hard) — https://leetcode.com/problems/maximum-employees-to-be-invited-to-a-meeting/
- Shortest Cycle in a Graph (Hard) — https://leetcode.com/problems/shortest-cycle-in-a-graph/

## Approach

- Pattern:
- Time:
- Space:

## Solution

- File: `solutions/python/0684-redundant-connection.py`
- Notes / mistakes made:
