# Maze Mice

[![A maze seen from above. A blue trail through it spells Maze Mice, and a red mouse stands in the exit.](og.png)](https://maze-beryl-iota.vercel.app/)

A wall of random mazes, each with one small red mouse that has no map and no plan. Watch them all look for the way out at the same time.

**[Release the mice](https://maze-beryl-iota.vercel.app/)**

> **Disclaimer:** Claude wrote this, under my stupervision. ;-)
>
> The code, the images and this README, including this disclaimer, are the work of an AI. My contribution was to ask for things, squint at the results and say "that just looks messy". It is here for fun, so please do not navigate a real maze with it.

## What you see

![Twelve mazes in two rows. Red mice leave pale blue trails, and two mazes have green borders because their mice escaped.](docs/mazes.png)

Every mouse starts in the middle of its own maze and leaves a blue trail. The trail gets darker each time the mouse walks through the same place again, so dark patches mark the regrets. When a mouse escapes, the border of its maze turns green.

Two buttons show more:

- **3D view** puts a chunky, retro camera behind each mouse.
- **Algorithm** shows what each mouse is thinking: where it can go, what it picks, how many dead ends it has met, and how short the best route was all along.

![Three mazes with the 3D view and the algorithm panel of each mouse below them.](docs/panels.png)

## Controls

| Control | What it does |
| --- | --- |
| Mazes | Shows 1 to 120 mazes at the same time |
| Maze size | Sets the width of each maze, from 60 to 320 px |
| Density | Sets the cell size, from roomy (40 px) to unreasonable (4 px) |
| Mouse speed | Goes from a stroll (2 cells per second) to panic (100 cells per second) |
| Panel size | Sets the width of the 3D and algorithm panels |
| Trail, wall and background color | Changes the colors while the mice run |
| Save as default | Remembers your settings in this browser |
| Reset | Goes back to the original settings |
| Restart | Makes new mazes and new problems for the mice |

## How it works

**The mazes** are carved with a randomized depth-first search. The result is a "perfect" maze: there is exactly one path between any two cells, and there are no loops. One gap in the outer wall is the exit.

**The mice** also use a depth-first search. They do not know where the exit is, and they pick at random when they have a choice:

```mermaid
flowchart TD
    A[Arrive in a cell] --> B{Is the exit here?}
    B -- Yes --> C[Escape, and the border turns green]
    B -- No --> D{Is there an untried way?}
    D -- Yes --> E[Pick one at random]
    D -- No --> F[Go back one cell]
    E --> A
    F --> A
```

**The 3D view** is a small raycaster, the technique behind early 90s first-person games. It draws 256 by 144 pixels, one column at a time, and scales them up without smoothing.

**A small confession:** the color key goes from 1 to 9 visits, but a mouse never enters a cell more than 4 times. A maze without loops does not give it the opportunity. Levels 5 to 9 are there for moral support.

## Run it yourself

There is nothing to install and nothing to build. The app is one HTML file with no dependencies, and it makes no network requests of its own.

```bash
git clone https://github.com/ljbrown238/maze.git
cd maze
open maze-mice.html
```

`open` is the macOS command. On other systems, open `maze-mice.html` in a browser.

## What is in the box

| File | Purpose |
| --- | --- |
| `maze-mice.html` | The whole app |
| `og.png`, `favicon.ico` | The link preview image and the tab icon |
| `scripts/make-assets.py` | Draws both images (needs Python and Pillow) |
| `vercel.json`, `.vercelignore` | Hosting configuration |

The maze in the image at the top is real: it follows the same rules as the ones in the app, and the trail that spells the title leads to the exit. That is also why the letter A has a small gap in its crossbar. A closed A would be a loop, and loops are not allowed.

## Credits

- **Code, art and jokes:** [Claude](https://claude.com/claude-code)
- **Stupervision:** [Loren J. Brown](https://github.com/ljbrown238)
- **Hard work:** the mice

## License

[MIT](LICENSE). Take the mice wherever you like.
