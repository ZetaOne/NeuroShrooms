<p align="center"><img src="web/logo.svg" width="120" alt="NeuroShrooms logo: a red mushroom whose cap is a network"></p>

# NeuroShrooms

A rotatable map of neuroscience methods and the open tools that implement them: modelling, EEG and MEG, spike sorting, connectomics, microscopy, MRI, behaviour, optogenetics, histology, single-cell work and more.

**[Open the map](https://zetaone.github.io/NeuroShrooms/)**

- Bigger nodes have more tools. **Shared tools** draws a line between topics that have tools in common; a thicker line means more of them.
- **Related** shows hand-written links between methods, with the reason for each.
- Search covers topics, their other names, and tools. The language menu filters everything.
- Every topic has its own link, for example [#t-spike-sorting](https://zetaone.github.io/NeuroShrooms/#t-spike-sorting).

## Suggest a tool

Use **Suggest a tool** on the map, or [open the form](https://github.com/ZetaOne/NeuroShrooms/issues/new?template=suggest-tool.yml). It needs a GitHub account. Suggestions arrive as issues and are added by hand.

## Editing

| File | Holds |
|---|---|
| `taxonomy/tree.txt` | Topics, as an indented outline |
| `taxonomy/links.txt` | Related ideas |
| `taxonomy/tools.txt` | Tools and the topics they belong to |
| `taxonomy/models.txt` | Published models on ModelDB |

```sh
git pull                          # the weekly refresh commits to main
python3 taxonomy/check_tools.py   # verify new tool links; add --refresh to update all stars and dates
python3 taxonomy/build.py         # rebuild web/index.html
git commit -am "Update map" && ./deploy.sh
```

Only tools whose links were verified appear on the site. Stars, dates and languages come from GitHub.

A GitHub Action refreshes them every Monday and republishes the site. If a check fails, the tool keeps its last good details; it is dropped only after its page is missing four weeks running.

## Licence

[MIT](LICENSE). The listed tools have their own licences.
