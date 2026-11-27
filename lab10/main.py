#Сортировка слиянием
def merge(left, right): #сливаем два отсортированных списка в один отсортированный
    result = []
    i = j = 0
    while i < len(left) and j < len(right): #пока в обоих списках есть элементы берём меньший из двух
        if left[i] <= right[j]: #Сохраняет порядок равных элементов
            result.append(left[i])
            i += 1 #Сдвигаем указатель
        else:
            result.append(right[j])
            j += 1
    #Один из списков закончился, остаток другого отсортирован - дописываем целиком
    result.extend(left[i:])
    result.extend(right[j:])
    return result


def merge_sort(a):
    if len(a) <= 1:
        return a
    mid = len(a) // 2
    left = merge_sort(a[:mid])
    right = merge_sort(a[mid:])
    return merge(left, right)


if __name__ == "__main__":
    data = list(map(int, input().split()))
    n = data[0]
    arr = data[1:1 + n]
    print(*merge_sort(arr))
