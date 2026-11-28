import sys
import math
# Input:
# O -> array of orange trees
# C -> array of Cactus trees
# S / S_i -> array of sprinklers
# R / R_i -> Radius of sprinklers
O = []
C = []
S = []
R = []

# Problem:
#  Select an arrangement of sprinklers such that
#  Restriction 1: All orange trees are watered
#  Restriction 2: Minimize number of cacti watered

# My intial thoughts reading throughout the problem, the initial restriction is a subset optimization/combinatrics search
# and the second restriction is a optimization problem. 

print("Please enter orange tree positions: ")
orange_inp = input().split()
for i in orange_inp:
    O.append(int(i))

if len(O) == 0:
    orange_tree_check = False
    assert orange_tree_check, "Trivial solution: no sprinklers turned on"

print("Please enter cactus tree positions: ")
cactus_inp = input().split()
for i in cactus_inp:
    C.append(int(i))

print("Please enter sprinkler positions: ")
sprinkler_inp = input().split()
for i in sprinkler_inp:
    S.append(int(i))

if len(S) == 0:
    orange_tree_check = False
    assert orange_tree_check, "Must have at least 1 sprinkler"

print("Please enter sprinkler radius: ")
radius_inp = input().split()
for i in radius_inp:
    R.append(int(i))

for i in R:
    if i < 0:
        orange_tree_check = False
        assert orange_tree_check, "Radius must be positive"


# I am assuming each tree/sprinkler gets its own unique position, I have made a discussion post to clarify
# Discussion post said it shouldn't matter
# Also the example given in explanation is wrong

# Part 1, all orange trees recieve water
# Failure conditions:
# If sprinklers can't cover every orange tree, early exit no solution
# If there is no orange tree, if there is no sprinkler, if radius is not positive

# Make an intervals array
Intervals = []

for i in range(0, len(S)):
    slice_interval = [S[i] - R[i] , S[i] + R[i]]
    Intervals.append(slice_interval)

# something is in interval if x <= i <= y

orange_tree_check = all(any(start <= tree <= end for start, end in Intervals) for tree in O)

assert orange_tree_check, "No solution, impossible to water all orange trees"


# Part 2, Minimize the number of cacti watered
# A greedy solution where you choose a sprinkler with the fewest cacti fails
# A counting solution had double count errors
# DP solution but instead of minimizing watered cacti, you maximize dry cacti and fix this set while checking for feasability
# Sprinklers that don't cover any orange tree should never be turned on

C = sorted(C)
C.insert(0, -math.inf)
C.append(math.inf)

# Consecutive dry cacti C[i] < C[j] form a gap, a sprinkler can only be turned on if it
# doesn't water any dry cactus (its whole interval fits strictly inside one gap)
# Every orange lies inside exactly one gap (positions are unique), so D is
# feasible if each orange is covered by some sprinkler that fits inside (C[i], C[j])

num_cacti = len(C) - 2 


def fits_in_gap(k, i, j):
    # sprinkler k waters nothing at or beyond C[i] and C[j]
    start, end = Intervals[k]
    return C[i] < start and end < C[j]


def gap_feasible(i, j):

    usable = [k for k in range(len(S)) if fits_in_gap(k, i, j)]
    for tree in O:
        if C[i] < tree < C[j]:
            if not any(Intervals[k][0] <= tree <= Intervals[k][1] for k in usable):
                return False
    return True


dp = [-math.inf] * len(C)
parent = [-1] * len(C)
dp[0] = 0

for j in range(1, len(C)):
    for i in range(j):
        if dp[i] == -math.inf:
            continue
        if gap_feasible(i, j) and dp[i] + 1 > dp[j]:
            dp[j] = dp[i] + 1
            parent[j] = i

# -1 to skip +inf
max_dry = dp[-1] - 1

# walk the parent path back to get the dry cacti, then turn on every
# sprinkler that fits inside one of the gaps and waters at least one orange
dry_chain = []

j = len(C) - 1
while j != -1:
    dry_chain.append(j)
    j = parent[j]
dry_chain.reverse()

selected = []

for a, b in zip(dry_chain, dry_chain[1:]):
    for k in range(len(S)):
        if fits_in_gap(k, a, b) and any(Intervals[k][0] <= tree <= Intervals[k][1] for tree in O):
            selected.append(k)

watered = []

for c in C[1:-1]:
    is_in_interval = False
    for k in selected:
        if Intervals[k][0] <= c <= Intervals[k][1]:
            is_in_interval = True
            break
    if is_in_interval:
        watered.append(c)



print("Sprinklers to turn on:", sorted(S[k] for k in selected))
print("Minimum Cacti watered:", (num_cacti - max_dry))


# TODO: See if 3 sat is faster because it should be able to be reduced to it


