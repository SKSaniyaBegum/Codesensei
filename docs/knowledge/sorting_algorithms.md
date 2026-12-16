# Sorting Algorithms

## Bubble sort
Bubble sort compares adjacent items and swaps them when they are out of order. Each pass moves a large item toward the end of the remaining unsorted portion. For n items, the average and worst-case time complexity is O(n^2). With an early-exit check that stops when a pass makes no swaps, the best case is O(n); without that check, even an already sorted list still takes O(n^2). The usual adjacent-swap version is in-place and stable, using O(1) auxiliary space.

## Insertion and selection sort
Insertion sort grows a sorted prefix by shifting larger items to make room. It takes O(n) time in the best case when input is already sorted, and O(n^2) in the average and worst cases; its auxiliary space is O(1). Selection sort repeatedly finds the smallest remaining item and places it next. Its time is O(n^2) in best, average, and worst cases, with O(1) auxiliary space.

## Merge sort
Merge sort divides the items into smaller parts, sorts those parts, and merges them. Its time complexity is O(n log n) in best, average, and worst cases. A typical array implementation uses O(n) auxiliary space for merging. Complexity claims depend on the algorithm variant and its implementation.
