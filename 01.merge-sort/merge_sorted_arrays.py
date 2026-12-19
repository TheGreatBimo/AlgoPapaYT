example1 = [1,3,6,8]
example2 = [2,4,5,7]

def merge_sorted_arrays(a, b):
    n_a = len(a)
    n_b = len(b)
    res = []
    i, j = 0, 0
    while i < n_a and j < n_b:
        if a[i] < b[j]:
            res.append(a[i])
            i+=1
        else:
            res.append(b[j])
            j+=1
    while i < n_a:
        res.append(a[i])
        i+=1
    while j < n_b:
        res.append(b[j])
        j+=1
    
    return res


print("Example list: ")
print(example1)
print(example2)

print('-'*20)

print("List merged using two-pointers algorithm: ")
print(merge_sorted_arrays(example1,example2))

input()