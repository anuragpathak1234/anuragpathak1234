# DigitLens

**Why does a handwritten 5 become a 9 when it moves one pixel?** DigitLens shows which five training images voted for each prediction. It also tests a simple way to handle digits that are slightly off-center.

[Try the live demo](https://anuragpathak1234.github.io/digitlens/) · [Download the offline demo](https://github.com/anuragpathak1234/anuragpathak1234/raw/refs/heads/main/digitlens/DigitLens.html) · [Open in Google Colab](https://colab.research.google.com/github/anuragpathak1234/anuragpathak1234/blob/main/digitlens/walkthrough.ipynb) · [View the notebook on GitHub](walkthrough.ipynb)

![On the first test image the prediction changes from 5 to 9 after a shift to the right, and returns to 5 with alignment.](experiment.svg)

## Try it in a minute

Open the [live drawing demo](https://anuragpathak1234.github.io/digitlens/) or the downloaded `DigitLens.html` in a browser. It includes the data and all the code it needs. Drawings stay on your device.

1. Start on image 1. All five neighbors vote for **5**.
2. Select **Right**. Four of the five closest examples now show a **9**.
3. Turn on **Alignment**. The same input gets five votes for **5** again.
4. Select **Reset example**, then **Find a mistake**. On image 37, three votes for 8 outnumber two votes for the true label, 6. Alignment still misses it.

Use **Draw your own** to try a new digit. Fill most of the height. The numbers beneath the examples show each training label and its distance from the input. Vote counts express agreement, so even five matching votes can be wrong.

## The experiment

The model uses **5-nearest neighbors** with a uniform vote. It compares all 64 pixels of the input with each training image. Squared Euclidean distance gives the same ranking as the square root and avoids computing it during the search.

For the stress test, the input moves one column left or right. Pixels outside the grid are lost and the empty edge is filled with zeros. In aligned mode, each reference image gets the best of three distances measured with the query at offsets −1, 0 and +1. A reference image can vote only once. Distance ties preserve training order, and vote ties favor the smaller label.

### Results on the same 360 held-out digits

| Input | Plain 5-NN | Aligned 5-NN | Plain macro F1 | Aligned macro F1 |
| --- | ---: | ---: | ---: | ---: |
| Original | 354/360 (98.33%) | 354/360 (98.33%) | 0.9830 | 0.9830 |
| One column left | 210/360 (58.33%) | 354/360 (98.33%) | 0.5608 | 0.9830 |
| One column right | 211/360 (58.61%) | 354/360 (98.33%) | 0.5602 | 0.9830 |

A baseline that always predicts the most common training label, 1, gets 36/360 (10%). Macro F1 gives each digit equal weight. [Full results](results.json) include confusion matrices with actual labels as rows, predicted labels as columns and zero-based test indices for every error.

**Trade-off.** Alignment recovers 143 correct classifications on the right-shift test at the cost of three distance calculations per training image. Each query still scans the full training set. The browser keeps just the five best matches during that scan.

**Limits.** This is a controlled test of horizontal shifts on small, preprocessed images. The split is random by image, so writers may appear on both sides. Accuracy on touchscreen sketches, unfamiliar writers, rotations and larger shifts remains unmeasured. A follow-up experiment could evaluate separate writers and measure latency as the number of reference images grows.

## Reproduce the results

The [short notebook](walkthrough.ipynb) runs independently. For the full implementation, start with Python 3.12 and a terminal.

```sh
git clone https://github.com/anuragpathak1234/anuragpathak1234.git
cd anuragpathak1234/digitlens
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python evaluate.py
python build_demo.py
python -m unittest -v
```

On Windows PowerShell use `.venv\Scripts\Activate.ps1` for the activation step. With Node.js 18 or newer, run `node test_web.js` to compare all 2,160 browser-model predictions with the Python results.

| File | Purpose |
| --- | --- |
| [digitlens.py](digitlens.py) | Stratified split, pixel shifts, distances and voting in NumPy |
| [evaluate.py](evaluate.py) | Baseline, six model runs and error analysis |
| [web/knn.js](web/knn.js) | JavaScript implementation with a running list of closest matches |
| [build_demo.py](build_demo.py) | Bundle the [interface](web) and both data partitions into one HTML file |
| [Python tests](test_digitlens.py) and [JavaScript tests](test_web.js) | Check the split, edge cases, agreement with scikit-learn, prediction parity and generated output |

## Data and credits

The project uses all 1,797 images from scikit-learn’s [load_digits](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html). The underlying images come from the original UCI test partition. This project makes its own stratified 1,437/360 split with seed 42. It is a separate experiment from the original UCI benchmark.

E. Alpaydin and C. Kaynak (1998), [Optical Recognition of Handwritten Digits](https://doi.org/10.24432/C50P49), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The demo encodes each image as a label followed by 64 base-17 pixel values. The examples are shifted and visualized for comparison.

Developed with AI assistance for implementation, testing and documentation.
