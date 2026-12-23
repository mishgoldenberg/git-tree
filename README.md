# How to make a video like this with Claude

![The tree, the force push and the wireframe](preview.jpg)

I made the Git tree reel on [@mish.builds](https://www.instagram.com/mish.builds/) with Claude. No filming, no AI video generator. Claude wrote code, and the code grew the tree, broke it and lit it in Blender, a free 3D program.

You don't need to know 3D. You describe what you want, look at the picture, and say what's wrong with it.

## 1. Get the tools

- [Blender](https://www.blender.org/download/) 5 (free)
- Claude. [Claude Code](https://claude.com/claude-code) is easiest, because it can run Blender and look at the pictures itself
- [ffmpeg](https://ffmpeg.org/download.html) to turn the pictures into a video

A graphics card makes it much faster. It works without one, just slowly.

## 2. Grow your first tree

Download [`starter.py`](starter.py) and run this in the same folder:

```
blender -b --python starter.py
```

If it says "blender not found", use the full path to the program, for example `"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"`.

You get three pictures in `frames/`:

![A small tree loses its red top](starter.jpg)

For the whole video:

```
blender -b --python starter.py -- all
ffmpeg -framerate 30 -i frames/%04d.png -pix_fmt yuv420p tree.mp4
```

The numbers at the top of the file change the colours, the leaves, the bend of the trunk and the moment it breaks.

## 3. Make it yours

Give `starter.py` to Claude and ask for one change at a time:

1. "Run this and show me the pictures. Then make the bark look old, with deep cracks."
2. "Add roots that grip a rock, with moss on it."
3. "Run thin threads of light from the roots across the floor."
4. "When the top breaks off, let some leaves come loose and float down."
5. "Hang a small brass tag on the trunk that says main."
6. "Sculpt a figure in a cloak and a horned crown, sitting at the foot of the tree, holding the threads in both hands. Show me him alone first, up close."
7. "Put a tiny programmer with a laptop at the end of every thread. When they push, light should run along the thread into the tree."
8. "Build a ruined stone hall around it, in mist. Keep it darker and softer than the tree, so I still look at the tree first."

## The Git part, in short

| Command | What it does |
|---|---|
| `git merge` | Joins your branch into the one you're on. Both histories stay. |
| `git rebase` | Copies your commits on top of the newest one. The copies are new commits. |
| `git push --force` | Makes the remote branch match yours. Commits you didn't have drop off it. |
| `git push --force-with-lease` | The same, but it stops if someone pushed since your last fetch. |

Lost something to a force push? The commits are often still on the computer of whoever made them. `git reflog` shows them.

## What helped me most

- **Pictures first, video last.** Get one still right before you render hundreds of frames.
- **Send a reference.** I sent a picture of the pose I wanted, and Claude built its own version of it.
- **Say what looks wrong, not how to fix it.** "The threads look like plastic" is enough.
- **Ask for small previews.** A tiny, grainy version shows if the movement works in a few minutes.
- **If a render gets slow, ask why.** Mine got slow when the leaves started to glow, because each one had become a lamp. One setting fixed it.
- **Add sound.** Free recordings from [Freesound](https://freesound.org/) make the break feel real. Check the licence of each one.

MIT license.
