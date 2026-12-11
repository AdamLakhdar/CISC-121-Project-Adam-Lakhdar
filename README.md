# CISC-121-Project-Adam-Lakhdar

# Shuttle Stop Crowd Ranking — Merge Sort Visualizer

## Chosen Problem

**Shuttle Stop Crowd Ranking (Problem #2).** Campus has one extra shuttle and several stops with different crowd sizes. The app ranks the stops from most crowded to least crowded so you can see where the extra shuttle should go, and shows every step of the sort as it happens.

## Chosen Algorithm: Merge Sort

**Why it fits:**
- **It's stable.** When two stops have the same crowd count, merge sort keeps them in the order they were entered. Ties are common here (two stops can both have 42 people), so the ranking is predictable and easy to explain. Quick sort isn't stable, so tied stops could come out in a random-looking order.
- **It's always O(n log n).** Quick sort can drop to O(n²) on bad pivots (for example, if the list is already sorted). Merge sort has no bad cases, which matters because crowd counts are often already roughly in order.
- **It's easy to show visually.** Splitting the list into halves and merging them back is easy to follow with coloured bars.

**Assumptions and preconditions:**
- Each stop has a name and a crowd count that is a **whole number from 0 to 1000**. The app checks this and shows an error message if not.
- The input doesn't need to be sorted. Merge sort works on any order.
- Between 1 and 20 stops are allowed, so the bars stay readable.
- If counts are tied, the stop typed first ranks higher (stability).

**What the user sees during the simulation:**

Colour and Meaning 
|---|---|
Blue: The left half of the section being worked on |
Orange:The right half of the section being worked on |
Green : Stops that have just been merged into sorted order (or the whole list once finished) |
Grey: Stops not involved in the current step |

Each step also has a short explanation. On merge steps it lists every comparison made (for example, "Stauffer Library (42) vs ARC (18) → Stauffer Library goes next").

**Data structure:** a Python `list` of `dict`s, e.g. `{"name": "ARC", "crowd": 18}`. Crowd counts are `int`s and names are `str`s.

> The sort is implemented by hand. `sorted()` and `list.sort()` are **not** used in `app.py`. `sorted()` only appears in `test_app.py` to check the answers.

## Demo

| Mid-sort (merging two halves) | Final result |
|---|---|
| ![Merge step](screenshots/merge_step.png) | ![Final result](screenshots/final_result.png) |

Bad input gives a clear error message:

![Bad input](screenshots/bad_input.png)

## Problem Breakdown & Computational Thinking

### Flowchart

```mermaid
flowchart TD
    A[User types stops or clicks Generate random stops] --> B[Click Run Merge Sort]
    B --> C{Is the input valid?}
    C -- No --> D[Show error message] --> A
    C -- Yes --> E[Merge sort the list and record every step]
    E --> F{Section has 1 stop or fewer?}
    F -- Yes --> G[Already sorted, return]
    F -- No --> H[Split into left and right halves]
    H --> I[Sort left half] --> J[Sort right half]
    J --> K[Merge: compare the fronts, take the bigger crowd]
    K --> F
    G --> L[User clicks Next / Previous to replay steps]
    L --> M[Last step: show ranking + which stop gets the shuttle]
```

### Decomposition
- **Parse the input:** read each line, split on the comma, and check the name and number.
- **Split:** find the middle of the current section and divide it into a left and a right half.
- **Recurse:** sort each half the same way until each piece has one stop.
- **Merge:** combine two sorted halves into one sorted section.
- **Record:** save a snapshot after each split and merge so the GUI can replay it.
- **Display:** draw the snapshot as coloured bars, then show the final ranking and recommendation.

### Pattern Recognition
- The same **split → sort left → sort right → merge** pattern repeats at every level until the pieces are single stops.
- Inside every merge the same comparison repeats: look at the front stop of each half, move the busier one into the list, and advance in that half.
- When one half runs out, the rest of the other half is copied over unchanged.

### Abstraction
- **Shown:** the current section (blue/orange halves), which stops just got merged (green), each comparison in plain English, and a step counter.
- **Hidden:** the recursion call stack, the temporary `left_part` / `right_part` lists, and the index variables (`i`, `j`, `k`). They matter to the code but would clutter the visual for a non-expert.
- Bars are scaled to the biggest crowd so you can compare sizes at a glance.

### Algorithm Design (Input → Process → Output)
- **Input:** a Gradio textbox with one `Stop name, number` per line, or a random dataset from the slider + button.
- **Process:** `parse_stops()` validates the input, then `merge_sort()` sorts a copy of the list (descending by crowd) and returns the sorted list plus a list of step snapshots.
- **Output:** a Gradio HTML bar chart for the current step, a step explanation, Next/Previous/Skip buttons, and on the last step a ranked table with the recommended stop (including a note if stops are tied).

## Steps to Run

**Locally:**
```bash
git clone <your-repo-link>
cd <repo-folder>
pip install -r requirements.txt
python app.py
```
Then open http://localhost:7860.

**Run the tests:**
```bash
python test_app.py
```

**Deploy on Render:** create a new Web Service from this repo with:
- Build command: `pip install -r requirements.txt`
- Start command: `python app.py`

The app reads Render's `PORT` environment variable automatically.

## Render Link

https://cisc-121-shuttle-ranking-adam-lakhdar.onrender.com/

## Testing

All tests are in `test_app.py` (run with `python test_app.py`). Each sorting test compares the merge sort output to Python's `sorted()` as the expected answer.

| Test | Input | Expected | Actual |
|---|---|---|---|
| Typical list | A 12, B 40, C 3, D 25 | B, D, A, C | ✅ B, D, A, C |
| Single stop | A 5 | A | ✅ A |
| Two stops | A 1, B 9 | B, A | ✅ B, A |
| Already sorted | 50, 30, 10 | same order | ✅ same order |
| Reverse sorted | 10, 30, 50 | 50, 30, 10 | ✅ 50, 30, 10 |
| All the same | four stops of 7 | original order | ✅ original order |
| Ties keep input order | A 20, B 42, C 20, D 42 | B, D, A, C | ✅ B, D, A, C |
| Zeros | A 0, B 0, C 3 | C, A, B | ✅ C, A, B |
| Max size | 20 random stops | correctly sorted | ✅ |
| 200 random lists | sizes 1–20 | match `sorted()` | ✅ all match |
| Original unchanged | A 3, B 9 | input list not modified | ✅ |
| Blank lines / extra spaces | `ARC, 18\n\nGoodes Hall , 35 ` | parsed fine | ✅ |

**Bad input (error messages):**

| Input | Message shown |
|---|---|
| (empty) | Please enter at least one stop, like: ARC, 18 |
| `ARC 18` | Line 1 ("ARC 18") should look like: Stop name, number |
| `ARC, 18, 4` | Line 1 ("ARC, 18, 4") should look like: Stop name, number |
| `ARC, lots` | Line 1: "lots" is not a whole number. |
| `ARC, 4.5` | Line 1: "4.5" is not a whole number. |
| `ARC, -3` | Line 1: crowd count can't be negative. |
| `, 12` | Line 1 is missing a stop name. |
| `ARC, 5000` | Line 1: 5000 people is too many (max is 1000). |
| 21 stops | You entered 21 stops. Please use 20 or fewer. |

All tests passed. Screenshots of real runs are in the Demo section above.

## Author & AI Acknowledgment

**Author:** Adam Lakhdar, CISC 121, Queen's University

**AI use (Level 4):**I used Claude (Anthropic) to help draft the app code, the test file, and the structure of this README. I reviewed, ran, and tested all of the code myself and understand how each part works.

**Sources:**
- Gradio documentation: https://www.gradio.app/docs
- CISC 121 course notes on Merge Sort
- VisuAlgo sorting visualizations (for ideas): https://visualgo.net/en/sorting
