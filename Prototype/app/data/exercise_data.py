"""The exercise bank. Each exercise has visible examples (shown to the student)
and hidden cases (used for grading and for the leak guard; never sent to the
browser). Expected values must be plain JSON types.

To add an exercise, append one ``ex(...)`` call. ``tests/test_sandbox_grading.py``
checks that the reference solution passes every case and the starter does not.
"""

V, H = True, False  # visible / hidden case markers


def ex(id, title, concept, difficulty, statement, entry_point, starter, reference, cases):
    return {
        "id": id, "title": title, "concept": concept, "difficulty": difficulty,
        "statement": statement.strip(), "entry_point": entry_point,
        "starter": starter.strip("\n") + "\n", "reference": reference.strip("\n") + "\n",
        "cases": [{"args": a, "expected": e, "visible": v} for a, e, v in cases],
    }


EXERCISES = [
    ex("sum_even", "Sum of even numbers", "loops", 1,
       "Write `sum_even(nums)` that returns the sum of all the even numbers in the list `nums`. "
       "Return 0 if there are none.",
       "sum_even",
       "def sum_even(nums):\n    # your code here\n    pass",
       "def sum_even(nums):\n    total = 0\n    for n in nums:\n        if n % 2 == 0:\n            total += n\n    return total",
       [([[1, 2, 3, 4]], 6, V), ([[]], 0, V), ([[1, 3, 5]], 0, H), ([[2, 4, 6, 8]], 20, H),
        ([[-2, -3, 4]], 2, H), ([[0]], 0, H), ([[10]], 10, H)]),

    ex("count_vowels", "Count the vowels", "strings", 1,
       "Write `count_vowels(text)` that returns how many vowels (a, e, i, o, u) the string contains. "
       "Ignore case.",
       "count_vowels",
       "def count_vowels(text):\n    # your code here\n    pass",
       "def count_vowels(text):\n    count = 0\n    for ch in text.lower():\n        if ch in 'aeiou':\n            count += 1\n    return count",
       [(["Hello"], 2, V), ([""], 0, V), (["rhythm"], 0, H), (["AEIOU"], 5, H),
        (["Python Programming"], 4, H), (["Why? Yes!"], 1, H)]),

    ex("is_palindrome", "Palindrome check", "strings", 2,
       "Write `is_palindrome(text)` that returns True if the text reads the same forwards and "
       "backwards, ignoring case, spaces and punctuation, and False otherwise.",
       "is_palindrome",
       "def is_palindrome(text):\n    # your code here\n    pass",
       "def is_palindrome(text):\n    cleaned = [c.lower() for c in text if c.isalnum()]\n    return cleaned == cleaned[::-1]",
       [(["Racecar"], True, V), (["hello"], False, V),
        (["A man, a plan, a canal: Panama"], True, H), ([""], True, H), (["ab"], False, H),
        (["No lemon, no melon"], True, H)]),

    ex("fizzbuzz", "FizzBuzz", "loops", 1,
       "Write `fizzbuzz(n)` that returns a list of strings for the numbers 1 to n: "
       "'Fizz' for multiples of 3, 'Buzz' for multiples of 5, 'FizzBuzz' for multiples of both, "
       "otherwise the number as a string.",
       "fizzbuzz",
       "def fizzbuzz(n):\n    # your code here\n    pass",
       "def fizzbuzz(n):\n    out = []\n    for i in range(1, n + 1):\n        if i % 15 == 0:\n            out.append('FizzBuzz')\n        elif i % 3 == 0:\n            out.append('Fizz')\n        elif i % 5 == 0:\n            out.append('Buzz')\n        else:\n            out.append(str(i))\n    return out",
       [([5], ["1", "2", "Fizz", "4", "Buzz"], V), ([0], [], V),
        ([15], ["1", "2", "Fizz", "4", "Buzz", "Fizz", "7", "8", "Fizz", "Buzz", "11", "Fizz", "13", "14", "FizzBuzz"], H),
        ([3], ["1", "2", "Fizz"], H), ([1], ["1"], H)]),

    ex("factorial", "Factorial", "recursion", 1,
       "Write `factorial(n)` that returns n! (n factorial) for a whole number n >= 0. "
       "Remember that 0! is 1.",
       "factorial",
       "def factorial(n):\n    # your code here\n    pass",
       "def factorial(n):\n    if n <= 1:\n        return 1\n    return n * factorial(n - 1)",
       [([5], 120, V), ([0], 1, V), ([1], 1, H), ([3], 6, H), ([10], 3628800, H), ([7], 5040, H)]),

    ex("fibonacci", "Fibonacci number", "recursion", 2,
       "Write `fibonacci(n)` that returns the n-th Fibonacci number, where fibonacci(0) = 0, "
       "fibonacci(1) = 1 and every later number is the sum of the previous two.",
       "fibonacci",
       "def fibonacci(n):\n    # your code here\n    pass",
       "def fibonacci(n):\n    a, b = 0, 1\n    for _ in range(n):\n        a, b = b, a + b\n    return a",
       [([0], 0, V), ([1], 1, V), ([2], 1, H), ([10], 55, H), ([15], 610, H), ([20], 6765, H)]),

    ex("second_largest", "Second largest value", "lists", 2,
       "Write `second_largest(nums)` that returns the second largest DISTINCT value in the list. "
       "Return None if the list has fewer than two distinct values.",
       "second_largest",
       "def second_largest(nums):\n    # your code here\n    pass",
       "def second_largest(nums):\n    distinct = sorted(set(nums))\n    if len(distinct) < 2:\n        return None\n    return distinct[-2]",
       [([[3, 1, 4, 1, 5]], 4, V), ([[7]], None, V), ([[5, 5, 5]], None, H), ([[1, 2]], 1, H),
        ([[-1, -5, -3]], -3, H), ([[10, 9, 10, 8]], 9, H)]),

    ex("word_count", "Word frequencies", "dictionaries", 2,
       "Write `word_count(text)` that returns a dictionary mapping each word to how many times it "
       "appears. Words are separated by spaces; ignore case and strip the punctuation . , ! ? from "
       "the ends of words.",
       "word_count",
       "def word_count(text):\n    # your code here\n    pass",
       "def word_count(text):\n    counts = {}\n    for raw in text.split():\n        word = raw.strip('.,!?').lower()\n        if word:\n            counts[word] = counts.get(word, 0) + 1\n    return counts",
       [(["the cat and the hat"], {"the": 2, "cat": 1, "and": 1, "hat": 1}, V), ([""], {}, V),
        (["Hello, hello!"], {"hello": 2}, H), (["a b a"], {"a": 2, "b": 1}, H),
        (["Wow! Wow? wow."], {"wow": 3}, H)]),

    ex("reverse_words", "Reverse the word order", "strings", 1,
       "Write `reverse_words(sentence)` that returns the sentence with the order of its words "
       "reversed, separated by single spaces.",
       "reverse_words",
       "def reverse_words(sentence):\n    # your code here\n    pass",
       "def reverse_words(sentence):\n    words = sentence.split()\n    return ' '.join(reversed(words))",
       [(["the sky is blue"], "blue is sky the", V), ([""], "", V), (["hello"], "hello", H),
        (["  a  b "], "b a", H), (["one two three"], "three two one", H)]),

    ex("flatten", "Flatten nested lists", "recursion", 3,
       "Write `flatten(nested)` that takes a list which may contain other lists (nested to any "
       "depth) and returns one flat list of all the non-list items, in order.",
       "flatten",
       "def flatten(nested):\n    # your code here\n    pass",
       "def flatten(nested):\n    flat = []\n    for item in nested:\n        if isinstance(item, list):\n            flat.extend(flatten(item))\n        else:\n            flat.append(item)\n    return flat",
       [([[1, [2, 3], [4, [5]]]], [1, 2, 3, 4, 5], V), ([[]], [], V), ([[[[1]]]], [1], H),
        ([[1, 2, 3]], [1, 2, 3], H), ([[[], [1], [[], 2]]], [1, 2], H)]),

    ex("is_prime", "Prime number test", "loops", 2,
       "Write `is_prime(n)` that returns True if n is a prime number and False otherwise. "
       "Numbers below 2 are not prime.",
       "is_prime",
       "def is_prime(n):\n    # your code here\n    pass",
       "def is_prime(n):\n    if n < 2:\n        return False\n    i = 2\n    while i * i <= n:\n        if n % i == 0:\n            return False\n        i += 1\n    return True",
       [([7], True, V), ([1], False, V), ([2], True, H), ([0], False, H), ([15], False, H),
        ([97], True, H), ([100], False, H), ([-5], False, H)]),

    ex("merge_sorted", "Merge two sorted lists", "lists", 3,
       "Write `merge_sorted(a, b)` that merges two lists that are already sorted in ascending order "
       "into one new sorted list.",
       "merge_sorted",
       "def merge_sorted(a, b):\n    # your code here\n    pass",
       "def merge_sorted(a, b):\n    i = j = 0\n    out = []\n    while i < len(a) and j < len(b):\n        if a[i] <= b[j]:\n            out.append(a[i])\n            i += 1\n        else:\n            out.append(b[j])\n            j += 1\n    out.extend(a[i:])\n    out.extend(b[j:])\n    return out",
       [([[1, 3, 5], [2, 4, 6]], [1, 2, 3, 4, 5, 6], V), ([[], [1]], [1], V),
        ([[1, 1], [1]], [1, 1, 1], H), ([[1, 2, 3], []], [1, 2, 3], H), ([[5], [1, 2, 3]], [1, 2, 3, 5], H),
        ([[-3, 0], [-1, 2]], [-3, -1, 0, 2], H)]),
]
