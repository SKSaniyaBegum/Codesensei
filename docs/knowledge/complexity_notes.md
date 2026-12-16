# Time and Space Complexity

## Input size and growth
Complexity describes how resource use grows with input size, commonly written as n. Big-O notation gives an upper-growth description and ignores constant factors and lower-order terms; it is not a measurement of seconds on a particular computer.

## Common time growth rates
O(1) is constant work. O(log n) often comes from repeatedly halving a search range. O(n) means work grows proportionally with the number of items. O(n log n) is common in efficient comparison sorting. O(n^2) often results from two nested passes over the same n items.

## Cases and auxiliary space
Best, average, and worst cases can differ, so name the case being estimated. Auxiliary space means extra memory used by an algorithm, excluding the input itself. An in-place algorithm may use O(1) auxiliary space even though its input occupies O(n) memory. State assumptions when loops, data sizes, or early-exit behavior affect the estimate.
