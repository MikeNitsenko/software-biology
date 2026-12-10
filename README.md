# Software Biology

**An open research initiative on the evolution of software in the age of AI.**

What happens when software becomes cheap to generate, modify, and reproduce? Can explicit heredity, variation and selection make software more useful, reliable and adaptable than conventional engineering alone?

This is an independent, early-stage research project, not a claim that software is alive or that a new standard is necessary. We welcome criticism, replication and negative results.

- [Founding essays](docs/essays/index.md) — accessible arguments and thought experiments behind the research
- [Manifesto](docs/manifesto.md) — scope and principles
- [Living research plan](RESEARCH_PLAN.md) and [working queue](research/QUEUE.md) — operating workflow and next steps
- [Research agenda](docs/research/index.md) — falsifiable questions
- [AppGenome](docs/research/appgenome.md) — provisional vocabulary and representation
- [Playground](docs/playground/index.md) — interactive thought experiments
- [Evolution Lab](docs/lab.md) — protocols and results
- [Related work](docs/references.md) — scientific foundations
- [Journal](docs/journal/index.md) — dated research notes
- [Contributing](CONTRIBUTING.md)

## Reproduce the initial fixture

Python 3.10+; no external packages, credentials, or network access needed.

```sh
python -m unittest discover -s tests -v
python experiments/001-heredity/run.py
```

The fixture validates a toy behavioral contract against several hand-written variants. It is **not** an LLM benchmark and does not establish that AppGenome improves agent performance. The first controlled agent experiment is specified in [E001](experiments/001-heredity/PROTOCOL.md).

## Website

The `docs/` folder is a GitHub Pages-ready Jekyll site. Configure Pages to deploy from `main`, `/docs`. See [PUBLISHING.md](PUBLISHING.md).

## Status and licensing

Founding draft, December 2026. Proposed research design, subject to revision. See [LICENSE](LICENSE) and [CONTRIBUTING.md]. No affiliation with any employer or research institution is implied.
