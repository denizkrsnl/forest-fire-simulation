import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
from matplotlib.widgets import Button

EMPTY = 0
TREE = 1
BURNING = 2
BURNED = 3

paused = False


def create_forest(size, tree_probability):
    forest = np.random.choice(
        [EMPTY, TREE],
        size=(size, size),
        p=[1 - tree_probability, tree_probability]
    )
    return forest


def start_fire(forest):
    forest[:, 0][forest[:, 0] == TREE] = BURNING
    return forest


def update_forest(forest, lightning_probability=0.0001):
    new_forest = forest.copy()
    rows, cols = forest.shape

    for i in range(rows):
        for j in range(cols):

            if forest[i, j] == BURNING:
                new_forest[i, j] = BURNED

            elif forest[i, j] == TREE:
                has_burning_neighbor = False

                for di in [-1, 0, 1]:
                    for dj in [-1, 0, 1]:
                        if di == 0 and dj == 0:
                            continue

                        ni = i + di
                        nj = j + dj

                        if 0 <= ni < rows and 0 <= nj < cols:
                            if forest[ni, nj] == BURNING:
                                has_burning_neighbor = True

                if has_burning_neighbor:
                    new_forest[i, j] = BURNING

                elif np.random.random() < lightning_probability:
                    new_forest[i, j] = BURNING

    return new_forest


def calculate_statistics(forest):
    total_cells = forest.size
    remaining_trees = np.sum(forest == TREE)
    burned_trees = np.sum(forest == BURNED)

    total_forest_cells = np.sum(
        (forest == TREE) | (forest == BURNING) | (forest == BURNED)
    )

    if total_forest_cells > 0:
        burned_percentage = burned_trees / total_forest_cells * 100
    else:
        burned_percentage = 0

    return total_cells, remaining_trees, burned_trees, burned_percentage


def toggle_pause(event, button):
    global paused
    paused = not paused

    if paused:
        button.label.set_text("Resume")
        print("Simulation paused.")
    else:
        button.label.set_text("Pause")
        print("Simulation resumed.")


def run_simulation(size=50, tree_probability=0.65, steps=100):
    global paused
    paused = False

    forest = create_forest(size, tree_probability)
    forest = start_fire(forest)

    colors = ["white", "green", "red", "black"]
    cmap = ListedColormap(colors)

    fig, ax = plt.subplots(figsize=(7, 7))
    plt.subplots_adjust(bottom=0.18)

    button_ax = plt.axes([0.42, 0.03, 0.16, 0.06])
    pause_button = Button(button_ax, "Pause")
    pause_button.on_clicked(lambda event: toggle_pause(event, pause_button))

    legend_elements = [
        Patch(facecolor="white", edgecolor="black", label="Empty"),
        Patch(facecolor="green", edgecolor="black", label="Tree"),
        Patch(facecolor="red", edgecolor="black", label="Burning"),
        Patch(facecolor="black", edgecolor="black", label="Burned")
    ]

    image = ax.imshow(forest, cmap=cmap, vmin=0, vmax=3)
    ax.axis("off")

    step = 0

    while step < steps:
        total_cells, remaining_trees, burned_trees, burned_percentage = calculate_statistics(forest)

        ax.set_title(
            f"Forest Fire Simulation - Step {step}\n"
            f"Total cells: {total_cells} | Remaining trees: {remaining_trees} | "
            f"Burned trees: {burned_trees} | Burned: {burned_percentage:.2f}%",
            fontsize=10
        )## update the title

        ax.legend(
            handles=legend_elements,
            loc="upper center",
            bbox_to_anchor=(0.5, -0.02),
            ncol=4,
            fontsize=8
        )

        image.set_data(forest)
        plt.pause(0.2)

        if paused:
            continue

        if not np.any(forest == BURNING):
            print("The fire has stopped naturally.")
            break

        forest = update_forest(forest)
        step += 1

    total_cells, remaining_trees, burned_trees, burned_percentage = calculate_statistics(forest)

    print("Simulation finished.")
    print("Total forest cells:", total_cells)
    print("Remaining trees:", remaining_trees)
    print("Burned trees:", burned_trees)
    print(f"Burned percentage: {burned_percentage:.2f}%")

    plt.show()


run_simulation(
    size=50,
    tree_probability=0.65,
    steps=100
)