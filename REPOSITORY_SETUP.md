# Publish this project as a repository

A real repository URL cannot be supplied until the project is uploaded to an account you control. Do not submit an invented or placeholder URL.

## Option A — GitHub website

1. Sign in to GitHub and create a new repository named `self-organizing-search-lists`.
2. Keep it private or public according to your course rules.
3. Upload the project files from this folder (source files, documentation, CSVs, and PNG plots). Do not upload compiled executables unless your instructor requests them.
4. Commit the files.
5. Copy the repository URL and paste the actual URL into the report/form.

## Option B — Git command line

After creating an empty remote repository, open a terminal in this project folder and run:

```bash
git init
git add README.md *.cpp *.h *.md *.txt *.csv *.png
git commit -m "Add Week 1 and Week 2 self-organizing list evidence"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/self-organizing-search-lists.git
git push -u origin main
```

Replace the example remote with the exact URL shown by your repository host. `YOUR-USERNAME` is a placeholder, not a valid repository link.
