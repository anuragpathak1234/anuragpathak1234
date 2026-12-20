# Lab Ticket Router

**Who should handle a lab issue?** This small Python classifier reads a short message and suggests a team for networking, printing or software. It can also leave the decision to a person. It runs offline and sends no tickets.

## Try it

From this folder, run these commands with Python 3.9 or newer. The standard library is enough.

```sh
python3 router.py "The printer is out of ink"
python3 router.py
python3 -m unittest -v
```

The first command prints `printing`. The second trains on [18 examples](train.csv) and checks predictions against [12 separate tickets](test.csv). All examples are fictional. The third runs the [tests](test_router.py).

## What happened?

```text
Always choosing network gets 4/12 correct
Network printer won't connect -> network (expected printing)
Spreadsheet freezes -> review (expected software)
12 tickets | 10 correct | 1 misrouted | 1 for review
```

The baseline always picks the most common training team. All three teams have six examples each, so alphabetical order breaks the tie. The model gets more tickets right, but two cases deserve attention.

- **Network printer.** The example assigns printer issues to printing. The words `network` and `connect` outweigh `printer` in this model. A real lab might need a policy for shared issues.
- **Spreadsheet freezes.** Neither word appears in training. The program returns `review` when it recognizes no words or when the top scores tie.

## How it works

[router.py](router.py) uses multinomial Naive Bayes. It counts words by team, treats Wi-Fi and WiFi alike, and drops common filler words. Each team starts with its share of training tickets. Each familiar word then contributes evidence based on how often that team has seen it.

Adding one to every word count keeps a single missing word from reducing a team's probability to zero. The code adds log probabilities to avoid multiplying many tiny numbers.

**Limits.** Word order is ignored. Even one familiar word can trigger a prediction. This tiny English example cannot establish accuracy on real support requests.

## 10-minute exercise

Copy `train.csv` to `trial.csv` and add the line `software,Spreadsheet formula error`. Run `python3 router.py --train trial.csv`. Which prediction changes? Since the change was inspired by a test result, use fresh examples for a fair evaluation of your revision.

Developed with AI assistance from ChatGPT.
