def MergeSort(array, left, right):
    if left >= right: # segment of size one or less
        return
    
    mid = (left + right) // 2 # the middle of the array

    MergeSort(array,left,mid) # sorting the left half
    MergeSort(array,mid+1,right) # sorting the right half

    temp = []
    i,j = left,mid+1
    while i <= mid and j <= right: # joining sorted halves using two pointers algorithm
        if array[i] < array[j]:
            temp.append(array[i])
            i+=1
        else:
            temp.append(array[j])
            j+=1
    while i <= mid:
        temp.append(array[i])
        i+=1
    while j <= right:
        temp.append(array[j])
        j+=1
    
    for i in range(0,right-left+1): # updating the array
        array[left+i] = temp[i]

example = [1,6,3,8,2,5,4,7] # edit this list for your needed input
n = len(example)

print("List's contents before sorting: ")
print(*example, sep=' ')

MergeSort(example,0,n-1)

print("List's contents after sorting: ")
print(*example, sep=' ')

input()