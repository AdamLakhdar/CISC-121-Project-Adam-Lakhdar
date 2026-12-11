# Shuttle Stop Crowd Ranking - Merge Sort Visualizer
# CISC 121 Project
#
# The user enters campus shuttle stops and how crowded each one is.
# The app sorts the stops from MOST crowded to LEAST crowded using
# Merge Sort (written by hand, no sorted() or list.sort()), and shows
# every split and merge step as coloured bars so you can follow along.
# The busiest stop at the end is where the extra shuttle should go.

import os
import html
import random
import gradio as gr

MAX_STOPS = 20       # more than this gets too hard to follow on screen
MAX_CROWD = 1000     # sanity limit for one stop

# Names used by the "Generate random stops" button
STOP_NAMES = [
    "Stauffer Library", "Union St & Division", "ARC", "Goodes Hall",
    "Main Campus Gates", "West Campus", "Jean Royce Hall", "Leggett Hall",
    "Victoria Hall", "Mitchell Hall", "Kingston Hall", "BioSciences",
    "Duncan McArthur", "Isabel Centre", "Chown Hall", "Tindall Field",
]

EXAMPLE_INPUT = """Stauffer Library, 42
ARC, 18
Goodes Hall, 35
West Campus, 7
Union St & Division, 42
Mitchell Hall, 25"""

# Colours used in the bar chart
GREY = "#c9ced6"      # not part of the current step
BLUE = "#4a90d9"      # left half
ORANGE = "#f5a623"    # right half
GREEN = "#2ecc71"     # merged / finished


# ---------------------------------------------------------------
# 1. Input parsing and validation
# ---------------------------------------------------------------

def parse_stops(text):
    """Turn the textbox into a list of stops.
    Each stop is a dict: {"name": str, "crowd": int}.
    Raises ValueError with a friendly message if anything is wrong."""
    if text is None or text.strip() == "":
        raise ValueError("Please enter at least one stop, like: ARC, 18")

    stops = []
    lines = text.strip().split("\n")
    line_number = 0
    for line in lines:
        line_number += 1
        line = line.strip()
        if line == "":
            continue  # skip blank lines

        parts = line.split(",")
        if len(parts) != 2:
            raise ValueError(f"Line {line_number} (\"{line}\") should look like: Stop name, number")

        name = parts[0].strip()
        count_text = parts[1].strip()

        if name == "":
            raise ValueError(f"Line {line_number} is missing a stop name.")

        try:
            count = int(count_text)
        except ValueError:
            raise ValueError(f"Line {line_number}: \"{count_text}\" is not a whole number.")

        if count < 0:
            raise ValueError(f"Line {line_number}: crowd count can't be negative.")
        if count > MAX_CROWD:
            raise ValueError(f"Line {line_number}: {count} people is too many (max is {MAX_CROWD}).")

        stops.append({"name": name, "crowd": count})

    if len(stops) == 0:
        raise ValueError("Please enter at least one stop, like: ARC, 18")
    if len(stops) > MAX_STOPS:
        raise ValueError(f"You entered {len(stops)} stops. Please use {MAX_STOPS} or fewer.")

    return stops


# ---------------------------------------------------------------
# 2. Merge Sort (records a step every time something happens)
# ---------------------------------------------------------------

def make_step(stops, kind, left, mid, right, message):
    """Save a snapshot of the list so the GUI can replay it later."""
    return {
        "stops": stops[:],   # copy, so later changes don't affect this snapshot
        "kind": kind,        # "start", "split", "merge_start", "merged", "done"
        "left": left,
        "mid": mid,
        "right": right,
        "message": message,
    }


def merge_sort(stops):
    """Sort stops from most crowded to least crowded.
    Returns (sorted_list, steps)."""
    work = stops[:]  # don't change the user's original list
    steps = []
    last = len(work) - 1
    steps.append(make_step(work, "start", 0, -1, last, "Starting list (not sorted yet)."))

    merge_sort_range(work, 0, last, steps)

    steps.append(make_step(work, "done", 0, -1, last, "Done! The stops are ranked from busiest to quietest."))
    return work, steps


def merge_sort_range(stops, left, right, steps):
    """Recursively sort the part of the list from index left to index right."""
    # Base case: 0 or 1 stop is already sorted
    if left >= right:
        return

    mid = (left + right) // 2

    # Divide: show the split
    steps.append(make_step(
        stops, "split", left, mid, right,
        f"Split positions {left + 1}-{right + 1} into a left half (blue) and a right half (orange)."
    ))

    # Conquer: sort each half
    merge_sort_range(stops, left, mid, steps)
    merge_sort_range(stops, mid + 1, right, steps)

    # Combine: merge the two sorted halves
    merge(stops, left, mid, right, steps)


