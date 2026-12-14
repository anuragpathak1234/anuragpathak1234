# Anurag Pathak

**B.Tech Computer Science · Lovely Professional University**

I’m looking for **machine learning and software engineering internships**. I use Python to investigate why models make mistakes and C++ and Java to practise algorithms.

[Daily projects](https://github.com/anuragpathak1234/anuragpathak1234/tree/main/daily-projects) · [Java](https://github.com/anuragpathak1234/javadsa) · [C++](https://github.com/anuragpathak1234/CPPDSA) · [Array problems](https://github.com/anuragpathak1234/Striver-A-Z)

## [DigitLens](https://github.com/anuragpathak1234/anuragpathak1234/tree/main/digitlens) · Python, NumPy, scikit-learn

**What makes a handwritten 5 look like a 9?** Moving the image one pixel changes which training examples are closest. DigitLens shows the five votes behind each prediction.

[![The first test digit is a 5. Moving it right changes the prediction to 9. Checking nearby positions restores the prediction to 5.](https://raw.githubusercontent.com/anuragpathak1234/anuragpathak1234/main/digitlens/experiment.svg)](https://github.com/anuragpathak1234/anuragpathak1234/tree/main/digitlens)

On 360 held-out digits, accuracy dropped from **98.33% to 58.61%** after a one-column shift right. Checking neighboring positions brought it back to **98.33%** on this test.

[Run in Colab](https://colab.research.google.com/github/anuragpathak1234/anuragpathak1234/blob/main/digitlens/walkthrough.ipynb) · [Download the drawing demo](https://github.com/anuragpathak1234/anuragpathak1234/raw/refs/heads/main/digitlens/DigitLens.html) · [Inspect the model](https://github.com/anuragpathak1234/anuragpathak1234/blob/main/digitlens/digitlens.py)

## [CampusRoute](https://github.com/anuragpathak1234/2D-ARRAY) · C++17, graph algorithms

**Is it worth walking six extra steps to avoid a crowd?** On a fictional campus, compare the shortest route with two alternatives that account for crowds and stairs.

[![The shortest route costs 26 points for 14 steps, the cheapest costs 20 points for 20 steps and the step-free detour costs 24 points for 24 steps.](https://raw.githubusercontent.com/anuragpathak1234/2D-ARRAY/main/campusroute/views/quad.svg)](https://github.com/anuragpathak1234/2D-ARRAY)

The planner uses Dijkstra’s algorithm. Its answers matched an independent Bellman–Ford implementation in **1,500 comparisons** across 500 randomly generated maps.

[Change the map in Colab](https://colab.research.google.com/github/anuragpathak1234/2D-ARRAY/blob/main/campusroute/try_it.ipynb) · [Read the planner](https://github.com/anuragpathak1234/2D-ARRAY/blob/main/campusroute/planner.hpp) · [Check the tests](https://github.com/anuragpathak1234/2D-ARRAY/blob/main/campusroute/test.cpp)

## More code to explore

| Problem | Language | Key idea |
| --- | --- | --- |
| [Split array largest sum](https://github.com/anuragpathak1234/javadsa/blob/main/BInarySearch/src/SplitArrayLargestSum.java) | Java | Search for the smallest feasible limit using binary search. |
| [N-Queens](https://github.com/anuragpathak1234/CPPDSA/blob/main/NQeen.cpp) | C++ | Place one queen per row and backtrack when a column or diagonal conflicts. |
| [Rotate an array](https://github.com/anuragpathak1234/Striver-A-Z/blob/main/ArrayQuestion/RotateBy1.cpp) | C++ | Shift elements in place while saving the first value. |
