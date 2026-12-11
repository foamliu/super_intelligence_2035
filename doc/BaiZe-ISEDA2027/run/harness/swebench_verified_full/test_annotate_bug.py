import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/lib')

import numpy as np
import matplotlib.pyplot as plt

fig = plt.figure("test")

ax = fig.add_axes([0.13, 0.15, .8, .8])
ax.set_xlim(-5, 5)
ax.set_ylim(-3, 3)

xy_0 =np.array((-4, 1))
xy_f =np.array((-1, 1))
# this annotation is messed by later changing the array passed as xy kwarg
ax.annotate(text='', xy=xy_0, xytext=xy_f, arrowprops=dict(arrowstyle='<->'))
xy_0[1] = 3# <--this should NO LONGER update the arrow position after our fix

xy_0 =np.array((1, 1))
xy_f =np.array((4, 1))
# using a copy of the array helps spoting where the problem is
ax.annotate(text='', xy=xy_0.copy(), xytext=xy_f, arrowprops=dict(arrowstyle='<->'))
xy_0[1] = 3

# Save the figure to check
fig.savefig('/dev/shm/test_annotate_fix.png')

# Check the annotation positions
ann1 = ax.annotations[0]
print(f"First annotation xy: {ann1.xy}")
print(f"Expected: [-4, 1], Got: {ann1.xy}")
print(f"First annotation should have y=1: {ann1.xy[1] == 1}")

ann2 = ax.annotations[1]
print(f"\nSecond annotation xy: {ann2.xy}")
print(f"Expected: [1, 1], Got: {ann2.xy}")
print(f"Second annotation should have y=1: {ann2.xy[1] == 1}")

# Also test setting xy later
new_xy = np.array([2, 2])
ann1.xy = new_xy
new_xy[1] = 3
print(f"\nAfter setting ann1.xy to [2,2] then modifying original array to [2,3]:")
print(f"ann1.xy: {ann1.xy}")
print(f"Should still be [2,2]: {np.all(ann1.xy == [2,2])}")