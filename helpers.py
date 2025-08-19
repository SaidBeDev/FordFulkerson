# Helpers file
import numpy as np

def check_array_elem(elem, arr):
    arr = np.array(arr)
    dims = arr.shape

    flattened_arr = arr.flatten()

    return elem in flattened_arr


def is_null(arr):
    arr = np.array(arr)
    dims = arr.shape

    flattened_arr = arr.flatten()

    for elem in flattened_arr:

        if elem != 0:
            return False
    return True


ar = [[0, 0, 0], [0, 0, 0]]

print(is_null(ar))