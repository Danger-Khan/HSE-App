# Move these three files (Windows protects these folders from Claude)

| File here | Move it to | Why |
|---|---|---|
| `build-android.yml` | `.github/workflows/build-android.yml` (replace the old one) | **Important.** The old file fails on GitHub. This one has the fix (`packages: 'platform-tools'`), finds the app folder itself, and runs `npm run build` first. |
| `vscode-settings.json` | `.vscode/settings.json` | Hides build folders and makes the built files read-only in VS Code, so you edit `src/app.html` instead. |
| `vscode-extensions.json` | `.vscode/extensions.json` | Suggests Live Server, Prettier and ESLint. |

Then you can delete this `setup` folder.
