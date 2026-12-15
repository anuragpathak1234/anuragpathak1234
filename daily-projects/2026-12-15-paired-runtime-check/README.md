# Paired Runtime Check

**Can code win on three of five inputs and still take longer overall?** This Python tool compares two versions of a program on the same test cases. It cleans timings copied from different tools and shows where a change helped or hurt.

## Run it

From this directory, use Python 3.9 or newer. The standard library is enough.

```sh
python3 compare.py
python3 -m unittest -v
```

To analyze your own file, run `python3 compare.py results.csv`. Follow [sample.csv](sample.csv) and use the header `case_id,version,elapsed`. Each input needs a `before` and an `after` row. Row order doesn't matter.

## Example with synthetic timings

```text
Invalid rows: 1 | Duplicate rows: 1
Skipped mixed (conflicting readings)
Skipped sparse (missing after)

Case      Before (ms)  After (ms)  Saved (ms)
random         21.000      21.000      +0.000
repeated       30.000      50.000     -20.000
reversed       10.000       8.500      +1.500
sorted         15.000      12.000      +3.000
tiny           12.000       8.000      +4.000

5 pairs | 3 faster | 1 tied | 1 slower
Median saved: +1.500 ms
Mean saved:   -2.300 ms
Total saved:  -11.500 ms
```

Saved time equals **before minus after**. The three improvements save 8.5 ms together. The repeated-value case costs an extra 20 ms, so running each input once takes 11.5 ms longer. The median describes the middle change, while the total captures the full cost of that slowdown.

## How the comparison stays fair

- Convert seconds (`s`), milliseconds (`ms`) and microseconds (`us`) to milliseconds. Use nonnegative decimal numbers up to 20 characters, including the decimal point.
- Group by case ID and version. The two readings `8000 us` and `0.008 s` for the same case and version count once.
- Discard invalid rows. Skip a case if one side is missing or if either side has conflicting valid times. Check these exclusions before drawing conclusions.

**Limits.** The tool reads recorded timings. It cannot check whether both runs used the same machine or produced correct answers. Each pair has equal weight. Give repeated trials distinct matching IDs such as `sorted-1` and `sorted-2`. The display rounds to 0.001 ms.

**10-minute exercise.** Print the case with the biggest slowdown. Look for the smallest negative saving. Add a test for a run where every case improves or ties.

Built with AI assistance from ChatGPT. All example timings are fictional.