def merge(stops, left, mid, right, steps):
    """Merge two sorted halves: stops[left..mid] and stops[mid+1..right]."""
    steps.append(make_step(
        stops, "merge_start", left, mid, right,
        "Both halves are sorted. Now merge them by comparing the front stop of each half."
    ))

    left_part = stops[left:mid + 1]
    right_part = stops[mid + 1:right + 1]

    i = 0         # position in left_part
    j = 0         # position in right_part
    k = left      # position in the real list we're filling
    comparisons = []

    # Compare the front of each half and take the busier stop
    while i < len(left_part) and j < len(right_part):
        a = left_part[i]
        b = right_part[j]
        # Use >= so that on a tie the LEFT one goes first.
        # This keeps the original order for ties (merge sort is stable).
        if a["crowd"] >= b["crowd"]:
            stops[k] = a
            i += 1
            winner = a
        else:
            stops[k] = b
            j += 1
            winner = b
        comparisons.append(f"{a['name']} ({a['crowd']}) vs {b['name']} ({b['crowd']}) → {winner['name']} goes next")
        k += 1

    # One half ran out, copy whatever is left from the other half
    while i < len(left_part):
        stops[k] = left_part[i]
        i += 1
        k += 1
    while j < len(right_part):
        stops[k] = right_part[j]
        j += 1
        k += 1

    message = "Merged into one sorted group (green).\n\nComparisons made:\n"
    for c in comparisons:
        message += f"- {c}\n"
    message += "- Leftover stops were copied over in order."
    steps.append(make_step(stops, "merged", left, mid, right, message))


# ---------------------------------------------------------------
# 3. Drawing a step as HTML bars
# ---------------------------------------------------------------

def bar_colour(kind, index, left, mid, right):
    """Pick the colour of one bar based on what the step is doing."""
    if kind == "done":
        return GREEN
    if kind == "start":
        return BLUE
    if index < left or index > right:
        return GREY                      # not involved in this step
    if kind == "merged":
        return GREEN
    if index <= mid:
        return BLUE                      # left half
    return ORANGE                        # right half


def render_step(step):
    """Return HTML showing each stop as a horizontal bar."""
    stops = step["stops"]

    # Find the biggest crowd so bars can be scaled
    biggest = 0
    for s in stops:
        if s["crowd"] > biggest:
            biggest = s["crowd"]
    if biggest == 0:
        biggest = 1   # avoid dividing by zero when every stop is empty

    rows = ""
    for index in range(len(stops)):
        s = stops[index]
        colour = bar_colour(step["kind"], index, step["left"], step["mid"], step["right"])
        width = 5 + int(95 * s["crowd"] / biggest)   # at least a little sliver
        rows += f"""
        <div style="display:flex;align-items:center;margin:4px 0;font-family:sans-serif;">
          <div style="width:28px;text-align:right;margin-right:8px;color:#666;">{index + 1}.</div>
          <div style="width:170px;overflow:hidden;white-space:nowrap;text-overflow:ellipsis;margin-right:8px;">{html.escape(s['name'])}</div>
          <div style="flex:1;background:#f1f3f5;border-radius:4px;">
            <div style="width:{width}%;background:{colour};border-radius:4px;padding:3px 6px;color:#111;font-weight:bold;transition:width 0.3s;">
              {s['crowd']}
            </div>
          </div>
        </div>"""

    legend = f"""
    <div style="font-family:sans-serif;font-size:13px;margin-top:10px;color:#444;">
      <span style="background:{BLUE};padding:2px 8px;border-radius:3px;">left half</span>
      <span style="background:{ORANGE};padding:2px 8px;border-radius:3px;">right half</span>
      <span style="background:{GREEN};padding:2px 8px;border-radius:3px;">merged / sorted</span>
      <span style="background:{GREY};padding:2px 8px;border-radius:3px;">not in this step</span>
    </div>"""
    return rows + legend


def final_summary(sorted_stops):
    """Explain the result to the user."""
    top = sorted_stops[0]
    text = f"### 🚌 Send the extra shuttle to **{top['name']}** ({top['crowd']} people waiting)\n\n"

    # Mention ties at the top so the user isn't confused
    tied = []
    for s in sorted_stops[1:]:
        if s["crowd"] == top["crowd"]:
            tied.append(s["name"])
    if len(tied) > 0:
        text += (f"Note: {', '.join(tied)} also has {top['crowd']} people. "
                 f"Merge sort is stable, so ties stay in the order you typed them, "
                 f"which is why {top['name']} is listed first.\n\n")

    text += "| Rank | Stop | People waiting |\n|---|---|---|\n"
    rank = 1
    for s in sorted_stops:
        text += f"| {rank} | {s['name']} | {s['crowd']} |\n"
        rank += 1
    return text


