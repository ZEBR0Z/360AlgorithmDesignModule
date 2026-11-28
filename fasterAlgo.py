import sys
import math
import bisect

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

# This is the Red-Blue Set Cover problem (RBSC)
# From the research paper blue points = orange trees (must cover), red points = cacti (minimize), objects = sprinkler intervals
# RBSC is NP-hard in general but on a line with intervals it is polynomial (Section 3 theorem 1 of reserach paper)

print("Please enter orange tree positions: ")
orange_inp = input().split()
for i in orange_inp:
    O.append(int(i))

if len(O) == 0:
    orange_tree_check = False
    assert orange_tree_check, "Trivial solution: No sprinklers turned on"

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


# Part 1, all orange trees recieve water (same as baseline)

# Make an intervals array
Intervals = []

for i in range(0, len(S)):
    slice_interval = [S[i] - R[i] , S[i] + R[i]]
    Intervals.append(slice_interval)

# something is in interval if x <= i <= y

orange_tree_check = all(any(start <= tree <= end for start, end in Intervals) for tree in O)

assert orange_tree_check, "No solution, impossible to water all orange trees"


# Part 2, Minimize the number of cacti watered
# Observation from the paper: there is always an optimal answer where no chosen interval
# is completely inside another chosen interval (the inner one is useless, removing it never waters more cacti)
# So the chosen sprinklers can be lined up with left ends AND right ends both increasing, and picking them is like walking a path from left to right similar to shortest path in a directed graph (with no cycles)

# Nodes = sprinklers sorted by left end, plus a dummy sprinkler before everything (source)
# and one after everything (sink). Neither dummy waters anything
order = sorted(range(len(S)), key=lambda k: (Intervals[k][0], Intervals[k][1]))

nodes = [[-math.inf, -math.inf]]
for k in order:
    nodes.append(Intervals[k])
nodes.append([math.inf, math.inf])

sink = len(nodes) - 1

# Preprocessing (the paper's CB and CR arrays)
# For every endpoint store how many oranges/cacti are to the left of it, 
#  counting the trees in any range between two endpoints is just a subtraction which = O(1) per edge
# Paper counts points "to the left of" an endpoint, but our intervals include their ends so we have
#  two versions count <= x (for right ends) and count < x (for left ends)
O = sorted(O)
C = sorted(C)

orange_upto_r = []   
orange_before_l = []  
cactus_upto_r = []    
cactus_before_l = []  

for l, r in nodes:
    orange_upto_r.append(bisect.bisect_right(O, r))
    orange_before_l.append(bisect.bisect_left(O, l))
    cactus_upto_r.append(bisect.bisect_right(C, r))
    cactus_before_l.append(bisect.bisect_left(C, l))


def edge_cost(i, j):
    # Cost of the edge node i to node j = number of new cacti that j waters, No cost if no edge
    # New cacti are only the ones past i's right end, so a cactus is never double counted
    l_i, r_i = nodes[i]
    l_j, r_j = nodes[j]

    if j == sink:
        if orange_upto_r[i] == len(O):
            return 0
        return None

    if not (l_i < l_j and r_i < r_j):
        return None

    if l_j <= r_i:
        # Partial overlap: l_i < l_j <= r_i < r_j
        # (iii) j has to water an orange in (r_i, r_j], otherwise j is pointless
        if orange_upto_r[j] - orange_upto_r[i] == 0:
            return None
        
        return cactus_upto_r[j] - cactus_upto_r[i]
    
    else:

        # (ii) no orange can be stuck in the dry gap (r_i, l_j)
        if orange_before_l[j] - orange_upto_r[i] != 0:
            return None
        
        # (iii) j has to water some orange in [l_j, r_j]
        if orange_upto_r[j] - orange_before_l[j] == 0:
            return None
        
        # new cacti are all of j's cacti [l_j, r_j]
        return cactus_upto_r[j] - cactus_before_l[j]


# Shortest path from source to sink
# Nodes are sorted by left end and edges only go to a bigger left end
dist = [math.inf] * len(nodes)
parent = [-1] * len(nodes)
dist[0] = 0

for j in range(1, len(nodes)):
    for i in range(j):
        if dist[i] == math.inf:
            continue
        cost = edge_cost(i, j)
        if cost is not None and dist[i] + cost < dist[j]:
            dist[j] = dist[i] + cost
            parent[j] = i

selected = []

j = parent[sink]
while j > 0:
    selected.append(order[j - 1])
    j = parent[j]


print("Sprinklers to turn on:", sorted(S[k] for k in selected))
print("Minimum Cacti watered:", dist[sink])

