#Пирамидальная
def heapify(a, n, i): #Идём вниз по дереву
    largest = i #Наибольший элемент - корень
    left = 2 * i + 1 #Левый ребёнок
    right = 2 * i + 2 #Правый ребёнок

    if left < n and a[left] > a[largest]: #Если левый существует и больше
        largest = left
    if right < n and a[right] > a[largest]: #Если правый существует и больше
        largest = right

    if largest != i: #Если наибольший не корень - меняем местами
        a[i], a[largest] = a[largest], a[i]
        heapify(a, n, largest)


def heap_sort(a):
    n = len(a)
    for i in range(n // 2 - 1, -1, -1): #Строим кучу, идём от последнего элемента, у которого есть дети, до корня
        heapify(a, n, i)
    for i in range(n - 1, 0, -1): #Переносим максимум в конец массива
        a[0], a[i] = a[i], a[0]
        heapify(a, i, 0)
    return a


if __name__ == "__main__":
    data = list(map(int, input().split()))
    n = data[0]
    arr = data[1:1 + n]
    print(*heap_sort(arr))
