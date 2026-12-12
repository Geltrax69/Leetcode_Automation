# 0875. Koko Eating Bananas

- **Difficulty:** Medium
- **Topics:** Array, Binary Search
- **Link:** https://leetcode.com/problems/koko-eating-bananas/
- **Five-a-day:** 2026-12-01 (source: leetcode-api-pied.vercel.app/problem)
- **Status:** Not started
- **Likes:** 14569

## Statement

Koko loves to eat bananas. There are `n` piles of bananas, the `i^th` pile has `piles[i]` bananas. The guards have gone and will come back in `h` hours.

Koko can decide her bananas-per-hour eating speed of `k`. Each hour, she chooses some pile of bananas and eats `k` bananas from that pile. If the pile has less than `k` bananas, she eats all of them instead and will not eat any more bananas during this hour.

Koko likes to eat slowly but still wants to finish eating all the bananas before the guards return.

Return the **minimum** integer `k` such that she can eat all the bananas **within** `h` hours.

**Example 1:**

**Input:** piles = [3,6,7,11], h = 8

**Output:** 4

**Explanation:**

At a speed of 4 bananas per hour, Koko takes 1, 2, 2, and 3 hours to finish the respective piles, totaling 8 hours.

**Example 2:**

**Input:** piles = [30,11,23,4,20], h = 5

**Output:** 30

**Explanation:**

Koko must finish each pile in exactly 1 hour, so her minimum eating speed must be 30 bananas per hour.

**Example 3:**

**Input:** piles = [30,11,23,4,20], h = 6

**Output:** 23

**Explanation:**

At a speed of 23 bananas per hour, Koko takes 2 hours for the first pile and 1 hour for each remaining pile, totaling 6 hours.

**Constraints:**

- `1 <= piles.length <= 10^4`
- `piles.length <= h <= 10^9`
- `1 <= piles[i] <= 10^9`

## Example test cases

Not supplied by this mirror — see the examples in the statement above.

## Similar questions

- Minimize Max Distance to Gas Station (Hard) — https://leetcode.com/problems/minimize-max-distance-to-gas-station/
- Maximum Candies Allocated to K Children (Medium) — https://leetcode.com/problems/maximum-candies-allocated-to-k-children/
- Minimized Maximum of Products Distributed to Any Store (Medium) — https://leetcode.com/problems/minimized-maximum-of-products-distributed-to-any-store/
- Frog Jump II (Medium) — https://leetcode.com/problems/frog-jump-ii/
- Minimum Time to Repair Cars (Medium) — https://leetcode.com/problems/minimum-time-to-repair-cars/

## Approach

- Pattern:
- Time:
- Space:

## Solution

- File: `solutions/python/0875-koko-eating-bananas.py`
- Notes / mistakes made:
