# Python Basics

## Values and expressions
Python values have types such as integers, floating-point numbers, strings, and booleans. A variable name refers to a value; assigning a new value changes what that name refers to. An expression combines values and operators to produce a result.

## Conditions, loops, and functions
An if/elif/else statement selects a path based on a condition. A for loop visits each item in an iterable, while a while loop repeats as long as its condition is true. A function groups reusable work, accepts parameters, and can return a result.

## Lists
A Python list is an ordered, mutable sequence: items keep their positions and the list can be changed. Indexes start at zero. Reading an item by index takes constant time, O(1); checking whether a value is present takes linear time, O(n), because items may need to be checked one by one. Appending to the end is O(1) on average, while inserting near the start is O(n) because later items shift. Lists can contain values of different types, though using one consistent kind often makes programs easier to understand.

## Strings
Strings are ordered sequences of characters, but strings are immutable: an operation that appears to change a string creates a new string. Indexing reads one character, and concatenating many strings repeatedly may copy earlier characters; collecting pieces and joining them can be more efficient.
