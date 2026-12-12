# 0547. Number of Provinces

- **Difficulty:** Medium
- **Topics:** Depth-First Search, Breadth-First Search, Union-Find, Graph Theory
- **Link:** https://leetcode.com/problems/number-of-provinces/
- **Five-a-day:** 2026-12-02 (source: leetcode-api-pied.vercel.app/problem)
- **Status:** Not started
- **Likes:** 11522

## Statement

There are `n` cities. Some of them are connected, while some are not. If city `a` is connected directly with city `b`, and city `b` is connected directly with city `c`, then city `a` is connected indirectly with city `c`.

A **province** is a group of directly or indirectly connected cities and no other cities outside of the group.

You are given an `n x n` matrix `isConnected` where `isConnected[i][j] = 1` if the `i^th` city and the `j^th` city are directly connected, and `isConnected[i][j] = 0` otherwise.

Return *the total number of **provinces***.

**Example 1:**

```
**Input:** isConnected = [[1,1,0],[1,1,0],[0,0,1]]
**Output:** 2
```

**Example 2:**

```
**Input:** isConnected = [[1,0,0],[0,1,0],[0,0,1]]
**Output:** 3
```

**Constraints:**

- `1 <= n <= 200`
- `n == isConnected.length`
- `n == isConnected[i].length`
- `isConnected[i][j]` is `1` or `0`.
- `isConnected[i][i] == 1`
- `isConnected[i][j] == isConnected[j][i]`

## Example test cases

Not supplied by this mirror — see the examples in the statement above.

## Similar questions

- Number of Connected Components in an Undirected Graph (Medium) — https://leetcode.com/problems/number-of-connected-components-in-an-undirected-graph/
- Robot Return to Origin (Easy) — https://leetcode.com/problems/robot-return-to-origin/
- Sentence Similarity (Easy) — https://leetcode.com/problems/sentence-similarity/
- Sentence Similarity II (Medium) — https://leetcode.com/problems/sentence-similarity-ii/
- The Earliest Moment When Everyone Become Friends (Medium) — https://leetcode.com/problems/the-earliest-moment-when-everyone-become-friends/
- Detonate the Maximum Bombs (Medium) — https://leetcode.com/problems/detonate-the-maximum-bombs/

## Approach

- Pattern:
- Time:
- Space:

## Solution

- File: `solutions/python/0547-number-of-provinces.py`
- Notes / mistakes made:
