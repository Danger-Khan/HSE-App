# Move these two files (Windows protects these folders from Claude)

| File here | Move it to | Why |
|---|---|---|
| `vscode-settings.json` | `.vscode/settings.json` | Hides build folders and makes the built files read-only in VS Code, so you edit `src/app.html` instead. |
| `vscode-extensions.json` | `.vscode/extensions.json` | Suggests Live Server, Prettier and ESLint. |

Then you can delete this `setup` folder.
