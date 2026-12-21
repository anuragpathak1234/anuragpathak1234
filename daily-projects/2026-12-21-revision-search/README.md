# Revision Search

**Where in your notes did you cover shortest paths?** Search a Markdown file and get the matching passages, their line numbers and the words that matched. The program runs offline using only Python’s standard library.

## Try it

Run these commands from this folder with Python 3.9 or newer.

```sh
python3 search.py "shortest path graph"
python3 search.py "queue time slice" --top 1
python3 -m unittest -v
```

The first command searches [eight sample notes](notes.md) and prints the two best matches.

```text
Breadth-first search  [notes.md:1]  score 0.484
A queue visits graph vertices in layers. On an unweighted graph, the first visit gives the shortest path length in edges.
Matched words: graph, path, shortest
Depth-first search  [notes.md:4]  score 0.230
A stack tracks an unfinished path through a graph. Backtrack when the current vertex has no unvisited neighbors.
Matched words: graph, path
```

Both sections mention a graph and a path. Only the first contains **shortest**, which helps it rank higher. Each line number points to the section heading.

## How it works

1. [search.py](search.py) splits notes at each `## ` heading and counts words in the heading and body.
2. TF-IDF gives more weight to words repeated in one section and less to words found across many sections.
3. Cosine similarity compares the direction of the query and section vectors. Doubling every word in a section leaves its direction unchanged. The score measures weighted word overlap. It gives no guarantee that the passage answers your question.
4. The program returns sections with shared terms, breaking ties by source line. [The tests](test_search.py) include a hand-calculated similarity and one example query per topic.

This is the retrieval step you could use before passing passages to a language model. The tool itself quotes the notes and generates no answers.

## Use your own notes

Run `python3 search.py "your keywords" --notes course.md`. Use a separate `## Topic` heading followed by text for each passage. The simple parser skips the preamble and joins body lines. It assumes short, plain sections and rebuilds the index on each run.

**10-minute exercise.** Try searching for `BFS`. The sample uses the full name, and keyword search misses the abbreviation. Copy [notes.md](notes.md) to `practice.md`, add `(BFS)` and `(DFS)` to the first two headings, then run `python3 search.py "BFS" --notes practice.md`. Check that it finds the correct heading. Try the same for DFS.

Developed with AI assistance from ChatGPT. The example notes and queries were created for this demonstration.
