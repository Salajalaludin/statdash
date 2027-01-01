# Contributing to StatDash

Bug reports, fixes, documentation, and new analyses are welcome. For anything larger than a small fix, open an issue first so the approach can be agreed before you write code.

## Set up

You need Python 3.12, Node.js 22, and npm 10 or newer.

```bash
./scripts/setup.sh       # Windows: ./scripts/setup.ps1
./scripts/start-dev.sh   # Windows: ./scripts/start-dev.ps1
```

The app runs at `http://localhost:5173` and the API at `http://localhost:8000/docs`.

## Ground rules

- Calculate statistics in the backend only. The frontend, PDF, and DOCX all render the same canonical result.
- Show the sample size, method, and missing-data strategy next to every result.
- Add a test that checks new statistics against a known value or a reference implementation.
- Keep a table fallback for every chart, and check both light and dark themes.
- Use synthetic data in tests, screenshots, and issues. Never commit real datasets or secrets.

[Architecture](docs/ARCHITECTURE.md) and [Extending StatDash](docs/EXTENDING.md) explain where things go.

## Check your change

CI runs these commands. Run them before you open a pull request:

```bash
cd backend
python -m pytest          # inside backend/.venv

cd ../frontend
npm test
npm run format:check
npm run build

cd ..
python scripts/package_release.py --validate-only
```

If you change a dependency, update the lockfile and follow the [dependency policy](docs/DEPENDENCIES.md).

## Open a pull request

Branch from `main`, keep the pull request to one topic, and link its issue. Describe what you changed, why, and which commands you ran. Add user-visible changes to the "Unreleased" section of `CHANGELOG.md`.

## License of contributions

By contributing, you agree that your contribution is licensed under [AGPL-3.0](LICENSE), the same license as the project, and you confirm that you have the right to submit it. Changes to the script templates also carry the additional permission described in the [licensing guide](docs/LICENSING.md#exported-scripts-and-reports).
