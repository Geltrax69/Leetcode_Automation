# 2086. Minimum Number of Food Buckets to Feed the Hamsters

- **Difficulty:** Medium
- **Topics:** String, Dynamic Programming, Greedy
- **Link:** https://leetcode.com/problems/minimum-number-of-food-buckets-to-feed-the-hamsters/
- **Daily:** 2026-12-07 (source: alfa-leetcode-api.onrender.com/daily)
- **Status:** Not started
- **Likes:** 593

## Statement

You are given a **0-indexed** string `hamsters` where `hamsters[i]` is either:

- `'H'` indicating that there is a hamster at index `i`, or
- `'.'` indicating that index `i` is empty.

You will add some number of food buckets at the empty indices in order to feed the hamsters. A hamster can be fed if there is at least one food bucket to its left or to its right. More formally, a hamster at index `i` can be fed if you place a food bucket at index `i - 1` **and/or** at index `i + 1`.

Return *the minimum number of food buckets you should **place at empty indices** to feed all the hamsters or *`-1`* if it is impossible to feed all of them*.

**Example 1:**

```
**Input:** hamsters = "H..H"
**Output:** 2
**Explanation:** We place two food buckets at indices 1 and 2.
It can be shown that if we place only one food bucket, one of the hamsters will not be fed.
```

**Example 2:**

```
**Input:** hamsters = ".H.H."
**Output:** 1
**Explanation:** We place one food bucket at index 2.
```

**Example 3:**

```
**Input:** hamsters = ".HHH."
**Output:** -1
**Explanation:** If we place a food bucket at every empty index as shown, the hamster at index 2 will not be able to eat.
```

**Constraints:**

- `1 <= hamsters.length <= 10^5`
- `hamsters[i]` is either`'H'` or `'.'`.

## Hints

1. When is it impossible to feed all the hamsters?
2. When one or more hamsters do not have an empty space adjacent to it.
3. Assuming all previous hamsters are fed. If there is a hamster at index i and you are able to place a bucket at index i - 1 or i + 1, where should you put it?
4. It is always better to place a bucket at index i + 1 because it can feed the next hamster as well.

## Example test cases (raw input lines)

```
"H..H"
".H.H."
".HHH."
```

## Similar questions

- Maximum Number of People That Can Be Caught in Tag (Medium) — https://leetcode.com/problems/maximum-number-of-people-that-can-be-caught-in-tag/
- Brightest Position on Street (Medium) — https://leetcode.com/problems/brightest-position-on-street/

## Approach

- Pattern:
- Time:
- Space:

## Solution

- File: `solutions/python/2086-minimum-number-of-food-buckets-to-feed-the-hamsters.py`
- Notes / mistakes made:
