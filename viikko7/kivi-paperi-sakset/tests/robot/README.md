# Robot Framework tests

Start the web app in one terminal:

```sh
uv run python src/web.py
```

Run the tests from the project root in another terminal:

```sh
uv run robot --outputdir /tmp/kivi-paperi-sakset-robot tests/robot
```

The suite sends form requests to `http://127.0.0.1:5001` and checks mode
selection, both human-player choices, round results, AI move behavior, and
that play stops when either side reaches five wins.
