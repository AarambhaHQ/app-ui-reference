# ui-reference

A [Claude Code](https://claude.com/claude-code) skill that improves your app's
interactions using recorded examples from
[Open UI](https://github.com/21ar/open-ui). It finds matching examples, studies
their frames, proposes changes and implements them after you approve.

## Install

Requires Python 3.14 or newer, `ffmpeg` and network access to GitHub.

```bash
git clone https://github.com/AarambhaHQ/app-ui-reference ~/.claude/skills/ui-reference
```

## Use

In your app's project, type `/ui-reference` or ask, for example:

> Improve the checkout bottom sheet using Open UI.

The scripts also work on their own, from this folder:

```bash
python3 find_references.py "bottom sheet drag"
```

```bash
python3 extract_frames.py shots 2202
```

Downloads are cached in `~/.cache/ui-reference`.

## Test

With `pytest` installed:

```bash
python3 -m pytest
```

## License

The code in this repository is [MIT licensed](LICENSE). The license does not
cover Open UI's recordings, images or other content, which are not included
here. Use them as behavior references only.
