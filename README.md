# TrustTrack

TrustTrack is a local portfolio prototype for organizing GRC and AI governance evidence. It demonstrates a small evidence workflow using Python, Flask, SQLite, and a browser-based dashboard.

> This is a learning project, not production GRC software. Example evidence does not establish that an organization meets a framework, passes an audit, or is certified.

## Current prototype

- View a dashboard summary of evidence records.
- Search records and filter by status.
- Add and delete evidence records.
- Store records in a local SQLite database.
- Use the JSON API to list, add, and delete records.
- Run unit tests locally or through GitHub Actions.

The AI inventory, risk assessments, GitHub integration, policy tracking, and other modules from the project plan are not implemented yet.

## Requirements

- Python 3.10 or later
- pip

## Run on Windows

Open PowerShell in the project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python project.py
```

Open <http://127.0.0.1:5000> in a browser. If PowerShell cannot find `python`, select or install a Python interpreter and use its full path to run these commands.

The SQLite database (`trusttrack.db`) is created locally on first run and is intentionally excluded from Git.

## Run tests

```powershell
python -m unittest discover -s tests -v
```

## API endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/api/dashboard` | Return evidence summary counts |
| `GET` | `/api/evidence` | List records; supports `search` and `status` query parameters |
| `POST` | `/api/evidence` | Create an evidence record from a JSON object |
| `DELETE` | `/api/evidence/<id>` | Delete one evidence record |

## Security and limitations

- The app is designed for local demonstration and has no authentication or authorization.
- Do not put real customer, employee, confidential, or regulated evidence in this prototype.
- Do not expose the Flask development server to the public internet.
- The sample records are fictional and do not prove that controls are operating effectively.
- GitHub API integration and the other roadmap modules are not implemented yet.

## Project layout

```text
.
├── project.py
├── requirements.txt
├── static/
│   ├── app.js
│   └── styles.css
├── templates/
│   └── index.html
└── tests/
    └── test_app.py
```

## License

This project is released under the MIT License. See [LICENSE](./LICENSE).