# ---------------------------------------------------------------
# 4. Gradio event handlers
# ---------------------------------------------------------------

def show(steps, index, result_text):
    """Build everything the GUI needs to display step number `index`."""
    step = steps[index]
    header = f"**Step {index + 1} of {len(steps)}**\n\n{step['message']}"
    # Only show the final answer once the user reaches the last step
    if index == len(steps) - 1:
        result = result_text
    else:
        result = ""
    return header, render_step(step), result, index


def run_sort(text):
    """Called when the user clicks 'Run Merge Sort'."""
    try:
        stops = parse_stops(text)
    except ValueError as e:
        return f"⚠️ {e}", "", "", "", [], 0, ""

    sorted_stops, steps = merge_sort(stops)
    result_text = final_summary(sorted_stops)
    header, bars, result, index = show(steps, 0, result_text)
    return "", header, bars, result, steps, index, result_text


def change_step(steps, index, result_text, move):
    """Move forwards/backwards through the recorded steps."""
    if len(steps) == 0:
        return "Click **Run Merge Sort** first.", "", "", 0
    new_index = index + move
    if new_index < 0:
        new_index = 0
    if new_index > len(steps) - 1:
        new_index = len(steps) - 1
    return show(steps, new_index, result_text)


def next_step(steps, index, result_text):
    return change_step(steps, index, result_text, 1)


def prev_step(steps, index, result_text):
    return change_step(steps, index, result_text, -1)


def jump_to_end(steps, index, result_text):
    if len(steps) == 0:
        return "Click **Run Merge Sort** first.", "", "", 0
    return show(steps, len(steps) - 1, result_text)


def random_stops(how_many):
    """Make a random dataset so the app isn't stuck on one example."""
    how_many = int(how_many)
    names = random.sample(STOP_NAMES, how_many)
    lines = []
    for name in names:
        lines.append(f"{name}, {random.randint(0, 60)}")
    return "\n".join(lines)


# ---------------------------------------------------------------
# 5. Building the interface
# ---------------------------------------------------------------

INSTRUCTIONS = """
# 🚌 Shuttle Stop Crowd Ranking — Merge Sort Visualizer
Campus has one extra shuttle. Where should it go? Enter each stop and how many people are waiting,
then watch **Merge Sort** rank the stops from busiest to quietest.

**How to use:**
1. Type one stop per line as `Stop name, number` (or click **Generate random stops**).
2. Click **Run Merge Sort**.
3. Use **Next step / Previous step** to walk through the algorithm, or **Skip to result**.
"""

with gr.Blocks(title="Shuttle Stop Merge Sort") as demo:
    gr.Markdown(INSTRUCTIONS)

    with gr.Row():
        stops_input = gr.Textbox(
            label="Shuttle stops (one per line: Stop name, people waiting)",
            value=EXAMPLE_INPUT,
            lines=8,
        )
        with gr.Column():
            count_slider = gr.Slider(2, len(STOP_NAMES), value=8, step=1, label="Number of random stops")
            random_btn = gr.Button("🎲 Generate random stops")
            sort_btn = gr.Button("▶️ Run Merge Sort", variant="primary")

    error_box = gr.Markdown()
    step_info = gr.Markdown()
    bars = gr.HTML()

    with gr.Row():
        prev_btn = gr.Button("⬅️ Previous step")
        next_btn = gr.Button("Next step ➡️")
        end_btn = gr.Button("⏭️ Skip to result")

    result_box = gr.Markdown()

    # Hidden values the app remembers between clicks
    steps_state = gr.State([])
    index_state = gr.State(0)
    result_state = gr.State("")

    random_btn.click(random_stops, inputs=count_slider, outputs=stops_input)
    sort_btn.click(
        run_sort,
        inputs=stops_input,
        outputs=[error_box, step_info, bars, result_box, steps_state, index_state, result_state],
    )
    step_outputs = [step_info, bars, result_box, index_state]
    step_inputs = [steps_state, index_state, result_state]
    next_btn.click(next_step, inputs=step_inputs, outputs=step_outputs)
    prev_btn.click(prev_step, inputs=step_inputs, outputs=step_outputs)
    end_btn.click(jump_to_end, inputs=step_inputs, outputs=step_outputs)


if __name__ == "__main__":
    # Render gives us a PORT environment variable; locally we use 7860
    port = int(os.environ.get("PORT", 7860))
    demo.launch(server_name="0.0.0.0", server_port=port)
