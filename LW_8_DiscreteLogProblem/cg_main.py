import sys
import math

g, h, q = [int(i) for i in input().split()]

m = math.isqrt(q) + 1

g_j = dict()

leftside = 1
for j in range(m):
    if leftside not in g_j:
        g_j[leftside] = j

    leftside = (leftside * g) % q

x = 0
const = pow(g, -m, q)
rightside = h
for i in range(m):
    if rightside in g_j:
        j = g_j[rightside]
        x = i*m + j
        break

    rightside = (rightside * const) % q

print(x)
